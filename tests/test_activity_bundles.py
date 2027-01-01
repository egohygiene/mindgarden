"""Owner-produced fictional archives through real ingestion and scoped replay."""

import json
import os
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from experiments.activity_digest.bundles import MIME, project
from mindgarden.application.bindings import garden_fingerprint
from mindgarden.application.ingestion import apply_ingestion, build_ingestion_plan
from mindgarden.application.query import QueryContext
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.application.source_evidence import resolve_source_evidence
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from tests import test_source_adapters as fixtures
from tests.support_v1 import write_json, write_session

GARDEN = "synthetic-garden"
REPO = "github-42"
FIXTURES = Path(__file__).parent / "fixtures/captured-source"


class CapturedActivityTests(unittest.TestCase):
    def setUp(self):
        fixtures.SourceAdapterTests.setUp(self)
        self.enterContext(patch("socket.socket", side_effect=AssertionError("network")))
        self.captures = []
        grants = {}
        for step in (1, 2, 3):
            package = FIXTURES / f"github-{step}.zip"
            plan = build_ingestion_plan(
                self.bindings,
                GARDEN,
                "synthetic-vault",
                package,
                {
                    **self.metadata,
                    "media_type": MIME,
                    "origin": "urn:fixture:github-42",
                    "captured_at": f"2026-02-0{step}T12:00:00Z",
                },
                manifest_version="1",
            )
            apply_ingestion(plan, plan.digest, self.bindings, "synthetic-vault")
            (capture,) = [
                Path(path).stem
                for path in plan.files
                if path.startswith("sources/capture-")
            ]
            self.captures.append(capture)
            for item in plan.inputs["normalized_sources"]:
                member = item["metadata"]["original_selector"]["member"]
                if member.startswith(
                    (
                        "normalized/repository-",
                        "normalized/issue-",
                        "normalized/pull-request-",
                    )
                ):
                    grants[item["source"]["id"]] = item["source"]
        self.session_path = self.root / "reader-a.json"
        self.session = write_session(
            self.session_path, self.configuration, writable=None
        )
        self.session.update(
            id="reader-a",
            source_grants=list(grants.values()),
            allowed_review_states=["unreviewed"],
            projections=["assets", "source-evidence"],
            request_scope=local_scope(publication="never-exportable"),
        )
        self.session["budgets"]["max_context_bytes"] = 200000
        self.context = self.authorize(self.session, self.session_path)
        self.initial = garden_fingerprint(self.workspace)

    def authorize(self, session, path):
        write_json(path, bind_session_revisions(self.configuration, session))
        return QueryContext.load(self.configuration, path)

    def read(self, count=3, **kwargs):
        return project(self.context, GARDEN, [REPO], self.captures[:count], **kwargs)

    def test_replay_matches_clean_rebuild_and_reopens_evidence(self):
        first = self.read(1)
        duplicate = project(
            self.context, GARDEN, [REPO], self.captures[:1] * 2, previous=first
        )
        self.assertEqual(duplicate["digest"]["changes"], [])
        self.assertLess(len(canonical_json(duplicate)), len(canonical_json(first)))
        changes = self.read(previous=first)
        self.assertEqual(len(changes["digest"]["changes"]), 5)
        clean = self.read()
        self.assertEqual(clean, self.read(previous=first, response=changes))
        self.assertEqual(clean, self.read(previous=first, prefer_smaller=True))
        self.assertEqual(duplicate, self.read(1, previous=first, prefer_smaller=True))
        self.assertEqual(clean["heads"][REPO]["status"], "partial")
        self.assertEqual(clean["digest"]["repositories"][0]["label"], "another/orchard")
        rows = clean["digest"]["activity"]
        self.assertEqual(
            {r["id"]: r["state"] for r in rows}, {"101": "closed", "102": "merged"}
        )
        for row in rows + clean["digest"]["repositories"]:
            evidence = row["evidence"]
            source = {
                "garden": GARDEN,
                "id": evidence["source"],
                "revision": evidence["revision"],
            }
            result = resolve_source_evidence(
                self.context, source, evidence["locator"], evidence["sha256"]
            )
            original = json.loads(result["text"])
            self.assertEqual(
                (original["id"], original["state"]), (row["id"], row["state"])
            )
            self.assertEqual(digest_bytes(result["text"].encode()), evidence["sha256"])
        self.assertEqual(self.initial, garden_fingerprint(self.workspace))

    def test_wrong_reader_bad_cursor_and_revocation(self):
        first = self.read(1)
        second_context = self.authorize(
            {**self.session, "id": "reader-b"}, self.root / "reader-b.json"
        )
        second = project(second_context, GARDEN, [REPO], self.captures, previous=first)
        self.assertIn("repositories", second["digest"])
        self.assertNotEqual(
            second["digest"]["cursor"]["scope"], first["digest"]["cursor"]["scope"]
        )
        for cursor in (
            {},
            {**first["digest"]["cursor"], "revision": "sha256:" + "0" * 64},
        ):
            self.assertEqual(
                self.read(previous={"digest": {"cursor": cursor}}), self.read()
            )
        bindings = json.loads(self.configuration.read_text())
        bindings["revoked_sessions"].append("reader-a")
        ensure = self.context.ensure_output

        def revoke_before_output(content):
            write_json(self.configuration, bindings)
            ensure(content)

        with (
            patch.object(
                self.context, "ensure_output", side_effect=revoke_before_output
            ),
            self.assertRaises(ContractError),
        ):
            self.read(previous=first)
        with self.assertRaises(ContractError):
            self.read(previous=first)
        self.assertEqual(project(second_context, GARDEN, [REPO], self.captures), second)

    def test_reject_missing_grant_or_parent_and_wrong_selection(self):
        for captures in [self.captures[1:], self.captures[::2], self.captures[::-1]]:
            with self.assertRaises(ContractError):
                project(self.context, GARDEN, [REPO], captures)
        with self.assertRaises(ContractError):
            project(self.context, GARDEN, ["github-77"], self.captures)
        session = deepcopy(self.session)
        session["source_grants"].pop()
        self.context = self.authorize(session, self.session_path)
        with self.assertRaises(ContractError):
            self.read()

    def test_reject_changed_receipt_scope_and_oversized_output(self):
        first = self.read(1)
        changes = self.read(previous=first)
        changes["digest"]["changes"][0]["event"]["summary"] = "untrusted"
        with self.assertRaises(ContractError):
            self.read(previous=first, response=changes)
        for budget in ["max_context_bytes", "max_output_bytes", "max_results"]:
            session = deepcopy(self.session)
            session["budgets"][budget] = 1 if budget == "max_results" else 256
            self.context = self.authorize(session, self.session_path)
            with self.assertRaises(ContractError):
                self.read()

    def test_private_cli_round_trip_and_uniform_denial(self):
        def run(n, *options):
            command = [
                sys.executable,
                "-B",
                "-m",
                "experiments.activity_digest.bundles",
                "--local-config",
                str(self.configuration),
                "--scope",
                str(self.session_path),
                "--garden-id",
                GARDEN,
                "--repository",
                REPO,
            ]
            for key in self.captures[:n]:
                command.extend(["--capture", key])
            return subprocess.run(
                [*command, *options],
                capture_output=True,
                check=False,
                env={
                    **os.environ,
                    "PYTHONPATH": str(Path(__file__).parents[1] / "src"),
                },
            )

        def save(name, result):
            self.assertEqual(result.returncode, 0, result.stderr)
            path = self.root / name
            path.write_bytes(result.stdout)
            path.chmod(0o600)
            return str(path)

        previous = save("baseline.json", run(2))
        changes = save("changes.json", run(3, "--previous", previous))
        replay = run(3, "--previous", previous, "--response", changes)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stdout, canonical_json(self.read()))
        bad = run(1, "--capture", "sensitive-canary")
        self.assertEqual(bad.returncode, 3)
        self.assertEqual(bad.stdout, b"")
        self.assertNotIn(b"sensitive-canary", bad.stderr)

    def test_reject_tampered_archive_before_producing_output(self):
        self.input.write_bytes(
            (FIXTURES / "github-1.zip")
            .read_bytes()
            .replace(b"fictional/grove", b"fictional/other")
        )
        with self.assertRaises(ContractError):
            build_ingestion_plan(
                self.bindings,
                GARDEN,
                "synthetic-vault",
                self.input,
                {**self.metadata, "media_type": MIME},
                manifest_version="1",
            )
