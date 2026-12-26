"""Prefill unreviewed keep suggestions from a finalized private bookmark export."""

from collections import Counter

from ..adapters.generated_files import verify_generated
from ..adapters.registry_files import read_control
from ..domain.contracts import (
    ContractRegistry,
    canonical_json,
    digest_bytes,
    strict_json,
)
from ..domain.validation import ContractError
from .bookmark_changes import compare_snapshots
from .curation import require_review_authority


SCHEMA = "mindgarden.bookmark-keep-suggestions/v1"
RECEIPT_NAME = "review-receipt.json"
CAPTURE_NAME = "captured-source.zip"
MAX_EXPORT_BYTES = 16 * 1024 * 1024
RECEIPT_FIELDS = {
    "schema",
    "inputs",
    "prior_receipt_sha256",
    "next_offset",
    "reviewed_decisions",
    "review",
    "review_authority",
    "classification",
    "publication",
}


def _finalized_receipt(path, captured, expected_sha256):
    if path.name != RECEIPT_NAME:
        raise ContractError(
            "BOOKMARK_PREFILL_RECEIPT: select the receipt from a finalized private export"
        )
    content = read_control(path)
    if digest_bytes(content) != expected_sha256:
        raise ContractError(
            "BOOKMARK_PREFILL_STALE: the selected prior receipt differs from its expected digest"
        )
    files = {RECEIPT_NAME: content, CAPTURE_NAME: captured}
    remaining = MAX_EXPORT_BYTES - len(content) - len(captured)
    try:
        if remaining < 0:
            raise ContractError(
                "BOOKMARK_BUDGET: prior export exceeds the private bundle limit"
            )
        for name in (
            "cleaned-bookmarks.json",
            "cleaned-bookmarks.html",
            "quarantine.json",
            "akashic-handoff-status.json",
        ):
            files[name] = read_control(path.parent / name, max_bytes=remaining)
            remaining -= len(files[name])
        verify_generated(
            path.parent, files, check_live=lambda: None, verify_inputs=lambda: None
        )
        cleaned = strict_json(files["cleaned-bookmarks.json"])
        receipt = strict_json(content)
    except ContractError as error:
        raise ContractError(
            "BOOKMARK_PREFILL_RECEIPT: the private export is incomplete or no longer verifies"
        ) from error

    if (
        not isinstance(cleaned, dict)
        or cleaned.get("schema") != "mindgarden.cleaned-bookmarks/v1"
        or cleaned.get("complete_review") is not True
        or not isinstance(receipt, dict)
        or set(receipt) != RECEIPT_FIELDS
        or canonical_json(receipt) != content
        or receipt["schema"] != "mindgarden.bookmark-review-receipt/v1"
        or receipt["next_offset"] is not None
        or receipt["classification"] != "machine-local-control"
        or receipt["publication"] != "never-exportable"
    ):
        raise ContractError(
            "BOOKMARK_PREFILL_RECEIPT: a complete private review receipt is required"
        )
    return receipt


def _approved_decisions(receipt, records, expected_inputs):
    decisions = receipt["reviewed_decisions"]
    contracts = ContractRegistry()
    review = receipt["review"]
    authority = receipt["review_authority"]
    # Validate the same human review fields that governed the prior request.
    if (
        receipt["inputs"] != expected_inputs
        or not isinstance(decisions, list)
        or not decisions
        or len(decisions) != len(records)
        or any(contracts.errors(item, "bookmark-decision") for item in decisions)
        or not isinstance(review, dict)
        or review.get("state") != "approved"
        or contracts.errors(
            {
                "schema": "mindgarden.bookmark-review-request/v1",
                "source_sha256": expected_inputs["source_sha256"],
                "catalog_sha256": expected_inputs["catalog_sha256"],
                "policy": expected_inputs["policy"],
                "prior_receipt_sha256": receipt["prior_receipt_sha256"],
                "review": review,
                "review_authority": authority,
                "offset": 0,
                "limit": 1,
                "decisions": decisions[:1],
            },
            "bookmark-review-request",
        )
    ):
        raise ContractError(
            "BOOKMARK_PREFILL_RECEIPT: use a finalized human review of the exact prior capture, catalog and policy"
        )
    require_review_authority(review, authority)
    by_id = {decision["id"]: decision for decision in decisions}
    if set(by_id) != {record["id"] for record in records}:
        raise ContractError(
            "BOOKMARK_PREFILL_RECEIPT: prior dispositions must cover each old record exactly once"
        )
    return by_id


def _plain_private_keep(decision):
    return (
        decision["action"] == "keep"
        and decision["public_approval"] is False
        and all(
            decision[field] is None
            for field in ("new_title", "new_folders", "merge_into")
        )
    )


def suggest_bookmark_keeps(
    previous,
    current,
    catalog_sha256,
    previous_receipt_path,
    *,
    expected_receipt_sha256,
    offset,
    limit,
    queue_digest=None,
    url_is_unsafe,
):
    """Suggest unchanged keeps in current inventory order without carrying authority."""
    if offset < 0 or not 1 <= limit <= 50:
        raise ContractError(
            "BOOKMARK_PREFILL_RANGE: select a current inventory page of 1 through 50 records"
        )
    # Compare both complete snapshots before trusting any unchanged identity.
    comparison = compare_snapshots(
        previous, current, catalog_sha256, offset=0, limit=1, queue_digest=None
    )
    if offset >= len(current[1]):
        raise ContractError(
            "BOOKMARK_PREFILL_RANGE: the offset is outside the current inventory"
        )
    inputs = {
        **comparison["inputs"],
        "prior_receipt_sha256": expected_receipt_sha256,
    }
    queue_sha256 = digest_bytes(canonical_json({"schema": SCHEMA, "inputs": inputs}))
    if (offset or queue_digest is not None) and queue_digest != queue_sha256:
        raise ContractError(
            "BOOKMARK_PREFILL_STALE: use the inspected suggestion digest for these exact inputs"
        )
    previous_source, previous_records, previous_bytes = previous
    previous_receipt = _finalized_receipt(
        previous_receipt_path, previous_bytes, expected_receipt_sha256
    )
    decisions = _approved_decisions(
        previous_receipt,
        previous_records,
        {
            "source_sha256": inputs["previous_sha256"],
            "catalog_sha256": catalog_sha256,
            "policy": inputs["policy"],
            "source_profile": previous_source["schema"],
        },
    )
    by_id = {record["id"]: record for record in previous_records}
    current_records = current[1]
    urls = Counter(record["url"] for record in current_records)
    suggestions = []
    needs_decision = []
    for record in current_records[offset : offset + limit]:
        record_id = record["id"]
        previous_record = by_id.get(record_id)
        if (
            previous_record is None
            or previous_record["evidence"]["sha256"] != record["evidence"]["sha256"]
            or not _plain_private_keep(decisions[record_id])
            or urls[record["url"]] != 1
            or url_is_unsafe(record["url"]) is not None
        ):
            needs_decision.append(record_id)
            continue
        suggestions.append(
            {
                "id": record_id,
                "action": "keep",
                "rationale": "Unchanged bookmark with a prior private keep. Review for this capture.",
                "new_title": None,
                "new_folders": None,
                "merge_into": None,
                "public_approval": False,
            }
        )
    page = {
        "schema": SCHEMA,
        "inputs": inputs,
        "offset": offset,
        "limit": limit,
        "next_offset": offset + limit
        if offset + limit < len(current_records)
        else None,
        "review": {
            "state": "unreviewed",
            "reviewers": [],
            "reviewed_at": None,
            "rationale": None,
        },
        "suggested_decisions": suggestions,
        "needs_decision": needs_decision,
        "queue_sha256": queue_sha256,
        "classification": "machine-local-control",
        "publication": "never-exportable",
    }
    return {**page, "page_sha256": digest_bytes(canonical_json(page))}
