"""Append-only private move/merge authority, reference and rollback proofs."""

from copy import deepcopy
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
from select import select
import shutil
import signal
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.bindings import LocalBindings, garden_fingerprint
from mindgarden.application.curation import apply_curation, build_curation_plan
from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.ingestion import apply_ingestion
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import search_payload
from mindgarden.application.routing import snapshots_for
from mindgarden.application.routing_lifecycle import build_transition_plan
from mindgarden.application.transactions import journal_path, recover_routing
from mindgarden.domain.contracts import canonical_json
from mindgarden.domain.routing_transitions import canonical_reference, retired_references
from mindgarden.domain.validation import ContractError
from mindgarden.domain.garden import inspect_garden
from mindgarden.application.storage import content_resolver
from mindgarden.interfaces.cli import main
from tests import test_source_adapters as fixtures
from tests.support_v1 import TIME, add_knowledge, create_garden, reference, write_json, write_session


PAUSE_ROUTE = r'''
from contextlib import contextmanager
from pathlib import Path
import signal
import sys
from unittest.mock import patch

from mindgarden.application import transactions
from mindgarden.application.bindings import LocalBindings
from mindgarden.application.routing_lifecycle import build_transition_plan

phase, config, request, digest = sys.argv[1:]
write_journal = transactions.atomic_journal
open_stream = transactions.os.fdopen
opened = 0

def wait_for_termination():
    print("ready", flush=True)
    signal.pause()
    raise AssertionError("expected termination")

def interrupt_before_prepared(path, document):
    if phase == "before-prepared" and document["state"] == "prepared":
        wait_for_termination()
    return write_journal(path, document)

@contextmanager
def interrupt_second_marker(descriptor, mode, **options):
    global opened
    if mode == "wb":
        opened += 1
    with open_stream(descriptor, mode, **options) as stream:
        if phase == "during-lock" and mode == "wb" and opened == 3:
            stream.write(b'{\n  "plan_sha')
            stream.flush()
            wait_for_termination()
        yield stream

plan = build_transition_plan(LocalBindings.load(Path(config)), Path(request))
with patch.object(transactions, "atomic_journal", interrupt_before_prepared), patch.object(
    transactions.os, "fdopen", interrupt_second_marker
):
    plan.apply(digest)
'''


class RoutingLifecycleTests(unittest.TestCase):
    def setUp(self):
        fixtures.SourceAdapterTests.setUp(self)
        imported = fixtures.SourceAdapterTests.plan(self)
        apply_ingestion(imported, imported.digest, self.bindings, "synthetic-vault")
        self.evidence = imported.inputs["normalized_sources"][0]["evidence"]
        self.original = add_knowledge(self.workspace, sources=self.evidence)
        self.original.update(aliases=["Synthetic alias"], tags=["synthetic-tag"])
        write_json(self.workspace / ".garden/knowledge/synthetic-prompt.json", self.original)
        configuration = json.loads(self.configuration.read_text())
        self.destination = self.root / "other-garden"; create_garden(self.destination, "other-garden")
        configuration["gardens"].append({**deepcopy(configuration["gardens"][0]), "id":"other-garden", "root":str(self.destination)})
        write_json(self.configuration, configuration); self.bindings = LocalBindings.load(self.configuration)
        self.request_path = self.root / "transition.json"
        self.request = {"schema":"mindgarden.routing-transition/v1", "id":"synthetic-move", "operation":"move", "created_at":TIME,
            "from":[reference("synthetic-garden", self.original["id"], self.original["content"]["sha256"])],
            "to":reference("other-garden", "moved-prompt"), "review":self.original["review"],
            "authority":{"kind":"human", "id":"synthetic-reviewer"}, "rationale":"Reviewed synthetic private move."}

    def plan(self):
        write_json(self.request_path, self.request)
        return build_transition_plan(self.bindings, self.request_path)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux routing process termination checkpoint")
    def test_process_termination_during_lock_and_before_prepared_recovers_exact_move(self):
        plan = self.plan()
        journal = journal_path(self.bindings, plan.digest)
        canonical = self.workspace / ".garden/knowledge/synthetic-prompt.json"
        original = canonical.read_bytes()
        vault = self.vault.audit()
        roots = [self.bindings.garden(garden)["root"] for garden in sorted(self.bindings.gardens)]
        before = {root: garden_fingerprint(root) for root in roots}
        recovery = ["route", "--local-config", str(self.configuration), "--recover", "--plan-digest", plan.digest]
        unrelated = self.workspace / ".mindgarden-route-stage-unrelated"
        unrelated.mkdir()
        canary = unrelated / "keep.txt"
        canary.write_bytes(b"Unrelated fictional data.\n")

        for phase in ("during-lock", "before-prepared"):
            with self.subTest(phase=phase):
                arguments = [sys.executable, "-B", "-c", PAUSE_ROUTE, phase, str(self.configuration),
                             str(self.request_path), plan.digest]
                with subprocess.Popen(
                    arguments, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    env={"PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")},
                ) as worker:
                    try:
                        readable, _, _ = select([worker.stdout], [], [], 30)
                        self.assertTrue(readable, "routing worker did not reach the interruption point")
                        if worker.stdout.readline() != b"ready\n":
                            _stdout, stderr = worker.communicate(timeout=5)
                            self.fail(stderr.decode())
                        pending = journal.read_bytes()
                        self.assertEqual(json.loads(pending)["state"], "staging")
                        with redirect_stderr(StringIO()) as diagnostics:
                            self.assertEqual(main(recovery), 3)
                        self.assertIn("RECOVERY_BUSY", diagnostics.getvalue())
                        self.assertEqual(journal.read_bytes(), pending)
                    finally:
                        if worker.poll() is None:
                            worker.kill()
                    self.assertEqual(worker.wait(timeout=10), -signal.SIGKILL)

                self.assertEqual({root: garden_fingerprint(root) for root in roots}, before)
                self.assertTrue(any((root / ".mindgarden-write.lock").exists() for root in roots))
                if phase == "before-prepared":
                    canonical.write_bytes(original + b"\n")
                    with redirect_stderr(StringIO()) as diagnostics:
                        self.assertEqual(main(recovery), 3)
                    self.assertIn("RECOVERY_CHANGED", diagnostics.getvalue())
                    self.assertEqual(journal.read_bytes(), pending)
                    canonical.write_bytes(original)

                with redirect_stdout(StringIO()) as output:
                    self.assertEqual(main(recovery), 0)
                self.assertEqual(json.loads(output.getvalue())["state"], "rolled-back")
                self.assertEqual({root: garden_fingerprint(root) for root in roots}, before)
                self.assertFalse(journal.exists())
                for root in roots:
                    self.assertFalse((root / ".mindgarden-write.lock").exists())
                    self.assertEqual(set(root.glob(".mindgarden-route-*")) - {unrelated}, set())
                self.assertEqual(canary.read_bytes(), b"Unrelated fictional data.\n")

        self.assertEqual(self.plan().digest, plan.digest)
        self.assertTrue(plan.apply(plan.digest))
        self.assertFalse(plan.apply(plan.digest))
        self.assertEqual(canonical.read_bytes(), original)
        self.assertEqual(self.vault.audit(), vault)
        session = self.root / "recovered-session.json"
        write_session(session, self.configuration)
        context = QueryContext.load(self.configuration, session)
        [home] = search_payload(context, "evidence")["results"]
        self.assertEqual((home["reference"]["garden"], home["reference"]["id"]), ("other-garden", "moved-prompt"))
        self.assertEqual(home["sources"], self.evidence)
        self.assertIn("Keep exact evidence.", resolve_evidence(context, **self.evidence[0])["text"])

    def test_move_preserves_originals_aliases_and_one_searchable_home(self):
        before = {p:p.read_bytes() for p in (self.workspace / ".garden").rglob("*") if p.is_file()}
        plan = self.plan()
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            self.assertTrue(plan.apply(plan.digest)); self.assertFalse(plan.apply(plan.digest))
            again = self.plan(); self.assertFalse(again.apply(again.digest))
        for path, content in before.items(): self.assertEqual(path.read_bytes(), content)
        snapshots = snapshots_for(self.bindings)
        records = [record for snapshot in snapshots.values() for record in snapshot.records.values()]
        target = canonical_reference(self.request["from"][0], records)
        self.assertEqual(target["garden"], "other-garden")
        self.assertEqual(target["id"], "moved-prompt")
        session = self.root / "session.json"; write_session(session, self.configuration)
        result = search_payload(QueryContext.load(self.configuration, session), "evidence")
        self.assertEqual([r["reference"]["id"] for r in result["results"]], ["moved-prompt"])
        self.assertEqual(result["results"][0]["sources"], self.evidence)
        moved = json.loads((self.destination / ".garden/knowledge/moved-prompt.json").read_text())
        self.assertEqual(moved["aliases"], self.original["aliases"])
        self.assertEqual(moved["tags"], self.original["tags"])
        # A session selecting only the old garden must not resurrect the old home.
        write_session(session, self.configuration, readable_ids=["synthetic-garden"])
        self.assertEqual(search_payload(QueryContext.load(self.configuration, session), "evidence")["results"], [])

    def test_reviewed_rename_changes_knowledge_id_and_preserves_exact_history(self):
        self.request["to"] = reference("synthetic-garden", "renamed-prompt")
        self.request["rationale"] = "Reviewed synthetic rename in the same garden."
        original_files = {
            path: path.read_bytes()
            for path in (self.workspace / ".garden").rglob("*")
            if path.is_file()
        }
        other_garden = garden_fingerprint(self.destination)
        original_vault = self.vault.audit()

        plan = self.plan()
        self.assertTrue(plan.apply(plan.digest))
        self.assertFalse(plan.apply(plan.digest))
        replay = self.plan()
        self.assertFalse(replay.apply(replay.digest))
        for path, content in original_files.items():
            self.assertEqual(path.read_bytes(), content)
        self.assertEqual(garden_fingerprint(self.destination), other_garden)
        self.assertEqual(self.vault.audit(), original_vault)

        records = [
            record
            for snapshot in snapshots_for(self.bindings).values()
            for record in snapshot.records.values()
        ]
        self.assertEqual(
            canonical_reference(self.request["from"][0], records),
            reference("synthetic-garden", "renamed-prompt", self.original["content"]["sha256"]),
        )
        session = self.root / "rename-session.json"
        write_session(session, self.configuration, readable_ids=["synthetic-garden"])
        results = search_payload(QueryContext.load(self.configuration, session), "evidence")["results"]
        self.assertEqual([item["reference"]["id"] for item in results], ["renamed-prompt"])
        self.assertEqual(results[0]["sources"], self.evidence)

    def test_renamed_destination_keeps_logical_home_and_exact_evidence(self):
        plan = self.plan()
        self.assertTrue(plan.apply(plan.digest))
        before = garden_fingerprint(self.destination)
        vault = self.vault.audit()
        renamed = self.root / "renamed-private-mount"
        self.destination.rename(renamed)
        configuration = json.loads(self.configuration.read_text())
        for binding in configuration["gardens"]:
            if binding["id"] == "other-garden":
                binding["root"] = str(renamed)
        write_json(self.configuration, configuration)
        self.bindings = LocalBindings.load(self.configuration)
        self.assertEqual(garden_fingerprint(renamed), before)
        snapshots = snapshots_for(self.bindings)
        records = [record for snapshot in snapshots.values() for record in snapshot.records.values()]
        self.assertEqual(canonical_reference(self.request["from"][0], records)["garden"], "other-garden")
        self.assertNotIn(str(renamed).encode(), canonical_json(records))
        session = self.root / "renamed-session.json"
        write_session(session, self.configuration)
        result = search_payload(QueryContext.load(self.configuration, session), "evidence")
        self.assertEqual([item["reference"]["id"] for item in result["results"]], ["moved-prompt"])
        self.assertEqual(result["results"][0]["sources"], self.evidence)
        repeated = self.plan()
        self.assertFalse(repeated.apply(repeated.digest))
        self.assertEqual(self.vault.audit(), vault)

    def test_stale_request_and_second_cutover_failure_leave_original_state(self):
        plan = self.plan(); self.request["rationale"] = "Changed review."; write_json(self.request_path, self.request)
        before = {garden:garden_fingerprint(binding["root"]) for garden,binding in self.bindings.gardens.items()}
        with self.assertRaisesRegex(ContractError, "PLAN_STALE"): plan.apply(plan.digest)
        plan = self.plan(); replace = os.replace; selected = 0
        def fail(source, destination):
            nonlocal selected
            if Path(source).name.startswith(".mindgarden-route-stage-") and Path(destination).name == ".garden":
                selected += 1
                if selected == 2: raise OSError("Synthetic second cutover failure")
            return replace(source, destination)
        with patch("os.replace", side_effect=fail):
            with self.assertRaises(OSError): plan.apply(plan.digest)
        self.assertEqual(before, {garden:garden_fingerprint(binding["root"]) for garden,binding in self.bindings.gardens.items()})
        self.assertTrue(plan.apply(plan.digest))

    def test_committed_recovery_resumes_after_partially_removing_a_backup(self):
        plan = self.plan()
        with (
            patch(
                "mindgarden.application.transactions._recover_routing",
                side_effect=OSError("Synthetic interruption before committed cleanup"),
            ),
            self.assertRaises(OSError),
        ):
            plan.apply(plan.digest)
        journal = journal_path(self.bindings, plan.digest)
        committed = json.loads(journal.read_bytes())
        self.assertEqual(committed["state"], "committed")
        self.assertEqual(len(committed["entries"]), 2)
        first, second = committed["entries"]
        first_backup = self.bindings.garden(first["garden"])["root"] / first["backup"]
        second_backup = self.bindings.garden(second["garden"])["root"] / second["backup"]
        fingerprints = {
            entry["garden"]: entry["after"] for entry in committed["entries"]
        }
        remove_tree = shutil.rmtree

        with (
            patch(
                "mindgarden.application.transactions.atomic_journal",
                side_effect=OSError("Synthetic journal write failure"),
            ),
            patch(
                "mindgarden.application.transactions.shutil.rmtree",
                side_effect=AssertionError("Cleanup began before checkpoint"),
            ),
            self.assertRaisesRegex(OSError, "journal write failure"),
        ):
            recover_routing(self.bindings, plan.digest)
        self.assertEqual(json.loads(journal.read_bytes()), committed)
        self.assertTrue((first_backup / "garden.json").is_file())
        self.assertTrue((second_backup / "garden.json").is_file())

        def interrupt_cleanup(path, *args, **kwargs):
            if path == second_backup:
                # Simulate rmtree deleting one file before its caller is stopped.
                (path / "garden.json").unlink()
                raise OSError("Synthetic interruption during backup removal")
            return remove_tree(path, *args, **kwargs)

        with (
            patch("mindgarden.application.transactions.shutil.rmtree", side_effect=interrupt_cleanup),
            self.assertRaisesRegex(OSError, "during backup removal"),
        ):
            recover_routing(self.bindings, plan.digest)
        self.assertFalse(first_backup.exists())
        self.assertTrue(second_backup.is_dir())
        self.assertFalse((second_backup / "garden.json").exists())
        cleanup_bytes = journal.read_bytes()
        self.assertRegex(json.loads(cleanup_bytes)["cleanup_sha256"], r"^[0-9a-f]{64}$")
        for entry in committed["entries"]:
            root = self.bindings.garden(entry["garden"])["root"]
            self.assertTrue((root / ".mindgarden-write.lock").is_file())

        # Even with cleanup authorized, every selected canonical tree must match
        # before any remaining backup can be removed.
        canonical = self.destination / ".garden/knowledge/moved-prompt.md"
        exact = canonical.read_bytes()
        canonical.write_bytes(exact + b"Changed outside the reviewed transaction.\n")
        with self.assertRaisesRegex(ContractError, "RECOVERY_CHANGED"):
            recover_routing(self.bindings, plan.digest)
        self.assertTrue(second_backup.is_dir())
        canonical.write_bytes(exact)

        unrelated = self.root / "unrelated"
        unrelated.mkdir()
        canary = unrelated / "keep.md"
        canary.write_text("Synthetic unrelated file.\n")
        link = second_backup / "unexpected-link"
        link.symlink_to(unrelated, target_is_directory=True)
        with self.assertRaisesRegex(ContractError, "RECOVERY_PATH|PATH_SYMLINK"):
            recover_routing(self.bindings, plan.digest)
        self.assertTrue(second_backup.is_dir())
        self.assertEqual(canary.read_text(), "Synthetic unrelated file.\n")
        link.unlink()

        # A path with the expected prefix still has to match the journal that
        # was verified before discarding any backups.
        misplaced = json.loads(cleanup_bytes)
        other_backup = second_backup.with_name(".mindgarden-route-backup-unrelated")
        other_backup.mkdir()
        (other_backup / "keep.md").write_text("Synthetic unrelated backup.\n")
        misplaced["entries"][1]["backup"] = other_backup.name
        write_json(journal, misplaced)
        with self.assertRaisesRegex(ContractError, "RECOVERY_INVALID"):
            recover_routing(self.bindings, plan.digest)
        self.assertTrue(second_backup.is_dir())
        self.assertEqual((other_backup / "keep.md").read_text(), "Synthetic unrelated backup.\n")
        journal.write_bytes(cleanup_bytes)

        result = recover_routing(self.bindings, plan.digest)
        self.assertEqual(result["state"], "committed")
        self.assertEqual(result["gardens"], 2)
        self.assertFalse(journal.exists())
        for entry in committed["entries"]:
            root = self.bindings.garden(entry["garden"])["root"]
            self.assertEqual(garden_fingerprint(root), fingerprints[entry["garden"]])
            self.assertFalse((root / entry["backup"]).exists())
            self.assertFalse((root / entry["stage"]).exists())
            self.assertFalse((root / ".mindgarden-write.lock").exists())
        self.assertFalse(plan.apply(plan.digest))

    def test_incomplete_rollback_never_discards_a_corrupted_last_original(self):
        plan = self.plan()
        replace = os.replace

        def interrupt_selection_and_rollback(source, destination):
            if Path(source).name.startswith((".mindgarden-route-stage-", ".mindgarden-route-backup-")):
                raise OSError("Synthetic interruption selecting or restoring a tree")
            return replace(source, destination)

        with (
            patch("mindgarden.application.transactions.os.replace", side_effect=interrupt_selection_and_rollback),
            self.assertRaises(OSError),
        ):
            plan.apply(plan.digest)
        journal = journal_path(self.bindings, plan.digest)
        # The pre-existing v1 pending journal and lock format still recovers.
        pending = json.loads(journal.read_bytes())
        pending["schema"] = "mindgarden.routing-journal/v1"
        pending.pop("token")
        write_json(journal, pending)
        for item in pending["entries"]:
            target = self.bindings.garden(item["garden"])["root"]
            write_json(target / ".mindgarden-write.lock", {
                "schema": "mindgarden.routing-lock/v1", "plan_sha256": plan.digest,
            })
        pending_bytes = journal.read_bytes()
        self.assertEqual(pending["state"], "selecting")
        entry = pending["entries"][0]
        root = self.bindings.garden(entry["garden"])["root"]
        original = root / entry["backup"] / "garden.json"
        exact = original.read_bytes()
        original.write_bytes(exact + b"\n")
        bindings = LocalBindings.load(self.configuration, allow_interrupted=True)
        with self.assertRaisesRegex(ContractError, "RECOVERY_CORRUPTED"):
            recover_routing(bindings, plan.digest)
        self.assertEqual(journal.read_bytes(), pending_bytes)
        self.assertEqual(original.read_bytes(), exact + b"\n")
        self.assertFalse((root / ".garden").exists())
        original.write_bytes(exact)
        self.assertEqual(recover_routing(bindings, plan.digest)["state"], "rolled-back")
        self.assertEqual(garden_fingerprint(root), entry["before"])
        self.assertTrue(plan.apply(plan.digest))

    def test_review_scope_and_complex_transfer_fail_closed(self):
        self.request["authority"] = {"kind":"human", "id":"unrelated-reviewer"}
        with self.assertRaisesRegex(ContractError, "REVIEW_AUTHORITY"): self.plan()
        self.request["authority"]["id"] = "synthetic-reviewer"
        self.request["from"][0]["revision"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ContractError, "PLAN_STALE"): self.plan()
        self.request["from"][0]["revision"] = "sha256:" + self.original["content"]["sha256"]
        self.request["to"] = deepcopy(self.request["from"][0])
        with self.assertRaisesRegex(ContractError, "ROUTE_TRANSITION_CYCLE"): self.plan()

    def test_merge_requires_reviewed_exact_lineage_before_retirement(self):
        second = add_knowledge(self.workspace, "second-prompt", sources=self.evidence)
        third = add_knowledge(self.workspace, "merged-prompt", sources=self.evidence)
        self.request.update(operation="merge", to=reference("synthetic-garden", third["id"], third["content"]["sha256"]))
        self.request["from"].append(reference("synthetic-garden", second["id"], second["content"]["sha256"]))
        with self.assertRaisesRegex(ContractError, "ROUTE_MERGE_LINEAGE"): self.plan()
        # Produce the accepted target through the authored curation service.
        proposal = json.loads((Path(__file__).parent / "fixtures/curation/authored-plan.json").read_text())
        candidate = next(c for c in proposal["candidates"] if c["action"] == "merge")
        candidate.update(sources=self.evidence, merge_inputs=self.request["from"])
        candidate["output"].update(id="reviewed-merge", claims=[], synapses=[])
        proposal["candidates"] = [candidate]
        path = self.root / "merge-proposal.json"; write_json(path, proposal)
        curated = build_curation_plan(self.bindings, path); apply_curation(curated, curated.digest, self.bindings)
        target = json.loads((self.workspace / ".garden/knowledge/reviewed-merge.json").read_text())
        self.request["to"] = reference("synthetic-garden", target["id"], target["content"]["sha256"])
        plan = self.plan(); self.assertTrue(plan.apply(plan.digest))
        records = [r for s in snapshots_for(self.bindings).values() for r in s.records.values()]
        self.assertEqual(len(retired_references(records)), 2)
        self.assertTrue(all(canonical_reference(ref, records) == self.request["to"] for ref in self.request["from"]))

    def test_transition_cannot_retire_a_source_as_knowledge(self):
        plan = self.plan(); plan.apply(plan.digest)
        snapshots = snapshots_for(self.bindings)
        session = self.root / "session.json"; write_session(session, self.configuration)
        context = QueryContext.load(self.configuration, session)
        path = next((self.workspace / ".garden/provenance").glob("transition-*.json"))
        receipt = json.loads(path.read_text()); source = self.evidence[0]["source"]
        receipt["artifact"] = source
        receipt["artifact_sha256"] = source["revision"][7:]
        receipt["x-routing-transition"]["from"] = source
        write_json(path, receipt)
        report = inspect_garden(self.workspace, authorized_gardens=snapshots,
                                content_resolver=content_resolver(self.bindings)).report()
        self.assertIn("REFERENCE_KIND", {item["code"] for item in report["diagnostics"]})
        with self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"):
            search_payload(context, "evidence")
