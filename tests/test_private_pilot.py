"""Synthetic private-pilot plans: authority, stale inputs, retention and safe reports."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scripts import private_pilot
from mindgarden.application.bindings import LocalBindings
from mindgarden.application.storage import open_vault
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.validation import ContractError
from tests.archive_fixture import diagram_members, package_bytes, package_members


class PrivatePilotTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.archive = self.root / "private-filename-canary.zip"
        self.archive.write_bytes(package_bytes(package_members()))
        self.workspace = self.root / "pilot"

    def plan(self, *, manifest_version="3.2.3", **extra):
        return private_pilot.plan(self.archive, self.workspace, classification="personal", manifest_version=manifest_version,
            owner="synthetic-owner", captured_at="2026-11-04T00:00:00Z", expires_at="2099-01-01T00:00:00Z", **extra)

    def test_unknown_or_restricted_scope_is_denied_before_source_access(self):
        with patch("scripts.private_pilot.captured_bytes", side_effect=AssertionError("Unclassified source was read")):
            with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_RUNTIME_UNAVAILABLE"):
                private_pilot.plan(self.archive, self.workspace, classification="restricted", manifest_version="3.2.3",
                    owner="synthetic-owner", captured_at="2026-11-04T00:00:00Z")
        self.assertFalse(self.workspace.exists())

    def test_source_changes_invalidate_reviewed_plan_without_writes(self):
        document = self.plan(); reviewed = digest_bytes(canonical_json(document))
        self.archive.write_bytes(self.archive.read_bytes() + b"changed")
        with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_PLAN_STALE"):
            private_pilot.apply(document, reviewed)
        self.assertFalse(self.workspace.exists())

    def test_existing_unowned_workspace_is_preserved(self):
        self.workspace.mkdir(mode=0o700); marker = self.workspace / "human.txt"; marker.write_text("Synthetic human data")
        with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_OWNERSHIP"): self.plan()
        self.assertEqual(marker.read_text(), "Synthetic human data")

    def test_normalization_repeat_preserves_original_and_emits_only_safe_report(self):
        before = self.archive.read_bytes(); document = self.plan(); reviewed = digest_bytes(canonical_json(document))
        report = private_pilot.apply(document, reviewed)
        self.assertEqual(private_pilot.apply(document, reviewed), report)
        self.assertEqual(self.archive.read_bytes(), before)
        self.assertEqual(report["status"], "partial-awaiting-reviewed-knowledge")
        for private in (str(self.root), self.archive.name, digest_bytes(before), "synthetic-malicious-command"):
            self.assertNotIn(private, canonical_json(report).decode())
        self.assertEqual(report["report_review"], "private-until-owner-approves-sharing")

    def test_changed_proposal_is_not_authorized_by_an_older_completion_receipt(self):
        proposal = self.root / "proposal.json"; proposal.write_text('{}\n')
        original = self.plan(proposal=proposal)
        reviewed = digest_bytes(canonical_json(original))
        modified = deepcopy(original); modified["before"] = "after-digest"
        modified["proposal_sha256"] = "0" * 64
        with patch("scripts.private_pilot.plan", return_value=modified), \
                patch("scripts.private_pilot.state", return_value=({"receipts": {reviewed: {"after": "after-digest"}}}, "after-digest")):
            with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_PLAN_STALE"):
                private_pilot.apply(original, reviewed)

    def test_attachment_selection_is_reviewed_and_cannot_change_in_place(self):
        members = diagram_members()
        original = package_bytes(members)
        self.archive.write_bytes(original)
        with self.assertRaisesRegex(ContractError, "ARCHIVE_SELECTION"):
            self.plan(manifest_version="2.0.2", attachments={"mode": "selected", "asset_ids": ["asset-unknown"]})
        self.assertFalse(self.workspace.exists())
        document = self.plan(manifest_version="2.0.2", attachments={"mode": "selected", "asset_ids": ["asset-diagram"]})
        digest = digest_bytes(canonical_json(document))
        broader = deepcopy(document)
        broader["attachment_selection"] = {"mode": "all", "asset_ids": []}
        with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_PLAN_STALE"):
            private_pilot.apply(broader, digest)
        self.assertFalse(self.workspace.exists())

        report = private_pilot.apply(document, digest)
        self.assertEqual(private_pilot.apply(document, digest), report)
        self.assertEqual(self.archive.read_bytes(), original)
        vault = open_vault(LocalBindings.load(self.workspace / "bindings.json"), "pilot-vault")
        blobs = [vault.get(item["content_id"]) for item in vault.audit()["objects"]]
        self.assertIn(original, blobs)
        self.assertIn(members["assets/diagram.png"], blobs)
        self.assertNotIn(members["assets/scratch.png"], blobs)
        self.assertNotIn("asset-diagram", canonical_json(report).decode())
        with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_SELECTION_CHANGED"):
            self.plan(manifest_version="2.0.2", attachments=broader["attachment_selection"])

    def test_ingest_refuses_a_valid_archive_replaced_after_outer_plan_check(self):
        self.archive.write_bytes(package_bytes(diagram_members()))
        document = self.plan(manifest_version="2.0.2")
        reviewed = digest_bytes(canonical_json(document))
        launch = private_pilot.cli

        def replace_before_ingest(arguments, **kwargs):
            if arguments[0] == "ingest" and "--plan" in arguments:
                self.archive.write_bytes(package_bytes(diagram_members(revision=2)))
            return launch(arguments, **kwargs)

        with patch("scripts.private_pilot.cli", side_effect=replace_before_ingest):
            with self.assertRaisesRegex(private_pilot.PilotError, "PILOT_PLAN_STALE"):
                private_pilot.apply(document, reviewed)
        vault = open_vault(LocalBindings.load(self.workspace / "bindings.json"), "pilot-vault")
        self.assertEqual(vault.audit()["objects"], [])
