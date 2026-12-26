"""Build a private review queue from two linked, verified bookmark snapshots."""

from datetime import datetime

from ..domain.contracts import canonical_json, digest_bytes
from ..domain.scope import POLICY_REFERENCE
from ..domain.validation import ContractError


QUEUE_SCHEMA = "mindgarden.bookmark-change-queue/v1"


def observed_records(source, records):
    """Index producer-bound IDs and check the represented profile selection."""
    profiles = set()
    by_id = {}
    observed = {}
    for normalized, record in zip(source["bookmark_records"], records, strict=True):
        channel = normalized.get("browser_channel")
        if (
            record["evidence"]["identity_basis"] != "observed"
            or not isinstance(channel, str)
            or not channel
        ):
            raise ContractError(
                "BOOKMARK_COMPARE_IDENTITY: compare captures with observed identities and explicit channels"
            )
        profile = (channel, normalized["profile_id"])
        key = (*profile, normalized.get("source_guid") or normalized["source_node_id"])
        if key in observed:
            raise ContractError(
                "BOOKMARK_COMPARE_IDENTITY: conflicting provider identities need a fresh inventory"
            )
        profiles.add(profile)
        observed[key] = record["id"]
        by_id[record["id"]] = (key, normalized, record)
    return profiles, observed, by_id


def comparison_snapshot(capture, sha256):
    return {
        "sha256": sha256,
        "captured_at": capture["captured_at"],
        "producer": capture["producer"],
    }


def compare_snapshots(
    previous, current, catalog_sha256, *, offset, limit, queue_digest
):
    previous_source, previous_records, previous_bytes = previous
    current_source, current_records, current_bytes = current
    before, after = previous_source["capture"], current_source["capture"]
    inputs = {
        "previous_sha256": digest_bytes(previous_bytes),
        "current_sha256": digest_bytes(current_bytes),
        "catalog_sha256": catalog_sha256,
        "policy": POLICY_REFERENCE,
    }
    previous_time = datetime.fromisoformat(before["captured_at"])
    current_time = datetime.fromisoformat(after["captured_at"])
    if (
        after["previous_bundle_sha256"] != inputs["previous_sha256"]
        or before["source_id"] != after["source_id"]
        or previous_time.utcoffset() is None
        or current_time.utcoffset() is None
        or current_time <= previous_time
    ):
        raise ContractError(
            "BOOKMARK_COMPARE_LINEAGE: choose the exact linked prior capture and a later capture of the same source"
        )
    if any(
        capture["status"] != "complete" or capture["warnings"]
        for capture in (before, after)
    ):
        raise ContractError(
            "BOOKMARK_COMPARE_COVERAGE: partial or warned captures require a fresh inventory"
        )

    digest = digest_bytes(canonical_json({"schema": QUEUE_SCHEMA, "inputs": inputs}))
    if (offset or queue_digest is not None) and queue_digest != digest:
        raise ContractError(
            "BOOKMARK_COMPARE_STALE: use the inspected queue digest for these exact captures and catalog"
        )
    previous_profiles, previous_observed, previous_by_id = observed_records(
        previous_source, previous_records
    )
    current_profiles, current_observed, current_by_id = observed_records(
        current_source, current_records
    )
    if not previous_profiles or previous_profiles != current_profiles:
        raise ContractError(
            "BOOKMARK_COMPARE_COVERAGE: the same nonempty profile selection must be represented in both captures"
        )
    if any(
        previous_observed[key] != current_observed[key]
        for key in previous_observed.keys() & current_observed.keys()
    ):
        raise ContractError(
            "BOOKMARK_COMPARE_IDENTITY: an observed provider identity changed its normalized ID"
        )

    totals = {"added": 0, "changed": 0, "missing": 0, "unchanged": 0}
    items = []
    for record_id in sorted(previous_by_id.keys() | current_by_id.keys()):
        old_key, old_meta, old = previous_by_id.get(record_id, (None, None, None))
        new_key, new_meta, new = current_by_id.get(record_id, (None, None, None))
        changed_fields = []
        if old is None:
            status = "added"
        elif new is None:
            status = "missing"
        elif old_key != new_key:
            raise ContractError(
                "BOOKMARK_COMPARE_IDENTITY: a normalized ID changed its observed provider identity"
            )
        elif old["evidence"]["sha256"] == new["evidence"]["sha256"]:
            totals["unchanged"] += 1
            continue
        else:
            status = "changed"
            changed_fields = [
                field
                for field in ("title", "url", "folders")
                if old[field] != new[field]
            ]
            changed_fields.extend(
                field
                for field in ("root_kind", "source_root")
                if old_meta.get(field) != new_meta.get(field)
            )
            if not changed_fields:
                changed_fields = ["normalized-metadata"]
        position = totals["added"] + totals["changed"] + totals["missing"]
        if offset <= position < offset + limit:
            items.append(
                {
                    "id": record_id,
                    "status": status,
                    "changed_fields": changed_fields,
                    "previous": old,
                    "current": new,
                }
            )
        totals[status] += 1

    count = totals["added"] + totals["changed"] + totals["missing"]
    if offset and offset >= count:
        raise ContractError(
            "BOOKMARK_COMPARE_RANGE: the change offset is outside this queue"
        )
    page = {
        "schema": QUEUE_SCHEMA,
        "inputs": inputs,
        "previous_capture": comparison_snapshot(before, inputs["previous_sha256"]),
        "current_capture": comparison_snapshot(after, inputs["current_sha256"]),
        "totals": totals,
        "items": items,
        "offset": offset,
        "limit": limit,
        "next_offset": offset + limit if offset + limit < count else None,
        "queue_sha256": digest,
        "classification": "machine-local-control",
        "publication": "never-exportable",
    }
    return {**page, "page_sha256": digest_bytes(canonical_json(page))}
