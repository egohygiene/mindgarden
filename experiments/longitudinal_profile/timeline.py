"""An authored temporal view over exact, reviewed Garden evidence."""

from copy import deepcopy
from dataclasses import dataclass
from datetime import date
from itertools import islice
import re

from mindgarden.application.local_federation import verified_metadata
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.garden import evidence_bytes
from mindgarden.domain.validation import ContractError

CLASSIFICATIONS = frozenset(
    {
        "reported-observation",
        "professional-finding",
        "hypothesis",
        "source-evidence",
        "synthesis",
    }
)
STATE_CLASSIFICATIONS = frozenset({"reported-observation", "professional-finding"})


@dataclass(frozen=True)
class TimelineEntry:
    topic: str
    reference: dict
    classification: str
    captured_on: str
    effective_start: str | None = None
    effective_end: str | None = None
    verified_on: str | None = None
    fresh_through: str | None = None
    supersedes: tuple[dict, ...] = ()
    published_on: str | None = None
    retrieved_on: str | None = None


def _date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        parsed = date.fromisoformat(value)
        if value == parsed.isoformat():
            return parsed
    except (TypeError, ValueError):
        pass
    raise ContractError("TIMELINE_DATE: use a calendar date in YYYY-MM-DD form")


def _reference(reference: dict) -> tuple[str, str, str]:
    if (
        not isinstance(reference, dict)
        or set(reference) != {"garden", "id", "revision"}
        or any(not isinstance(value, str) for value in reference.values())
        or any(
            not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", reference[key])
            for key in ("garden", "id")
        )
        or not re.fullmatch(r"sha256:[0-9a-f]{64}", reference["revision"])
    ):
        raise ContractError(
            "TIMELINE_REFERENCE: supply an exact Garden record reference"
        )
    return reference["garden"], reference["id"], reference["revision"]


def _bound_pin(context, reference):
    if not isinstance(reference, dict):
        return None
    pin = tuple(reference.get(key) for key in ("garden", "id", "revision"))
    if (
        all(isinstance(value, str) for value in pin)
        and pin[0] in context.bindings.gardens
    ):
        return pin
    return None


def _dates(entry: TimelineEntry) -> dict:
    if (
        not isinstance(entry, TimelineEntry)
        or not isinstance(entry.topic, str)
        or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry.topic)
        or len(entry.topic) > 64
        or not isinstance(entry.classification, str)
        or entry.classification not in CLASSIFICATIONS
        or not isinstance(entry.supersedes, tuple)
        or len(entry.supersedes) > 8
    ):
        raise ContractError("TIMELINE_ENTRY: supply a bounded authored observation")
    fields = (
        "captured_on",
        "effective_start",
        "effective_end",
        "verified_on",
        "fresh_through",
    )
    dates = {field: _date(getattr(entry, field)) for field in fields}
    captured, start, end, verified, fresh = dates.values()
    if (
        captured is None
        or (start and end and end <= start)
        or (verified and verified < captured)
        or (fresh and (verified is None or fresh < verified))
    ):
        raise ContractError(
            "TIMELINE_DATE: capture, verification, effective interval or freshness disagree"
        )
    dates.update(
        published_on=_date(entry.published_on), retrieved_on=_date(entry.retrieved_on)
    )
    return dates


def _approved(view: dict, pin: tuple[str, str, str]) -> dict | None:
    garden, record_id, revision = pin
    record = view["records"].get(record_id)
    if (
        record is None
        or record["schema"] not in {"mindgarden.knowledge/v1", "mindgarden.claim/v1"}
        or record["review"]["state"] != "approved"
        or record["status"] not in {"active", "archived", "deprecated"}
        or (garden, record_id) in view["retired"]
    ):
        return None
    represented = record.get("content", {}).get("sha256") or digest_bytes(
        canonical_json(record)
    )
    return record if revision == "sha256:" + represented else None


def _exact_sources(record: dict, owners: dict) -> list[dict]:
    citations = record.get("sources")
    if citations is None:
        citations = [
            item["target"] for item in record["evidence"] if "source" in item["target"]
        ]
    for citation in citations:
        source = citation["source"]
        owner = owners.get(source["garden"])
        if (
            owner is None
            or owner.hashes.get(source["id"]) is None
            or source["id"] not in owner.contents
        ):
            return []
        if source["revision"] != "sha256:" + owner.hashes[source["id"]]:
            return []
        if (
            digest_bytes(
                evidence_bytes(owner.contents[source["id"]], citation["locator"])
            )
            != citation["content_sha256"]
        ):
            raise ContractError(
                "QUERY_INTEGRITY: selected timeline evidence checksum differs"
            )
    return sorted(
        {canonical_json(citation): citation for citation in citations}.values(),
        key=canonical_json,
    )


def _state(entry: TimelineEntry, dates: dict, record: dict, as_of: date) -> str:
    start, end, verified, fresh = (
        dates[key]
        for key in ("effective_start", "effective_end", "verified_on", "fresh_through")
    )
    if record["status"] != "active" or (end is not None and end <= as_of):
        return "historical"
    if start is None:
        return "unknown"
    if start > as_of:
        return "future"
    if (
        entry.classification not in STATE_CLASSIFICATIONS
        or verified is None
        or verified > as_of
        or fresh is None
    ):
        return "unknown"
    return "stale" if fresh < as_of else "effective"


def _resolve_states(entries: list[dict]) -> list[dict]:
    topics = {}
    for entry in entries:
        topics.setdefault((entry["reference"]["garden"], entry["topic"]), []).append(
            entry
        )
    states = []
    for (garden, topic), members in sorted(topics.items()):
        candidates = [
            row["reference"] for row in members if row["state"] == "effective"
        ]
        stale = [row["reference"] for row in members if row["state"] == "stale"]
        status = (
            "ambiguous"
            if len(candidates) > 1
            else "current"
            if candidates
            else "stale"
            if stale
            else "unknown"
        )
        states.append(
            {
                "garden": garden,
                "topic": topic,
                "status": status,
                "current": candidates[0] if status == "current" else None,
                "candidates": candidates or stale,
            }
        )
    return states


def build_timeline(context, entries, *, as_of: str) -> dict:
    """Filter explicit member/record pins under existing authority and date them."""
    context.require("index")
    day = _date(as_of)
    authored = list(islice(entries, 33))
    if day is None or len(authored) > 32:
        raise ContractError(
            "TIMELINE_INPUT: supply a date and up to 32 authored observations"
        )

    requests = []
    for entry in authored:
        if not isinstance(entry, TimelineEntry):
            raise ContractError("TIMELINE_ENTRY: supply a bounded authored observation")
        pin = _bound_pin(context, entry.reference)
        if pin is not None:
            requests.append((entry, pin))

    rows, selected, scopes = {}, {}, []
    if requests:
        views = verified_metadata(context)
        for original, pin in requests:
            record = _approved(views[pin[0]], pin)
            if record is None:
                continue
            entry = deepcopy(original)
            _reference(entry.reference)
            dates = _dates(entry)
            if dates["captured_on"] > day:
                continue
            if pin in selected:
                raise ContractError(
                    "TIMELINE_ENTRY: select each exact observation once"
                )
            selected[pin] = (entry, dates, record)
        if selected:
            owners = context.snapshots()
            for pin, (entry, dates, record) in sorted(selected.items()):
                owner = owners[pin[0]]
                if "sha256:" + owner.hashes.get(pin[1], "") != pin[2]:
                    continue
                citations = _exact_sources(record, owners)
                if not citations:
                    continue
                scopes.append(views[pin[0]]["scopes"][pin[1]])
                rows[pin] = {
                    "topic": entry.topic,
                    "reference": entry.reference,
                    "classification": entry.classification,
                    "review_state": "approved",
                    "record_status": record["status"],
                    "sources": citations,
                    "supersedes": [],
                    "state": _state(entry, dates, record, day),
                    **{
                        key: value.isoformat() if value is not None else None
                        for key, value in dates.items()
                    },
                }

    superseded = set()
    for pin, row in rows.items():
        entry, dates, record = selected[pin]
        targets = {
            _reference(relation)
            for relation in entry.supersedes
            if _bound_pin(context, relation) in rows
        }
        for target in sorted(targets):
            if (
                target[0] != pin[0]
                or rows[target]["topic"] != entry.topic
                or rows[target]["reference"] not in record.get("supersedes", [])
            ):
                raise ContractError(
                    "TIMELINE_SUPERSESSION: a selected correction needs exact reviewed same-topic history"
                )
            row["supersedes"].append(rows[target]["reference"])
            # A stale replacement can still supersede history. A draft temporal
            # interpretation or a future placement cannot erase a known record.
            if (
                entry.classification in STATE_CLASSIFICATIONS
                and dates["effective_start"] is not None
                and dates["verified_on"] is not None
                and max(dates["effective_start"], dates["verified_on"]) <= day
            ):
                superseded.add(target)
    for pin in superseded:
        rows[pin]["state"] = "superseded"

    ordered = sorted(
        rows.values(),
        key=lambda row: (
            row["reference"]["garden"],
            row["topic"],
            row["effective_start"] or "",
            row["captured_on"],
            row["reference"]["id"],
        ),
    )
    if len(ordered) > context.session["budgets"]["max_results"]:
        raise ContractError(
            "QUERY_BUDGET: authorized timeline entries exceed the result budget"
        )
    result = {
        "schema": "mindgarden.experimental-longitudinal-timeline/v1",
        "as_of": as_of,
        "scope": context.output_scope(scopes),
        "entries": ordered,
        "states": _resolve_states(ordered),
    }
    content = canonical_json(result)
    if len(content) > context.session["budgets"]["max_context_bytes"]:
        raise ContractError(
            "CONTEXT_BUDGET: timeline evidence exceeds the context byte budget"
        )
    context.ensure_output(content)
    return result
