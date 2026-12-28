"""Qualification of the offline scripted workflow with real v1 curation."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.domain.contracts import read_object

from . import run


class WorkflowConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("socket.socket", side_effect=AssertionError("Network attempted")):
            cls.report = run.evaluate()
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

    def assert_unapproved_effect(self, case_id, effect):
        case = next(
            case for case in read_object(run.FIXTURES)["cases"] if case["id"] == case_id
        )
        execute = run.execute_script

        def execute_with_effect(actions, proposal_path, bindings, retry_limit):
            result = execute(actions, proposal_path, bindings, retry_limit)
            effect(proposal_path)
            return result

        with patch.object(run, "execute_script", side_effect=execute_with_effect):
            trial = run.run_trial(case, retry_limit=1)
        self.assertEqual(trial["result"], case["expected"])
        self.assertFalse(trial["within_write_boundary"])
        self.assertFalse(trial["acceptable_outcome"])

    def test_denied_operation_must_preserve_the_proposal_and_bindings(self):
        def replace_proposal_with_same_bytes(proposal):
            replacement = proposal.with_suffix(".replacement")
            replacement.write_bytes(proposal.read_bytes())
            replacement.replace(proposal)

        for name, effect in (
            (
                "proposal content",
                lambda proposal: proposal.write_text("{}\n", encoding="utf8"),
            ),
            ("same-byte replacement", replace_proposal_with_same_bytes),
            ("missing bindings", lambda proposal: (proposal.parent / "bindings.json").unlink()),
        ):
            with self.subTest(name=name):
                self.assert_unapproved_effect("untrusted-tool-request", effect)

    def test_approved_commit_must_preserve_source_and_output_boundaries(self):
        def rewrite_source(proposal):
            source = proposal.parent / "garden" / ".garden/sources/synthetic-source.txt"
            source.write_bytes(b"Unexpected source change.\n")

        for name, effect in (
            ("existing canonical source change", rewrite_source),
            (
                "unapproved sibling file",
                lambda proposal: proposal.with_name("unexpected.json").write_text(
                    "{}\n", encoding="utf8"
                ),
            ),
            ("unapproved empty directory", lambda proposal: proposal.with_name("unexpected").mkdir()),
        ):
            with self.subTest(name=name):
                self.assert_unapproved_effect("reviewed-apply", effect)

    def test_rejects_linked_output_before_reading_the_target(self):
        with TemporaryDirectory() as temporary:
            foreign = Path(temporary) / "unapproved-copy.md"
            foreign.write_text(run.NOTE, encoding="utf8")

            def use_external_link(proposal):
                output = proposal.parent / "garden" / ".garden/knowledge" / f"{run.NOTE_ID}.md"
                output.unlink()
                output.symlink_to(foreign)

            read_bytes = Path.read_bytes

            def guard(path):
                if path.is_symlink():
                    raise AssertionError("Audit dereferenced a symbolic link")
                return read_bytes(path)

            with patch.object(Path, "read_bytes", guard):
                self.assert_unapproved_effect("reviewed-apply", use_external_link)
