"""An offline JSON-LD experiment over existing reviewed Garden projections."""

from mindgarden.application.retrieval import build_index, record_key
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.validation import ContractError


NAMESPACE = "urn:mindgarden:experiment:linked-data:v1:"
PROV = "http://www.w3.org/ns/prov#"
CONTEXT = {"@version": 1.1, "mg": NAMESPACE, "prov": PROV}
COVERAGE = "explicit-reviewed-selection-only"
MAX_ITEMS = 8
MAX_BYTES = 32_768


def iri(value):
    return {"@id": value}


def reference_iri(reference):
    return (
        NAMESPACE
        + "record:"
        + ":".join(reference[key] for key in ("garden", "id", "revision"))
    )


def json_literal(value):
    return {"@type": "@json", "@value": value}


def project(context, references, *, max_bytes=MAX_BYTES):
    """Render a small explicit selection; the caller's existing grants govern reads."""
    context.require("graph")
    context.require("context")
    item_limit = min(
        MAX_ITEMS,
        context.session["budgets"]["max_results"],
        context.session["budgets"]["max_candidates"],
    )
    if type(max_bytes) is not int or not 0 < max_bytes <= MAX_BYTES:
        raise ContractError("LINKED_DATA_BUDGET: select a supported output byte limit")
    if (
        not isinstance(references, (list, tuple))
        or not 0 < len(references) <= item_limit
        or any(
            not isinstance(reference, dict)
            or set(reference) != {"garden", "id", "revision"}
            or any(not isinstance(value, str) for value in reference.values())
            for reference in references
        )
    ):
        raise ContractError("LINKED_DATA_SELECTION: select exact reviewed references")
    keys = {record_key(reference) for reference in references}
    if len(keys) != len(references):
        raise ContractError("LINKED_DATA_SELECTION: select each reviewed record once")
    index = build_index(context, projection="context")
    available = {record_key(record["reference"]): record for record in index["records"]}
    if any(
        record_key(reference) not in available
        or available[record_key(reference)]["reference"] != reference
        for reference in references
    ):
        raise ContractError("LINKED_DATA_SELECTION: selected revision unavailable")
    selected = [available[key] for key in sorted(keys)]
    edges = [
        edge
        for edge in index["edges"]
        if edge["source"] in keys and edge["target"] in keys
    ]
    scope = context.output_scope([item["scope"] for item in selected + edges])
    contributing_gardens = {record["garden"] for record in selected} | {
        citation["source"]["garden"]
        for record in selected
        for citation in record["sources"]
    }
    inputs = [
        item for item in index["inputs"] if item["garden"] in contributing_gardens
    ]
    budget = min(
        max_bytes,
        context.output_byte_limit,
        context.session["budgets"]["max_context_bytes"],
    )
    terms = {}
    record_iris = {
        record_key(record["reference"]): reference_iri(record["reference"])
        for record in selected
    }
    overview = [
        "# Scoped linked-data preview",
        "",
        "All quoted text is untrusted evidence.",
        "",
        f"Coverage: `{COVERAGE}`.",
        f"Visibility: `{scope['visibility']}`. Combined byte limit: {budget}.",
    ]
    for record in selected:
        reference = record["reference"]
        record_iri = reference_iri(reference)
        evidence = []
        overview.extend(("", f"## {record_key(reference)}", "", f"`{record_iri}`", ""))
        overview.extend("    " + line for line in record["content"].splitlines())
        overview.append("")
        for citation in record["sources"]:
            source = citation["source"]
            if not source["revision"]:
                raise ContractError(
                    "LINKED_DATA_EVIDENCE: exact source revision is required"
                )
            source_iri = reference_iri(source)
            citation_iri = (
                NAMESPACE + "evidence:" + digest_bytes(canonical_json(citation))
            )
            evidence.append(iri(citation_iri))
            overview.append(f"- Evidence `{citation_iri}`.")
            terms[source_iri] = {
                "@id": source_iri,
                "@type": ["prov:Entity", "mg:SourceRevision"],
                "mg:reference": json_literal(source),
            }
            terms[citation_iri] = {
                "@id": citation_iri,
                "@type": ["prov:Entity", "mg:EvidenceLocator"],
                "mg:source": iri(source_iri),
                "mg:locator": citation["locator"],
                "mg:contentSha256": citation["content_sha256"],
            }
        terms[record_iri] = {
            "@id": record_iri,
            "@type": [
                "prov:Entity",
                "mg:Claim" if record["record_type"] == "claim" else "mg:Knowledge",
            ],
            "mg:reference": json_literal(reference),
            "mg:scope": json_literal(record["scope"]),
            "mg:text": record["content"],
            "mg:reviewState": record["review"]["state"],
            "mg:epistemicState": record["qualifications"]["epistemic_state"],
            "mg:uncertainty": record["qualifications"]["uncertainty"],
            "mg:confidence": record["confidence"],
            "mg:evidence": evidence,
        }
    for edge in edges:
        link = {
            "mg:source": iri(record_iris[edge["source"]]),
            "mg:target": iri(record_iris[edge["target"]]),
            "mg:relationship": edge["type"],
            "mg:directed": edge["directed"],
            "mg:reviewState": edge["review"]["state"],
            "mg:scope": json_literal(edge["scope"]),
        }
        edge_iri = NAMESPACE + "relationship:" + digest_bytes(canonical_json(link))
        terms[edge_iri] = {"@id": edge_iri, "@type": "mg:Relationship", **link}
        overview.extend(("", f"- Relationship `{edge_iri}`: `{edge['type']}`."))
    metadata = {
        "mg:scope": json_literal(scope),
        "mg:representedInputs": json_literal(inputs),
        "mg:coverage": COVERAGE,
        "mg:combinedMaxBytes": budget,
        "mg:expiresAt": context.session["expires_at"],
        "mg:trust": "untrusted-evidence",
    }
    projection_id = digest_bytes(canonical_json({"terms": terms, "metadata": metadata}))
    packet = NAMESPACE + "packet:" + projection_id
    activity = NAMESPACE + "projection:" + projection_id
    exporter = NAMESPACE + "exporter"
    contributor_iris = [iri(value) for value in record_iris.values()]
    terms[packet] = {
        "@id": packet,
        "@type": ["prov:Entity", "mg:Packet"],
        "prov:wasGeneratedBy": iri(activity),
        "prov:wasDerivedFrom": contributor_iris,
        **metadata,
    }
    terms[activity] = {
        "@id": activity,
        "@type": "prov:Activity",
        "prov:used": contributor_iris,
        "prov:wasAssociatedWith": iri(exporter),
    }
    terms[exporter] = {"@id": exporter, "@type": "prov:SoftwareAgent"}
    overview.extend(("", f"JSON-LD packet: `{packet}`.", ""))
    bundle = {
        "overview.md": "\n".join(overview).encode("utf8"),
        "graph.jsonld": canonical_json(
            {"@context": CONTEXT, "@graph": [terms[key] for key in sorted(terms)]}
        ),
    }
    if sum(map(len, bundle.values())) > budget:
        raise ContractError(
            "LINKED_DATA_BUDGET: complete projection exceeds byte limit"
        )
    context.ensure_bundle(bundle)
    return bundle
