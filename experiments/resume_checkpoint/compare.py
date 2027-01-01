"""Compare local, consented matched-task observations without emitting individual rows."""

from __future__ import annotations

import csv
import io
import json
import re
import sys
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import median

HEADER = (
    "pair,order,round,condition,deadline_seconds,leave_seconds,skipped,"
    "disruption_1_to_5,interruption_attempted,interruption_correct,attention_1_to_5,"
    "returned_correctly,return_seconds,wrong_turns,reconstructions"
)
MAX_BYTES = 256 * 1024
ORDINARY, PLAN = "ordinary", "plan"


def number(value, maximum, *, minimum=0, seconds=False, optional=False):
    if optional and value == "":
        return None
    pattern = r"[0-9]{1,6}(?:\.[0-9]{1,3})?" if seconds else r"[0-9]{1,6}"
    if not re.fullmatch(pattern, value):
        raise ValueError
    result = Fraction(value) if seconds else int(value)
    if not minimum <= result <= maximum:
        raise ValueError
    return result


def parse_round(fields):
    if len(fields) != len(HEADER.split(",")):
        raise ValueError
    row = dict(zip(HEADER.split(","), fields, strict=True))
    pair = number(row["pair"], 999999, minimum=1)
    order = number(row["order"], 4, minimum=1)
    round_id = number(row["round"], 2, minimum=1)
    expected = ORDINARY if order % 2 == round_id % 2 else PLAN
    if row["condition"] != expected:
        raise ValueError
    deadline = number(row["deadline_seconds"], 3600, minimum=1)
    attempted = number(row["interruption_attempted"], 6)
    correct = number(row["interruption_correct"], attempted)
    returned = number(row["returned_correctly"], 1)
    elapsed = number(row["return_seconds"], deadline, seconds=True, optional=True)
    if not returned and elapsed is not None:
        raise ValueError
    observations = {
        "attention_1_to_5": number(
            row["attention_1_to_5"], 5, minimum=1, optional=True
        ),
        "interruption_accuracy_percent": Fraction(100 * correct, attempted)
        if attempted
        else None,
        "interruption_attempted": attempted,
        "interruption_correct": correct,
        "returned_correctly": returned,
        "return_seconds": elapsed,
        "wrong_turns": number(row["wrong_turns"], 999, optional=True),
        "reconstructions": number(row["reconstructions"], 999, optional=True),
        "leave_seconds": number(
            row["leave_seconds"], 3600, seconds=True, optional=True
        ),
        "disruption_1_to_5": number(
            row["disruption_1_to_5"], 5, minimum=1, optional=True
        ),
        "skipped": number(row["skipped"], int(expected == PLAN)),
    }
    return pair, order, deadline, expected, observations


def paired(rounds, field, *, higher_is_better=False):
    ordinary, plan = [], []
    for pair in rounds:
        a, b = pair[ORDINARY][field], pair[PLAN][field]
        if a is not None and b is not None:
            ordinary.append(a)
            plan.append(b)
    differences = [b - a for a, b in zip(ordinary, plan, strict=True)]
    direction = 1 if higher_is_better else -1

    def center(values):
        return round(float(median(values)), 3) if values else None

    return {
        "pairs": len(differences),
        "missing_pairs": len(rounds) - len(differences),
        "ordinary_median": center(ordinary),
        "plan_median": center(plan),
        "median_plan_minus_ordinary": center(differences),
        "better": sum(direction * d > 0 for d in differences),
        "unchanged": differences.count(0),
        "worse": sum(direction * d < 0 for d in differences),
    }


def summarize(group):
    rounds = [pair for _, pair in group if len(pair) == 2]
    return {
        "complete_pairs": len(rounds),
        "incomplete_pairs": len(group) - len(rounds),
        "complete_by_order": dict(
            sorted(Counter(order for order, pair in group if len(pair) == 2).items())
        ),
        "during_interruption": {
            "attention_1_to_5": paired(rounds, "attention_1_to_5"),
            "accuracy_percentage_points": paired(
                rounds, "interruption_accuracy_percent", higher_is_better=True
            ),
            "attempted": paired(
                rounds, "interruption_attempted", higher_is_better=True
            ),
            "correct": paired(rounds, "interruption_correct", higher_is_better=True),
        },
        "on_return": {
            "correct": paired(rounds, "returned_correctly", higher_is_better=True),
            "timeouts": {
                c: sum(
                    1 - pair[c]["returned_correctly"] for _, pair in group if c in pair
                )
                for c in (ORDINARY, PLAN)
            },
            "seconds_when_both_correct": paired(rounds, "return_seconds"),
            "wrong_turns": paired(rounds, "wrong_turns"),
            "reconstructions": paired(rounds, "reconstructions"),
        },
        "pause_cost": {
            "skips": sum(pair[PLAN]["skipped"] for _, pair in group if PLAN in pair),
            "plans_offered": sum(PLAN in pair for _, pair in group),
            "leave_seconds": paired(rounds, "leave_seconds"),
            "disruption_1_to_5": paired(rounds, "disruption_1_to_5"),
        },
    }


def compare(raw: bytes, *, withdrawn_pairs=0):
    """Return descriptive paired summaries, stratified by the announced deadline."""
    if len(raw) > MAX_BYTES or type(withdrawn_pairs) is not int or withdrawn_pairs < 0:
        raise ValueError
    reader = csv.reader(io.StringIO(raw.decode("ascii"), newline=""), strict=True)
    if next(reader, None) != HEADER.split(","):
        raise ValueError
    pairs = {}
    for fields in reader:
        identity, order, deadline, condition, observations = parse_round(fields)
        prior_order, prior_deadline, rounds = pairs.setdefault(
            identity, (order, deadline, {})
        )
        if (prior_order, prior_deadline) != (order, deadline) or condition in rounds:
            raise ValueError
        rounds[condition] = observations
    groups = defaultdict(list)
    for order, deadline, rounds in pairs.values():
        groups[deadline].append((order, rounds))
    return {
        "schema": "mindgarden.experiment.resume-comparison/v1",
        "assigned_pairs": len(pairs) + withdrawn_pairs,
        "withdrawn_pairs": withdrawn_pairs,
        "by_deadline_seconds": {
            str(key): summarize(group) for key, group in sorted(groups.items())
        },
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--withdrawn-pairs", type=int, default=0, help="Count only. Omit their rows."
    )
    args = parser.parse_args()
    try:
        report = compare(
            sys.stdin.buffer.read(MAX_BYTES + 1), withdrawn_pairs=args.withdrawn_pairs
        )
    except (csv.Error, ValueError, OSError):
        parser.exit(
            2,
            "Invalid matched-task sheet. Check the header, numeric bounds and assigned rounds.\n",
        )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
