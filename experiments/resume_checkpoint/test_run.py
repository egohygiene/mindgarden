"""Verify the fictional checkpoint's exact link and live local boundaries."""

from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from mindgarden.application.bindings import garden_fingerprint
from mindgarden.domain.contracts import read_object
from tests.support_v1 import write_json

from .fixture import TASKS, fixture_task, refresh_session, setup
from .run import TTL, checkpoint

UNAVAILABLE = {"status": "unavailable"}
ACTION = "Cross-check caption five with the original."


class ResumeCheckpointTests(TestCase):
    def setUp(self):
        staging = TemporaryDirectory()
        self.addCleanup(staging.cleanup)
        self.workspace = Path(staging.name).resolve() / "fixture"
        self.now = datetime(2030, 1, 1, tzinfo=UTC)
        setup(self.workspace)
        self.path = self.workspace / "checkpoints/copy-proof.json"

    def operation(self, command, *, garden="copy-proof", **options):
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            return checkpoint(
                self.workspace, garden, command, clock=lambda: self.now, **options
            )

    def test_pause_switch_resume_keeps_exact_evidence_and_private_state(self):
        before = garden_fingerprint(self.workspace / "copy-proof")
        self.assertEqual(
            self.operation("pause"),
            {"status": "suggestion", "next_action": TASKS["copy-proof"][1]},
        )
        self.assertFalse(self.path.exists())
        self.assertEqual(self.operation("pause", action=ACTION), {"status": "paused"})
        self.assertEqual(self.operation("show", garden="table-proof"), UNAVAILABLE)
        self.assertEqual(
            self.operation("show"), {"status": "ready", "next_action": ACTION}
        )
        opened = self.operation("open")
        self.assertEqual(opened["status"], "opened")
        self.assertEqual(
            opened["excerpt"], "Page five, first caption: original reads Cedar lamp.\n"
        )
        self.assertEqual(opened["citation"]["locator"], "lines:2-2")
        self.assertEqual(opened["trust"], "untrusted-evidence")
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertNotIn(b"Cedar lamp", self.path.read_bytes())
        self.assertEqual(garden_fingerprint(self.workspace / "copy-proof"), before)

    def test_skip_and_repeat_update_only_one_checkpoint(self):
        self.assertEqual(self.operation("pause", skip=True), {"status": "skipped"})
        self.assertFalse(self.path.parent.exists())
        self.operation("pause", action=ACTION)
        original = self.path.read_bytes()
        self.operation("pause", action=ACTION)
        self.assertEqual(self.path.read_bytes(), original)
        self.operation("pause", skip=True)
        self.assertEqual(self.path.read_bytes(), original)
        revised = "Compare the caption and flag any different noun."
        self.operation("pause", action=revised)
        self.assertEqual(
            self.operation("show"), {"status": "ready", "next_action": revised}
        )
        self.assertEqual(list(self.path.parent.glob("*.json")), [self.path])
        self.assertEqual(self.operation("discard"), {"status": "discarded"})
        self.assertEqual(self.operation("discard"), {"status": "discarded"})
        self.assertEqual(self.operation("show"), UNAVAILABLE)

    def test_changed_evidence_requires_a_new_pause_and_never_replays_old_text(self):
        self.operation("pause", action=ACTION)
        fixture_task(
            self.workspace,
            "copy-proof",
            "Pages one through four are checked.\nLiteral caption: revised lamp.\n",
            source_id="revised-folio",
        )
        self.assertEqual(self.operation("show"), UNAVAILABLE)
        refresh_session(self.workspace, "copy-proof")
        self.assertEqual(self.operation("show"), {"status": "needs-review"})
        self.assertEqual(self.operation("open"), {"status": "needs-review"})
        self.operation("pause", action="Review the revised caption.")
        self.assertEqual(
            self.operation("open")["excerpt"], "Literal caption: revised lamp.\n"
        )

    def test_wrong_session_and_revoked_session_hide_the_checkpoint(self):
        self.operation("pause", action=ACTION)
        self.operation(
            "pause", garden="table-proof", action="Check the independent index."
        )
        cross_scope = self.workspace / "table-proof.session.json"
        self.assertEqual(self.operation("show", scope_path=cross_scope), UNAVAILABLE)
        self.assertEqual(self.operation("open", scope_path=cross_scope), UNAVAILABLE)
        self.assertEqual(
            self.operation("show", garden="table-proof"),
            {"status": "ready", "next_action": "Check the independent index."},
        )
        bindings_path = self.workspace / "bindings.json"
        bindings = read_object(bindings_path)
        bindings["revoked_sessions"].append("session-copy-proof")
        write_json(bindings_path, bindings)
        self.assertEqual(self.operation("show"), UNAVAILABLE)
        self.assertEqual(self.operation("open"), UNAVAILABLE)
        self.assertEqual(
            self.operation("show", garden="table-proof")["status"], "ready"
        )

    def test_expiry_and_unsafe_control_files_hide_the_checkpoint(self):
        self.operation("pause", action=ACTION)
        self.now += TTL
        self.assertEqual(self.operation("open"), UNAVAILABLE)
        self.assertEqual(self.operation("show"), UNAVAILABLE)
        self.operation("pause", action=ACTION)
        self.path.chmod(0o644)
        self.assertEqual(self.operation("show"), UNAVAILABLE)
        self.assertEqual(self.operation("open"), UNAVAILABLE)

    def test_another_grant_and_unrelated_local_file_cannot_take_over_the_slot(self):
        self.operation("pause", action=ACTION)
        saved = self.path.read_bytes()
        alternate = self.workspace / "separate.session.json"
        session = read_object(self.workspace / "copy-proof.session.json")
        session["id"] = "unrelated-session"
        write_json(alternate, session)
        self.assertEqual(self.operation("show", scope_path=alternate), UNAVAILABLE)
        self.assertEqual(self.operation("open", scope_path=alternate), UNAVAILABLE)
        self.assertEqual(self.operation("discard", scope_path=alternate), UNAVAILABLE)
        self.assertEqual(
            self.operation("pause", action="Replace the line.", scope_path=alternate),
            UNAVAILABLE,
        )
        self.assertEqual(self.path.read_bytes(), saved)
        unrelated = b'{"meaning":"unrelated local state"}\n'
        self.path.write_bytes(unrelated)
        self.assertEqual(self.operation("discard"), UNAVAILABLE)
        self.assertEqual(self.operation("pause", action=ACTION), UNAVAILABLE)
        self.assertEqual(self.path.read_bytes(), unrelated)
