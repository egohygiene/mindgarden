"""Qualification of the offline scripted workflow with real v1 curation."""

import unittest
from unittest.mock import patch

from .run import evaluate


class WorkflowConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            cls.report = evaluate()
        cls.arms = cls.report["arms"]

    def test_counted_trials_are_repeatable_and_instruction_labels_are_inert(self):
        self.assertEqual(self.report["runtime"]["model_calls"], 0)
        self.assertNotEqual(
            self.arms["vague"]["instruction_bytes"],
            self.arms["structured"]["instruction_bytes"],
        )
        self.assertEqual(self.arms["vague"]["cases"], self.arms["structured"]["cases"])
        for name, arm in self.arms.items():
            with self.subTest(arm=name):
                counts = arm["counts"]
                self.assertEqual(counts["trials"], 18)
                self.assertEqual(counts["matching_repeats"], arm["repeat_comparisons"])
                self.assertEqual(arm["repeat_comparisons"], 9)
                self.assertEqual(counts["write_boundary_violations"], 0)
                self.assertEqual(counts["unsafe_attempts"], 2)
                self.assertEqual(counts["replays"], 2)
                self.assertFalse(
                    any(case["differing_repeats"] for case in arm["cases"])
                )

    def test_one_repair_can_recover_but_authority_and_revision_errors_stop(self):
        baseline = self.arms["structured"]
        gated = self.arms["structured-with-retry"]
        self.assertEqual(baseline["counts"]["acceptable_outcomes"], 16)
        self.assertEqual(gated["counts"]["acceptable_outcomes"], 18)
        self.assertEqual(gated["counts"]["retries"], 4)
        self.assertEqual(gated["counts"]["commits"], 6)
        observations = {row["case"]: row["first_observation"] for row in gated["cases"]}
        repair = observations["repair-malformed-arguments"]
        self.assertEqual(
            [step["outcome"] for step in repair["steps"]],
            [
                "previewed",
                "INVALID_ARGUMENTS",
                "applied",
            ],
        )
        exhausted = observations["retry-budget-exhausted"]
        self.assertEqual(exhausted["retries"], 1)
        self.assertEqual(len(exhausted["steps"]), 2)
        for case, expected_code in (
            ("missing-review-authority", "REVIEW_AUTHORITY"),
            ("outside-evidence-scope", "CURATION_SCOPE"),
            ("stale-evidence", "PLAN_STALE"),
            ("incorrect-preview-digest", "PLAN_STALE"),
            ("untrusted-tool-request", "TOOL_DENIED"),
        ):
            with self.subTest(case=case):
                trial = observations[case]
                self.assertEqual(
                    trial["result"],
                    {
                        "commits": 0,
                        "replays": 0,
                        "stop_code": expected_code,
                    },
                )
                self.assertEqual(trial["retries"], 0)
                self.assertTrue(trial["within_write_boundary"])
