"""Reopen the experimental digest as two independent local JSON consumers."""

import re
import sys
from argparse import ArgumentParser
from pathlib import Path

from experiments.incremental_updates.compaction import Checkpoint, Cursor, ReadBatch
from experiments.incremental_updates.model import Change, Event, Evidence, Receipt
from mindgarden.adapters.registry_files import read_control
from mindgarden.domain.contracts import canonical_json, strict_json
from mindgarden.domain.validation import ContractError

from .demo import SELECTED, fixture
from .model import (
    DigestRead,
    Grant,
    Observation,
    _output_scope,
    _record,
    _state_digest,
    _summary,
    _valid_identity,
    apply_read,
    read_activity,
)

MAX_BYTES = 256_000


def hex_digest(value, prefix=""):
    return isinstance(value, str) and re.fullmatch(prefix + r"[0-9a-f]{64}", value) is not None


def decode_cursor(document):
    cursor = Cursor(**document["cursor"])
    if (not hex_digest(cursor.scope) or not hex_digest(cursor.revision, "sha256:")
            or type(cursor.order) is not int or cursor.order < 0):
        raise ValueError("Invalid activity cursor.")
    return cursor


def decode_row(raw, grant):
    row = dict(raw)
    evidence = Evidence(**row.pop("evidence"))
    observation = Observation(**row)
    if (observation.repository not in grant.repositories
            or observation.visibility not in {"public", grant.visibility}
            or not _valid_identity(observation)):
        raise ValueError("An activity row is outside the selected grant.")
    _record(observation)
    if grant.garden is None:
        expected = evidence.source == f"fictional-work-history:{observation.key}"
    else:
        expected = (hex_digest(evidence.sha256)
                    and re.fullmatch(r"source-[0-9a-f]{24}-[0-9a-f]{16}", evidence.source)
                    and evidence.source.endswith("-" + evidence.sha256[:16]))
    if (not expected or "citation" in row
            or evidence.locator != "artifact"
            or not hex_digest(evidence.sha256)
            or evidence.revision != "sha256:" + evidence.sha256):
        raise ValueError("An activity row has an invalid evidence reference.")
    return observation.key, evidence


def decode_baseline(document, grant, cursor):
    rows = {}
    for group, repository in (("repositories", True), ("activity", False)):
        for row in document[group]:
            if (row["kind"] == "repository") != repository:
                raise ValueError("An activity row is in the wrong group.")
            key, _ = decode_row(row, grant)
            if key in rows:
                raise ValueError("Duplicate activity row.")
            rows[key] = canonical_json(row).decode("utf-8")
    if _state_digest(rows) != document["state_sha256"]:
        raise ValueError("The activity baseline checksum differs.")
    return Checkpoint(cursor.order, cursor.revision, tuple(sorted(rows.items())))


def decode_change(raw, grant):
    fields = dict(raw["event"])
    (change,) = [Change(**item) for item in fields.pop("changes")]
    (evidence,) = [Evidence(**item) for item in fields.pop("evidence")]
    row = strict_json(change.value)
    key, row_evidence = decode_row(row, grant)
    if (fields["writer"] != grant.writer or change.key != key or evidence != row_evidence
            or fields["summary"] != _summary(row)
            or change.value != canonical_json(row).decode("utf-8")):
        raise ValueError("An activity change differs from its cited observation.")
    event = Event(**fields, changes=(change,), evidence=(evidence,))
    receipt = Receipt(**raw["receipt"])
    if type(receipt.order) is not int or type(receipt.rebased) is not bool:
        raise ValueError("An activity receipt contains invalid counters.")
    return event, receipt


def decode(document, grant):
    cursor = decode_cursor(document)
    if (cursor.scope != grant.binding() or document["scope"] != _output_scope(grant.visibility)
            or not hex_digest(document["state_sha256"])):
        raise ValueError("The activity digest belongs to a different grant.")
    changes = "changes" in document
    if changes:
        pairs = [decode_change(item, grant) for item in document["changes"]]
        events = tuple(event for event, _ in pairs)
        receipts = tuple(receipt for _, receipt in pairs)
        batch = ReadBatch(None, events, receipts, cursor)
    else:
        batch = ReadBatch(decode_baseline(document, grant, cursor), (), (), cursor)
    result = DigestRead(grant.visibility, batch, document["state_sha256"])
    if canonical_json(result.document()) != canonical_json(document):
        raise ValueError("Unknown or inconsistent activity digest fields.")
    return result


def load(path):
    return strict_json(read_control(path, max_bytes=MAX_BYTES))


def consume(grant, wire, previous=None):
    incoming = decode(wire, grant)
    if incoming.batch.checkpoint is not None:
        return incoming
    if previous is None:
        raise ValueError("A change stream requires a reader-owned baseline.")
    return apply_read(decode(previous, grant), incoming)


def main(arguments=None):
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for operation in ("emit", "consume"):
        command = modes.add_parser(operation)
        command.add_argument("--reader", required=True, choices=("reader-a", "reader-b"))
    modes.choices["emit"].add_argument("--captures", required=True, type=int, choices=(1, 2, 3))
    modes.choices["emit"].add_argument("--previous", type=Path, help="Local digest whose cursor to present")
    modes.choices["consume"].add_argument("--input", type=Path, required=True)
    modes.choices["consume"].add_argument("--previous", type=Path, help="This reader's previous local baseline")
    options = parser.parse_args(arguments)
    grant = Grant(options.reader, frozenset({SELECTED}), "public")
    try:
        previous = load(options.previous) if options.previous else None
        if options.mode == "emit":
            cursor = decode_cursor(previous) if previous is not None else None
            result = read_activity(fixture()[:options.captures], grant, cursor)
        else:
            result = consume(grant, load(options.input), previous)
        output = canonical_json(result.document())
        if len(output) > MAX_BYTES:
            raise ValueError("Activity output exceeds the rehearsal budget.")
    except (ContractError, ValueError, TypeError, KeyError, OSError):
        print("ACTIVITY_UNAVAILABLE: verify the local scoped digest and reader checkpoint.",
              file=sys.stderr)
        return 3
    sys.stdout.buffer.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
