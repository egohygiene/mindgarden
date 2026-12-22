"""Replay the complete fictional workflow through the local prototype."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .demo import run_demo


class ProfileDemoTests(unittest.TestCase):
    def test_earlier_edition_and_revised_question_remain_separate(self):
        with TemporaryDirectory() as directory:
            workspace = Path(directory) / "fixture"
            with patch(
                "socket.socket", side_effect=AssertionError("Network attempted")
            ):
                run_demo(workspace)
            earlier_path = workspace / "earlier-edition" / "timeline.json"
            earlier_bytes = earlier_path.read_bytes()
            earlier = {row["topic"]: row for row in json.loads(earlier_bytes)["states"]}
            self.assertEqual(
                earlier["coverage-desk"]["current"]["id"], "personal-coverage-original"
            )
            self.assertEqual(earlier["clinic-entrance"]["status"], "current")

            revised = json.loads(
                (workspace / "revised-edition" / "timeline.json").read_bytes()
            )
            topics = {row["topic"]: row for row in revised["states"]}
            self.assertEqual(
                topics["coverage-desk"]["current"]["id"], "personal-coverage-digest"
            )
            self.assertEqual(topics["clinic-entrance"]["status"], "ambiguous")
            self.assertIsNone(topics["clinic-entrance"]["current"])
            rows = {row["reference"]["id"]: row for row in revised["entries"]}
            self.assertEqual(rows["personal-coverage-original"]["state"], "superseded")
            self.assertEqual(
                rows["personal-coverage-digest"]["effective_start"], "2026-03-01"
            )
            self.assertEqual(
                rows["personal-coverage-digest"]["captured_on"], "2026-02-18"
            )
            self.assertNotIn("shared-calendar-hypothesis", rows)
            self.assertTrue(all(row["sources"] for row in rows.values()))

            digest = json.loads(
                (workspace / "revised-edition" / "research-digest.json").read_bytes()
            )
            self.assertEqual(set(digest), {"personal", "companion", "joint"})
            self.assertEqual(len(digest["personal"]["inputs"]), 1)
            self.assertEqual(len(digest["companion"]["inputs"]), 1)
            self.assertEqual(len(digest["joint"]["inputs"]), 2)
            self.assertTrue(all(item["model_calls"] == 0 for item in digest.values()))

            questions = (
                workspace / "selected-questions" / "questions.json"
            ).read_bytes()
            self.assertEqual(
                json.loads(questions)["questions"],
                ["Which desk should I contact about my enrollment?"],
            )
            for excluded in (b"clinic", b"sha256", b"lines:", b"reviewers"):
                self.assertNotIn(excluded, questions)
            self.assertTrue(
                (workspace / "question-review" / "private-preview.json").is_file()
            )
            with self.assertRaises(FileExistsError):
                run_demo(workspace)
            self.assertEqual(earlier_path.read_bytes(), earlier_bytes)
