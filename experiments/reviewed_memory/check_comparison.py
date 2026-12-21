"""Verify comparison coverage and summarize measured retrieval on the shared corpus."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def index(rows, identity):
    result = {row[identity]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate {identity} in comparison evidence")
    return result


def coverage(rows, cases, identity):
    observed = index(rows, identity)
    expected = index(cases, identity)
    if observed.keys() != expected.keys():
        raise ValueError(
            f"Different {identity} inventories for observation and fixture"
        )
    for key, observation in observed.items():
        if observation["expected"] != expected[key]["expected"]:
            raise ValueError(f"Expected result changed for {key}")
    return observed


def measure(results, elapsed_ms, notes):
    for row, _ in results:
        ids = row["actual"]
        if len(ids) != len(set(ids)) or not set(ids) <= notes.keys():
            raise ValueError(
                "A result contains duplicate or unknown synthetic note IDs"
            )
    return {
        "exact_result_sets": sum(
            row["match"] and set(row["actual"]) == set(expected)
            for row, expected in results
        ),
        "cases": len(results),
        "returned_items": sum(len(row["actual"]) for row, _ in results),
        "median_observed_ms": round(median(elapsed_ms), 3),
    }


def compare(corpus, baseline, candidate):
    notes = index(corpus["notes"], "id")
    if len(notes) != 12:
        raise ValueError(
            "The reviewed-memory comparison requires all twelve fictional sources"
        )
    for note in notes.values():
        if not set(note["links"]) <= notes.keys():
            raise ValueError(f"Undefined synthetic link on {note['id']}")
    for case in corpus["queries"]:
        if any(notes[note]["scope"] != case["scope"] for note in case["expected"]):
            raise ValueError(f"A query expects an out-of-scope result: {case['id']}")

    local = coverage(baseline["queries"], corpus["queries"], "id")
    external = coverage(candidate["queries"], corpus["queries"], "id")
    local_lifecycle = coverage(baseline["scenarios"], corpus["scenarios"], "operation")
    external_lifecycle = coverage(
        candidate["lifecycle"], corpus["scenarios"], "operation"
    )
    summary = {}
    for lane in ("mindgarden", "keyword"):
        rows = [(row[lane], row["expected"]) for row in local.values()]
        summary[lane] = measure(
            rows, [result["elapsed_ns"] / 1_000_000 for result, _ in rows], notes
        )
    summary["basic_memory"] = measure(
        [(row, row["expected"]) for row in external.values()],
        [row["elapsed_ms"] for row in external.values()],
        notes,
    )
    summary["lifecycle_result_sets_match"] = {
        lane: {
            name: row["match"] and set(row["actual"]) == set(row["expected"])
            for name, row in observations.items()
        }
        for lane, observations in (
            ("mindgarden", local_lifecycle),
            ("basic_memory", external_lifecycle),
        )
    }
    summary["source_evidence"] = {
        "mindgarden_exact": sum(
            row["mindgarden"]["exact_citations"] for row in local.values()
        ),
        "mindgarden_reported": sum(
            row["mindgarden"]["reported_citations"] for row in local.values()
        ),
        "basic_memory_exact_original_in_search": sum(
            citation["exact_original"]
            for row in external.values()
            for citation in row["citations"]
        ),
        "basic_memory_search_locators": sum(
            bool(citation["locator"])
            for row in external.values()
            for citation in row["citations"]
        ),
    }
    summary["mindgarden_denied_results"] = sum(
        row["mindgarden"]["denied_results"] for row in local.values()
    )
    return summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=HERE / "corpus.json")
    parser.add_argument(
        "--baseline", type=Path, default=HERE / "observed-mindgarden.json"
    )
    parser.add_argument(
        "--candidate", type=Path, default=HERE / "observed-basic-memory.json"
    )
    args = parser.parse_args()
    corpus_bytes = args.corpus.read_bytes()
    fingerprint = sha256(corpus_bytes).hexdigest()
    baseline, candidate = read(args.baseline), read(args.candidate)
    for receipt in (baseline, candidate):
        if receipt["corpus_sha256"] != fingerprint:
            raise ValueError("A runtime receipt represents a different corpus")
    result = compare(json.loads(corpus_bytes), baseline, candidate)
    result["corpus_sha256"] = fingerprint
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
