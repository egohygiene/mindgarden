"""Exercise private coordination through independently invoked local commands."""

# Ruff permits the source-tree imports below for standalone discovery.
# ruff: noqa: E402

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

SOURCE_ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import ContractRegistry, digest_bytes
from mindgarden.domain.scope import local_scope
from tests.support_v1 import (
    add_knowledge,
    add_source,
    create_garden,
    reference,
    write_json,
    write_session,
)


class WorkStateTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.control = self.root / "private-controls"
        self.control.mkdir(mode=0o700)
        self.garden = self.root / "garden"
        create_garden(self.garden)
        source = add_source(self.garden, b"Fictional evidence for the exact note.\n")
        artifact_hash = source["artifact"]["sha256"]
        self.citation = {
            "source": reference("synthetic-garden", source["id"], artifact_hash),
            "locator": "artifact",
            "content_sha256": artifact_hash,
        }
        reviewed = add_knowledge(
            self.garden, "reviewed-note", sources=[self.citation]
        )
        self.note = self.note_pin(reviewed)
        denied = add_knowledge(
            self.garden, "private-canary-draft", "private-canary-body", reviewed=False
        )
        self.denied_note = self.note_pin(denied)
        self.configuration = self.control / "bindings.json"
        self.bindings = {
            "schema": "mindgarden.local-bindings/v1",
            "gardens": [
                {
                    "id": "synthetic-garden",
                    "root": str(self.garden),
                    "scope": local_scope(publication="never-exportable"),
                }
            ],
            "vaults": [],
            "revoked_sessions": [],
        }
        self.private_json(self.configuration, self.bindings)
        self.sessions = {}
        self.add_session("session-alpha", "write")
        self.add_session("session-beta", "write")
        self.add_session("session-reader", "read")
        self.grant = self.control / "grant.json"
        self.refresh_grant()

    @staticmethod
    def note_pin(record):
        return {"id": record["id"], "revision": "sha256:" + record["content"]["sha256"]}

    @staticmethod
    def private_json(path, document):
        write_json(path, document)
        path.chmod(0o600)

    def add_session(self, identity, access):
        path = self.control / f"{identity}.json"
        session = write_session(path, self.configuration, writable=None)
        session["id"] = identity
        session["request_scope"] = local_scope(publication="never-exportable")
        self.private_json(path, bind_session_revisions(self.configuration, session))
        self.sessions[identity] = (path, access)

    def refresh_grant(self):
        self.private_json(
            self.grant,
            {
                "schema": "mindgarden.work-state-grant/v1",
                "garden": "synthetic-garden",
                "database": "work.sqlite3",
                "sessions": [
                    {"id": identity, "sha256": digest_bytes(path.read_bytes()), "access": access}
                    for identity, (path, access) in self.sessions.items()
                ],
            },
        )

    def request(self, operation_id, *, kind="work", expected=0, work_id="work-alpha", **fields):
        document = {
            "schema": "mindgarden.work-state-request/v1",
            "operation_id": operation_id,
            "kind": kind,
            "expected_revision": expected,
            "work_id": work_id,
        }
        if kind == "work":
            document.update(note=self.note, status="open", next_action="Review the next step.", blockers=[])
        document.update(fields)
        path = self.control / f"{operation_id}.request.json"
        self.private_json(path, document)
        return path

    def command(self, operation, *extra, session="session-alpha", scope_path=None):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "mindgarden",
                "work-state",
                operation,
                "--local-config",
                str(self.configuration),
                "--scope",
                str(scope_path or self.sessions[session][0]),
                "--grant",
                str(self.grant),
                "--diagnostic-format",
                "json",
                *extra,
            ],
            capture_output=True,
            text=True,
            timeout=30,
            env={**os.environ, "PYTHONPATH": str(SOURCE_ROOT)},
        )

    def success(self, result):
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertNotIn(str(self.root), result.stdout)
        self.assertNotIn("private-canary", result.stdout)
        document = json.loads(result.stdout)
        self.assertEqual(document["scope"]["publication"], "never-exportable")
        return document

    def failure(self, result, code):
        self.assertEqual((result.returncode, result.stdout), (3, ""), result.stderr)
        self.assertEqual(json.loads(result.stderr)["diagnostics"][0]["code"], code)
        self.assertNotIn(str(self.root), result.stderr)
        self.assertNotIn("private-canary", result.stderr)

    def apply(self, request, *, session="session-alpha"):
        return self.command("apply", "--request", str(request), session=session)

    def show(self, *, session="session-alpha", work_id=None):
        arguments = () if work_id is None else ("--work-id", work_id)
        return self.command("show", *arguments, session=session)

    def resume(self, *, session="session-alpha", work_id=None):
        arguments = () if work_id is None else ("--work-id", work_id)
        return self.command("resume", *arguments, session=session)

    def test_fresh_session_resumes_one_selected_entrypoint_without_another_focus(self):
        add_knowledge(self.garden, "unrelated-reviewed-note", sources=[self.citation])
        for identity, (_path, access) in self.sessions.items():
            self.add_session(identity, access)
        self.refresh_grant()
        idle = self.success(self.resume())
        self.assertEqual(idle["status"], "idle")
        self.assertEqual(idle["entrypoint"]["records"], [])
        self.assertFalse((self.control / "work.sqlite3").exists())

        self.success(self.apply(self.request("work-to-resume", status="paused")))
        self.success(self.apply(self.request("focus-to-resume", kind="focus")))
        database = self.control / "work.sqlite3"
        before = digest_bytes(database.read_bytes())
        expected = self.success(self.resume())
        self.assertEqual(expected["focus"], {"revision": 1, "work_id": "work-alpha"})
        self.assertEqual(self.success(self.resume(session="session-reader"))["status"], "idle")
        reopened = self.success(self.resume(session="session-reader", work_id="work-alpha"))
        self.assertEqual(reopened["status"], "ready")
        self.assertEqual(reopened["trust"], "untrusted-work-state")
        self.assertIsNone(reopened["focus"])
        self.assertEqual(reopened["work"], expected["work"])
        self.assertEqual(reopened["work"]["next_action"], "Review the next step.")
        self.assertEqual(reopened["entrypoint"], expected["entrypoint"])
        self.assertEqual(ContractRegistry().errors(reopened["entrypoint"], "agent-entrypoint"), [])

        guide = subprocess.run(
            [sys.executable, "-B", "-m", "mindgarden", "llms", "--repository-root", str(self.garden),
             "--local-config", str(self.configuration), "--scope", str(self.sessions["session-reader"][0])],
            check=True, capture_output=True, text=True, timeout=30,
            env={**os.environ, "PYTHONPATH": str(SOURCE_ROOT)},
        )
        full_entrypoint = json.loads(guide.stdout.split("```json\n")[1].split("\n```")[0])
        self.assertIn("unrelated-reviewed-note", guide.stdout)
        self.assertNotIn("work-alpha", guide.stdout)
        [selected] = reopened["entrypoint"]["records"]
        self.assertIn(selected, full_entrypoint["records"])
        self.assertEqual(selected["sources"], [self.citation])
        self.assertEqual(reopened["entrypoint"]["inputs"], full_entrypoint["inputs"])
        self.assertEqual(digest_bytes(database.read_bytes()), before)

        for revision, status in ((1, "completed"), (2, "cancelled")):
            self.success(self.apply(self.request(f"work-{status}", expected=revision, status=status)))
            closed = self.success(self.resume())
            self.assertEqual(closed["status"], "inactive")
            self.assertEqual(closed["work"], {"work_id": "work-alpha", "revision": revision + 1, "status": status})
            self.assertEqual(closed["entrypoint"]["records"], [])

    def test_resume_requires_entrypoint_projection_and_whole_packet_budget(self):
        self.success(self.apply(self.request("work-needs-budget")))
        reader, _ = self.sessions["session-reader"]
        original = json.loads(reader.read_bytes())
        compact = self.show(session="session-reader", work_id="work-alpha")
        self.success(compact)
        ceiling = len(compact.stdout.encode("utf8"))
        cases = (
            ("projections", [name for name in original["projections"] if name != "llms"], "PROJECTION_DENIED"),
            ("budgets", {**original["budgets"], "max_context_bytes": ceiling}, "CONTEXT_BUDGET"),
            ("budgets", {**original["budgets"], "max_output_bytes": ceiling}, "QUERY_BUDGET"),
        )
        for key, value, code in cases:
            with self.subTest(code=code):
                self.private_json(reader, {**original, key: value})
                self.refresh_grant()
                self.failure(self.resume(session="session-reader", work_id="work-alpha"), code)
                self.assertEqual(self.success(self.show(session="session-reader", work_id="work-alpha"))["work"]["revision"], 1)
        self.private_json(reader, {**original, "expires_at": "2026-01-01T00:00:00Z"})
        self.refresh_grant()
        self.failure(self.resume(session="session-reader", work_id="work-alpha"), "SESSION_EXPIRED")

    def test_two_processes_competing_for_one_work_revision_preserve_winner(self):
        self.success(self.apply(self.request("create-work")))
        for session in ("session-alpha", "session-beta"):
            view = self.success(self.show(session=session, work_id="work-alpha"))
            self.assertEqual(view["work"]["revision"], 1)
        contenders = [
            ("session-alpha", "Compare the first item."),
            ("session-beta", "Check the second item."),
        ]
        requests = [
            self.request(f"claim-{session}", expected=1, next_action=action)
            for session, action in contenders
        ]
        ready = Barrier(2, timeout=10)

        def compete(session, request):
            ready.wait()
            return self.apply(request, session=session)

        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = [
                pool.submit(compete, session, request)
                for (session, _), request in zip(contenders, requests, strict=True)
            ]
            results = [future.result() for future in pending]
        self.assertEqual(sorted(result.returncode for result in results), [0, 3])
        winning_index = next(index for index, result in enumerate(results) if result.returncode == 0)
        losing_index = 1 - winning_index
        receipt = self.success(results[winning_index])
        self.assertEqual(receipt["revision"], 2)
        self.failure(results[losing_index], "WORK_REVISION")
        seen = self.success(self.show(work_id="work-alpha"))
        self.assertEqual(seen["work"]["revision"], 2)
        self.assertEqual(seen["work"]["next_action"], contenders[winning_index][1])
        self.assertEqual(seen["sources"], [self.citation])

        session, action = contenders[losing_index]
        fresh = self.request("reconcile-after-reread", expected=seen["work"]["revision"], next_action=action)
        self.assertEqual(self.success(self.apply(fresh, session=session))["revision"], 3)
        self.assertEqual(self.success(self.show(work_id="work-alpha"))["work"]["next_action"], action)

    def test_reopening_and_replaying_an_operation_returns_the_original_receipt(self):
        request = self.request("create-once")
        committed = self.apply(request)
        self.assertEqual(self.success(committed)["revision"], 1)
        self.success(self.apply(self.request("pause-once", expected=1, status="paused")))

        # Recover an earlier acknowledgment after a later commit has advanced the work.
        replay = self.apply(request)
        self.assertEqual(self.success(replay)["operation_id"], "create-once")
        self.assertEqual(replay.stdout, committed.stdout)
        changed = self.request("create-once", next_action="A different requested change.")
        self.failure(self.apply(changed), "WORK_OPERATION_CONFLICT")
        work = self.success(self.show(work_id="work-alpha"))["work"]
        self.assertEqual((work["revision"], work["status"]), (2, "paused"))

    def test_session_switch_and_detach_keep_independent_focus_and_original_work(self):
        for session, work_id in (("session-alpha", "work-alpha"), ("session-beta", "work-beta")):
            self.success(self.apply(self.request(f"create-{work_id}", work_id=work_id), session=session))
            self.success(self.apply(self.request(f"focus-{work_id}", kind="focus", work_id=work_id), session=session))
        self.assertEqual(self.success(self.show())["focus"], {"revision": 1, "work_id": "work-alpha"})
        self.success(self.apply(self.request("switch-alpha", kind="focus", expected=1, work_id="work-beta")))
        self.assertEqual(self.success(self.show())["focus"], {"revision": 2, "work_id": "work-beta"})
        self.success(self.apply(self.request("detach-alpha", kind="focus", expected=2, work_id=None)))
        detached = self.success(self.show())
        self.assertIsNone(detached["focus"]["work_id"])
        self.assertIsNone(detached["work"])
        beta = self.success(self.show(session="session-beta"))
        self.assertEqual(beta["focus"], {"revision": 1, "work_id": "work-beta"})
        reopened = self.success(self.show(session="session-reader", work_id="work-alpha"))
        self.assertIsNone(reopened["focus"])
        self.assertEqual((reopened["work"]["revision"], reopened["work"]["status"]), (1, "open"))
        self.assertEqual(reopened["sources"], [self.citation])

    def test_missing_denied_and_changed_notes_do_not_return_coordination_metadata(self):
        unknown = {"id": "private-canary-missing", "revision": self.note["revision"]}
        for record in (unknown, self.denied_note):
            with self.subTest(record=record["id"]):
                request = self.request("try-denied-note", note=record)
                self.failure(self.apply(request), "WORK_UNAVAILABLE")
        empty = self.success(self.show())
        self.assertIsNone(empty["focus"])
        self.assertIsNone(empty["work"])
        self.success(self.apply(self.request("create-work")))
        self.success(self.apply(self.request("set-focus", kind="focus")))
        changed = add_knowledge(
            self.garden,
            self.note["id"],
            "The reviewed source represented by this new note has changed.\n",
            sources=[self.citation],
        )
        self.add_session("session-alpha", "write")
        self.refresh_grant()
        self.failure(self.show(work_id="work-alpha"), "WORK_UNAVAILABLE")
        suspended = self.success(self.show())
        self.assertTrue(suspended["focus_unavailable"])
        self.assertEqual(suspended["focus"], {"revision": 1, "work_id": None})
        self.assertIsNone(suspended["work"])
        self.assertEqual(suspended["sources"], [])
        suspended_resume = self.success(self.resume())
        self.assertEqual(suspended_resume["status"], "unavailable")
        self.assertEqual(suspended_resume["focus"], suspended["focus"])
        self.assertIsNone(suspended_resume["work"])
        self.assertEqual(suspended_resume["entrypoint"]["records"], [])
        self.failure(self.resume(work_id="work-alpha"), "WORK_UNAVAILABLE")
        self.assertEqual(self.success(self.apply(
            self.request("clear-stale-focus", kind="focus", expected=1, work_id=None)
        ))["revision"], 2)
        stale = self.request("try-stale-note", expected=1)
        self.failure(self.apply(stale), "WORK_UNAVAILABLE")
        recovered = self.request("refresh-work-note", expected=1, note=self.note_pin(changed))
        self.assertEqual(self.success(self.apply(recovered))["revision"], 2)
        refreshed = self.success(self.show(work_id="work-alpha"))
        self.assertEqual(refreshed["work"]["note"], self.note_pin(changed))
        self.assertEqual(refreshed["sources"], [self.citation])
        narrowed_citation = {**self.citation, "locator": "lines:1-1"}
        same_body = add_knowledge(
            self.garden, changed["id"], "The reviewed source represented by this new note has changed.\n",
            sources=[narrowed_citation],
        )
        self.assertEqual(self.note_pin(same_body), self.note_pin(changed))
        self.add_session("session-alpha", "write")
        self.refresh_grant()
        self.failure(self.show(work_id="work-alpha"), "WORK_UNAVAILABLE")
        self.failure(self.apply(recovered), "WORK_OPERATION_CONFLICT")
        approved = self.request("refresh-work-citations", expected=2, note=self.note_pin(same_body))
        self.assertEqual(self.success(self.apply(approved))["revision"], 3)
        self.assertEqual(self.success(self.show(work_id="work-alpha"))["sources"], [narrowed_citation])

    def test_read_only_changed_and_revoked_authority_deny_before_replay(self):
        request = self.request("private-canary-operation")
        self.success(self.apply(self.request("create-work")))
        self.failure(self.apply(request, session="session-reader"), "WORK_AUTHORITY")
        scope_path, _ = self.sessions["session-alpha"]
        changed_path = self.control / "changed-session.json"
        changed_session = json.loads(scope_path.read_bytes())
        changed_session["expires_at"] = "2098-01-01T00:00:00Z"
        self.private_json(changed_path, changed_session)
        self.failure(self.command("show", "--work-id", "work-alpha", scope_path=changed_path), "WORK_AUTHORITY")
        self.bindings["revoked_sessions"].append("session-alpha")
        self.private_json(self.configuration, self.bindings)
        self.failure(self.show(work_id="work-alpha"), "SESSION_REVOKED")
        self.failure(self.resume(work_id="work-alpha"), "SESSION_REVOKED")
        self.failure(self.apply(self.control / "create-work.request.json"), "SESSION_REVOKED")
        remaining = self.success(self.show(session="session-beta", work_id="work-alpha"))
        self.assertEqual(remaining["work"]["revision"], 1)
