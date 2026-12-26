"""Fictional skill staging and ordinary CLI onboarding."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts.agent_onboarding_demo import ROOT, SKILL, run_demo


@unittest.skipUnless(
    sys.platform.startswith("linux") or sys.platform == "darwin",
    "Private controls require Linux or macOS",
)
class AgentOnboardingTests(unittest.TestCase):
    def test_fictional_skill_replay_and_nonempty_workspace_refusal(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            workspace = root / "trial"
            skill = (ROOT / SKILL).read_bytes()
            receipt = run_demo(workspace, skill)
            staged = workspace / ".agents" / "skills" / SKILL.parent.name / SKILL.name
            self.assertEqual(staged.read_bytes(), skill)
            self.assertEqual(staged.stat().st_mode & 0o777, 0o600)
            self.assertEqual(
                receipt["workflows"],
                ["initialize", "capture", "recall", "research", "synthesize"],
            )
            self.assertEqual(receipt["missing_drive"], "blocked")
            self.assertEqual(receipt["revoked_session"], "SESSION_REVOKED")
            self.assertNotIn(str(workspace), str(receipt))
            with self.assertRaisesRegex(ValueError, "new or empty"):
                run_demo(workspace, skill)
            self.assertEqual(staged.read_bytes(), skill)
