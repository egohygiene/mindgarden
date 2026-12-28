"""Exercise scoped skill install and rollback through the normal CLI."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.application.workspace_skill import WORKSPACE_SKILL, bundled_skill
from mindgarden.interfaces.cli import ExitCode, main


@unittest.skipUnless(
    sys.platform in {"linux", "darwin"}, "Workspace skill operations use POSIX controls"
)
class WorkspaceSkillTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.workspace = self.root / "selected"
        self.workspace.mkdir(mode=0o700)
        self.skill = self.workspace / WORKSPACE_SKILL

    def call(self, operation, *arguments, workspace=None, error=None):
        with (
            redirect_stdout(StringIO()) as stdout,
            redirect_stderr(StringIO()) as stderr,
        ):
            status = main(
                [
                    "skill",
                    operation,
                    "--workspace",
                    str(workspace or self.workspace),
                    *arguments,
                ]
            )
        if error:
            self.assertEqual(status, ExitCode.CONTRACT)
            self.assertEqual(stdout.getvalue(), "")
            self.assertIn(error + ":", stderr.getvalue())
        else:
            self.assertEqual(status, ExitCode.SUCCESS, stderr.getvalue())
            return json.loads(stdout.getvalue())

    def test_exact_install_and_remove_are_idempotent_scoped_and_offline(self):
        marker = self.workspace / "unrelated.txt"
        marker.write_bytes(b"Synthetic workspace fixture.\n")
        sibling = self.root / "sibling"
        sibling.mkdir(mode=0o700)
        with patch("socket.socket", side_effect=AssertionError("unexpected network")):
            before = self.call("inspect")
            self.assertEqual(before["status"], "absent")
            self.assertFalse(self.skill.parent.exists())
            approved = ("--skill-sha256", before["sha256"])
            self.call("install", "--skill-sha256", "0" * 64, error="SKILL_APPROVAL")
            self.assertFalse(self.skill.parent.exists())
            self.assertTrue(self.call("install", *approved)["changed"])
            self.assertEqual(self.skill.read_bytes(), bundled_skill())
            self.assertEqual(self.skill.stat().st_mode & 0o777, 0o600)
            self.assertFalse(self.call("install", *approved)["changed"])
            self.assertEqual(
                self.call("inspect", workspace=sibling)["status"], "absent"
            )

            other_skill_file = self.skill.parent / "other.txt"
            other_skill_file.write_bytes(b"Retain neighboring file.\n")
            self.assertTrue(self.call("remove", *approved)["changed"])
            self.assertEqual(self.call("remove", *approved), before)
            self.assertEqual(marker.read_bytes(), b"Synthetic workspace fixture.\n")
            self.assertEqual(
                other_skill_file.read_bytes(), b"Retain neighboring file.\n"
            )
            self.assertFalse((sibling / ".agents").exists())

    def test_local_edits_block_both_mutations(self):
        approved = ("--skill-sha256", self.call("inspect")["sha256"])
        self.call("install", *approved)
        edited = b"User-controlled fictional draft.\n"
        self.skill.write_bytes(edited)
        self.assertEqual(self.call("inspect")["status"], "different")
        for operation in ("install", "remove"):
            with self.subTest(operation=operation):
                self.call(operation, *approved, error="SKILL_CONFLICT")
                self.assertEqual(self.skill.read_bytes(), edited)

    def test_linked_target_and_global_home_are_rejected(self):
        approved = ("--skill-sha256", self.call("inspect")["sha256"])
        target = self.root / "other"
        target.mkdir(mode=0o700)
        (self.workspace / ".agents").symlink_to(target, target_is_directory=True)
        self.call("install", *approved, error="SKILL_IO")
        self.assertEqual(list(target.iterdir()), [])
        with patch("pathlib.Path.home", return_value=self.workspace):
            self.call("inspect", error="SKILL_PATH")
