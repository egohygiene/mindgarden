"""Check the matched-task analysis with invented observations only."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from .compare import HEADER, MAX_BYTES, compare, main

ORDINARY = "716881,1,1,ordinary,30,1.5,0,1,6,5,3,1,21,1,0"
PLAN = "716881,1,2,plan,30,5,1,2,6,4,3,1,10,1,1"


def sheet(*rows):
    return ("\r\n".join((HEADER, *rows)) + "\r\n").encode()


class PairedTrialTests(unittest.TestCase):
    def test_documented_header_and_four_counterbalanced_orders(self):
        guide = (
            Path(__file__).parents[2] / "docs/evaluations/resume-matched-task-kit.md"
        )
        self.assertIn(HEADER, guide.read_text().splitlines())
        rows = []
        for order in range(1, 5):
            for round_id, condition in enumerate(
                ("ordinary", "plan") if order in (1, 3) else ("plan", "ordinary"), 1
            ):
                rows.append(
                    f"{order},{order},{round_id},{condition},60,1,0,1,5,3,2,1,10,0,0"
                )
        report = compare(sheet(*reversed(rows)))
        summary = report["by_deadline_seconds"]["60"]
        self.assertEqual(summary["complete_pairs"], 4)
        self.assertEqual(summary["complete_by_order"], {1: 1, 2: 1, 3: 1, 4: 1})
        self.assertEqual(
            summary["during_interruption"]["attention_1_to_5"]["unchanged"], 4
        )

    def test_skipped_plan_null_attention_adverse_accuracy_and_faster_return(self):
        report = compare(sheet(PLAN, ORDINARY))
        self.assertNotIn("716881", json.dumps(report))
        result = report["by_deadline_seconds"]["30"]
        attention = result["during_interruption"]
        self.assertEqual(attention["attention_1_to_5"]["unchanged"], 1)
        self.assertEqual(attention["accuracy_percentage_points"]["worse"], 1)
        self.assertEqual(
            attention["accuracy_percentage_points"]["median_plan_minus_ordinary"],
            -16.667,
        )
        self.assertEqual(
            result["on_return"]["seconds_when_both_correct"][
                "median_plan_minus_ordinary"
            ],
            -11,
        )
        self.assertEqual(result["on_return"]["wrong_turns"]["unchanged"], 1)
        self.assertEqual(result["on_return"]["reconstructions"]["worse"], 1)
        self.assertEqual(result["pause_cost"]["skips"], 1)
        self.assertEqual(
            result["pause_cost"]["leave_seconds"]["median_plan_minus_ordinary"], 3.5
        )

    def test_separate_deadlines_withdrawals_incomplete_pairs_and_timeout(self):
        report = compare(
            sheet(
                ORDINARY,
                PLAN,
                "2,2,1,plan,60,,0,,0,0,,0,,,",
                "2,2,2,ordinary,60,10,0,2,4,3,4,1,7,1,1",
                "3,1,1,ordinary,60,1,0,2,4,4,1,1,5,0,0",
            ),
            withdrawn_pairs=2,
        )
        self.assertEqual(report["assigned_pairs"], 5)
        self.assertEqual(report["withdrawn_pairs"], 2)
        group = report["by_deadline_seconds"]["60"]
        self.assertEqual(group["incomplete_pairs"], 1)
        self.assertEqual(group["on_return"]["timeouts"], {"ordinary": 0, "plan": 1})
        self.assertEqual(group["on_return"]["correct"]["worse"], 1)
        for metric in (
            group["on_return"]["seconds_when_both_correct"],
            group["pause_cost"]["leave_seconds"],
            group["during_interruption"]["attention_1_to_5"],
            group["during_interruption"]["accuracy_percentage_points"],
        ):
            self.assertEqual(metric["missing_pairs"], 1)
            self.assertIsNone(metric["median_plan_minus_ordinary"])

    def test_median_is_of_matched_differences(self):
        rows = []
        for identity, (ordinary, plan) in enumerate(((1, 2), (4, 5), (5, 1)), 1):
            rows.extend(
                [
                    f"{identity},1,1,ordinary,30,,0,,5,4,{ordinary},1,,0,0",
                    f"{identity},1,2,plan,30,,0,,5,4,{plan},1,,0,0",
                ]
            )
        attention = compare(sheet(*rows))["by_deadline_seconds"]["30"][
            "during_interruption"
        ]["attention_1_to_5"]
        self.assertEqual(attention["median_plan_minus_ordinary"], 1)
        self.assertEqual(attention["better"], 1)
        self.assertEqual(attention["worse"], 2)

    def test_malformed_unmatched_or_identifying_fields_fail_closed(self):
        for change in (
            ORDINARY,
            PLAN.replace("plan", "ordinary"),
            PLAN.replace(",30,", ",60,"),
            PLAN.replace(",1,2,plan", ",2,1,plan"),
            PLAN.replace(",10,", ",31,"),
            PLAN.replace(",6,4,", ",3,4,"),
            PLAN.replace(",3,1,", ",6,1,"),
            PLAN.replace(",1,10,", ",0,10,"),
            PLAN.replace(",5,", ",nan,"),
            PLAN + ",private text",
            PLAN.replace("716881", "private text"),
            ORDINARY.replace(",0,1,6", ",1,1,6"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare(sheet(ORDINARY, change))
        with self.assertRaises(ValueError):
            compare(b"a" * (MAX_BYTES + 1))
        with self.assertRaises(ValueError):
            compare(sheet(), withdrawn_pairs=-1)
        self.assertEqual(compare(sheet())["by_deadline_seconds"], {})

    def test_command_never_echoes_invalid_private_input(self):
        with (
            patch("sys.argv", ["compare"]),
            patch(
                "sys.stdin",
                io.TextIOWrapper(io.BytesIO(sheet(ORDINARY, PLAN + ",canary"))),
            ),
            redirect_stdout(io.StringIO()) as out,
            redirect_stderr(io.StringIO()) as err,
            self.assertRaises(SystemExit) as error,
        ):
            main()
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertNotIn("canary", err.getvalue())
