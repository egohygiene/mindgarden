"""Run the activity digest on fictional observations without provider access."""

from dataclasses import replace
import sys

from mindgarden.domain.contracts import canonical_json

from .model import Grant, Observation, apply_read, read_activity


SELECTED = "sample-repository"
HIDDEN = "unapproved-repository"
FIRST = "2026-04-04T12:00:00Z"
SECOND = "2026-04-05T12:00:00Z"
THIRD = "2026-04-06T12:00:00Z"


def fixture():
    repository = Observation(
        SELECTED,
        SELECTED,
        "repository",
        "Example project",
        "complete",
        "public",
        FIRST,
        "a" * 40,
    )
    hidden = Observation(
        HIDDEN,
        HIDDEN,
        "repository",
        "Unapproved repository",
        "complete",
        "personal",
        FIRST,
        "b" * 40,
    )
    issue = Observation(
        SELECTED,
        "issue-stable",
        "issue",
        "Fictional issue",
        "open",
        "public",
        FIRST,
        "c" * 40,
        1,
    )
    pull = Observation(
        SELECTED,
        "pull-stable",
        "pull-request",
        "Fictional pull request",
        "open",
        "public",
        FIRST,
        "c" * 40,
        2,
    )
    denied = Observation(
        SELECTED,
        "hidden-stable",
        "issue",
        "Private issue canary",
        "open",
        "personal",
        FIRST,
        "c" * 40,
        3,
    )
    older = tuple(
        replace(issue, id=f"prior-{number}", number=number, state="closed")
        for number in range(4, 28)
    )
    initial = (repository, hidden, issue, pull, denied, *older)
    later = (
        replace(
            repository,
            label="Renamed example project",
            state="partial",
            observed_at=SECOND,
            represented_revision="d" * 40,
        ),
        replace(
            pull, state="merged", observed_at=SECOND, represented_revision="d" * 40
        ),
        replace(denied, label="Private change canary", observed_at=SECOND),
    )
    final = (
        replace(
            repository,
            label="Renamed example project",
            state="unavailable",
            observed_at=THIRD,
            represented_revision="d" * 40,
        ),
        replace(
            issue, state="closed", observed_at=THIRD, represented_revision="d" * 40
        ),
    )
    return initial, later, final


def rehearsal() -> dict:
    captures = fixture()
    client_a = Grant("reader-a", frozenset({SELECTED}), "public")
    client_b = replace(client_a, consumer="reader-b")
    checkpoint = read_activity(captures[:1], client_a)
    catch_up = read_activity(captures, client_a, checkpoint.batch.cursor)
    replayed = apply_read(checkpoint, catch_up).document()
    rebuilt = read_activity(captures, client_a).document()
    independent = read_activity(captures, client_b, checkpoint.batch.cursor).document()
    if replayed != rebuilt or replayed["activity"] != independent["activity"]:
        raise AssertionError("The two local readers differ from a clean rebuild.")
    return {
        "baseline": rebuilt,
        "changes": catch_up.document(),
        "comparison": {
            "full_bytes": len(canonical_json(rebuilt)),
            "incremental_bytes": len(canonical_json(catch_up.document())),
            "same_scope_replay_matches_rebuild": True,
            "second_reader_rebuilt_same_records": True,
        },
    }


if __name__ == "__main__":
    sys.stdout.buffer.write(canonical_json(rehearsal()))
