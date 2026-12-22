"""Reviewed fictional professional questions over live Garden authority."""

from mindgarden.application.brief import MAX_DISPLAY_LENGTH, markdown_text
from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.query_view import metadata_view
from mindgarden.application.retrieval import build_index, record_key
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.scope import local_scope
from mindgarden.domain.scope_policy import require_destination
from mindgarden.domain.validation import ContractError


MAX_QUESTIONS = 6
MAX_PACKET_BYTES = 8192
OWNER = "owner-preview"
PUBLIC = "public-safe"


def _destination(context, audience):
    context.require("context")
    session = context.session
    if session["execution"] == "offline":
        if audience == OWNER and session["publication_authority"] == "never-exportable":
            return local_scope(publication="never-exportable")
        if (
            audience == PUBLIC
            and session.get("request_scope", {}).get("visibility") == "public"
            and session["publication_authority"] == "publishable"
            and set(session["allowed_visibilities"]) == {"public"}
        ):
            return local_scope("public", publication="publishable")
    raise ContractError(
        "PROFILE_PACKET_SCOPE: select the explicit audience and authorized scope"
    )


def _questions(context, references):
    budget = context.session["budgets"]
    limit = min(MAX_QUESTIONS, budget["max_results"], budget["max_candidates"])
    if (
        not isinstance(references, (list, tuple))
        or not 0 < len(references) <= limit
        or any(
            not isinstance(reference, dict)
            or set(reference) != {"garden", "id", "revision"}
            or any(
                not isinstance(value, str) or not value for value in reference.values()
            )
            for reference in references
        )
    ):
        raise ContractError(
            "PROFILE_PACKET_SELECTION: select bounded exact question references"
        )
    keys = [record_key(reference) for reference in references]
    if len(keys) != len(set(keys)):
        raise ContractError("PROFILE_PACKET_SELECTION: select each question once")
    index = build_index(context, projection="context")
    available = {record_key(item["reference"]): item for item in index["records"]}
    selected = []
    for key, reference in zip(keys, references, strict=True):
        item = available.get(key)
        if (
            item is None
            or item["reference"] != reference
            or item["record_type"] != "knowledge"
            or not item["sources"]
            or any(not citation["source"]["revision"] for citation in item["sources"])
            or not item["content"].endswith("?")
            or not item["content"].isprintable()
            or len(item["content"]) > MAX_DISPLAY_LENGTH
        ):
            raise ContractError(
                "PROFILE_PACKET_SELECTION: reviewed question or evidence unavailable"
            )
        selected.append(item)
    return selected


def _plan(context, references, audience, max_bytes):
    destination = _destination(context, audience)
    if type(max_bytes) is not int or not 0 < max_bytes <= MAX_PACKET_BYTES:
        raise ContractError(
            "PROFILE_PACKET_BUDGET: select a supported packet byte limit"
        )
    selected = _questions(context, references)
    scope = require_destination(
        [context.output_scope([item["scope"] for item in selected])],
        destination,
        operation="export",
    )
    if audience == PUBLIC:
        views = metadata_view(context)
        for item in selected:
            for citation in item["sources"]:
                reference = citation["source"]
                record = views[reference["garden"]]["records"][reference["id"]]
                if (
                    record["visibility"] != "public"
                    or record["publication"] != "eligible"
                    or record["review"]["state"] != "approved"
                ):
                    raise ContractError(
                        "PROFILE_PACKET_SCOPE: public questions need independently approved public sources"
                    )
    payload = {
        "schema": "mindgarden.experimental-professional-questions/v1",
        "audience": audience,
        "visibility": scope["visibility"],
        "questions": [item["content"] for item in selected],
    }
    label = (
        "Private owner preview."
        if audience == OWNER
        else "Reviewed public-safe wording."
    )
    lines = ["# Professional questions", "", label, "", "Questions for discussion.", ""]
    lines.extend(
        f"{number}. {markdown_text(question)}"
        for number, question in enumerate(payload["questions"], 1)
    )
    bundle = {
        "questions.md": ("\n".join(lines) + "\n").encode("utf8"),
        "questions.json": canonical_json(payload),
    }
    preview = {
        "audience": audience,
        "scope": scope,
        "authority_sha256": context.scope_digest(),
        "max_bytes": max_bytes,
        "selected": [
            {
                "reference": item["reference"],
                "question": item["content"],
                "review": item["review"],
                "citations": item["sources"],
            }
            for item in selected
        ],
        "files": {
            name: {"bytes": len(content), "sha256": digest_bytes(content)}
            for name, content in bundle.items()
        },
    }
    preview["plan_sha256"] = digest_bytes(canonical_json(preview))
    ceiling = min(max_bytes, context.session["budgets"]["max_context_bytes"])
    if max(sum(map(len, bundle.values())), len(canonical_json(preview))) > ceiling:
        raise ContractError(
            "PROFILE_PACKET_BUDGET: complete reviewed packet exceeds its byte limit"
        )
    context.ensure_bundle(bundle)
    return context.finalize(preview), bundle


def preview_packet(context, references, *, audience=OWNER, max_bytes=MAX_PACKET_BYTES):
    """Inspect exact selected citations and the rendered file digests locally."""
    preview, _ = _plan(context, references, audience, max_bytes)
    return preview


def export_packet(
    context, references, *, plan_digest, audience=OWNER, max_bytes=MAX_PACKET_BYTES
):
    """Return only redacted bytes after approval of the precise current preview."""
    preview, bundle = _plan(context, references, audience, max_bytes)
    if preview["plan_sha256"] != plan_digest:
        raise ContractError(
            "PROFILE_PACKET_STALE: review the current exact packet preview"
        )
    context.ensure_bundle(bundle)
    return bundle


def reopen_original(context, reference, citation):
    """Resolve a selected question's exact evidence under its private owner view."""
    _destination(context, OWNER)
    context.require("evidence")
    selected = _questions(context, [reference])[0]
    if citation not in selected["sources"]:
        raise ContractError(
            "PROFILE_PACKET_EVIDENCE: exact selected citation unavailable"
        )
    evidence = resolve_evidence(
        context, citation["source"], citation["locator"], citation["content_sha256"]
    )
    return context.finalize(
        {
            "reference": selected["reference"],
            "citation": citation,
            "scope": evidence["scope"],
            "trust": evidence["trust"],
            "text": evidence["text"],
        }
    )
