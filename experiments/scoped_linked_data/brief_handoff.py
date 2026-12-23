"""Build an optional linked-data companion for the fictional reviewed brief."""

from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import mindgarden
from mindgarden.adapters.generated_files import apply_generated, complete_generated
from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.local_federation import verified_metadata
from mindgarden.application.query import QueryContext
from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json
from mindgarden.domain.validation import ContractError
from scripts.garden_brief_demo import (
    ROOT,
    command,
    entrypoint_ledger,
    prepare_demo,
    represented_citation,
)

from .projection import CONTEXT, MAX_BYTES, NAMESPACE, project, reference_iri

OUTPUT = "linked-data-companion"


def build_handoff(context, ledger, reference, citation, *, max_bytes=MAX_BYTES):
    """Check one exact pin from the ledger against fresh authorized graph bytes."""
    context.require("evidence")
    files = project(context, [reference], max_bytes=max_bytes)
    reviewed = next(
        (item for item in ledger["records"] if item["reference"] == reference), None
    )
    if (
        reviewed is None
        or reviewed["review"]["state"] != "approved"
        or citation not in reviewed["sources"]
    ):
        raise ContractError("BRIEF_HANDOFF: select an exact reviewed brief citation")

    graph = strict_json(files["graph.jsonld"])
    nodes = {node["@id"]: node for node in graph["@graph"]}
    selected = reference_iri(reference)
    source = reference_iri(citation["source"])
    locator = NAMESPACE + "evidence:" + digest_bytes(canonical_json(citation))
    record = nodes[selected]
    evidence = nodes[locator]
    packet = next(node for node in nodes.values() if "mg:Packet" in node["@type"])
    contributing = {reference["garden"]} | {
        item["source"]["garden"] for item in reviewed["sources"]
    }
    represented = [item for item in ledger["inputs"] if item["garden"] in contributing]
    if (
        graph["@context"] != CONTEXT
        or record["mg:reference"]["@value"] != reference
        or record["mg:reviewState"] != reviewed["review"]["state"]
        or {"@id": locator} not in record["mg:evidence"]
        or evidence["mg:source"] != {"@id": source}
        or evidence["mg:locator"] != citation["locator"]
        or evidence["mg:contentSha256"] != citation["content_sha256"]
        or nodes[source]["mg:reference"]["@value"] != citation["source"]
        or packet["prov:wasDerivedFrom"] != [{"@id": selected}]
        or {item["garden"] for item in represented} != contributing
        or packet["mg:representedInputs"]["@value"] != represented
        or packet["mg:scope"]["@value"] != context.output_scope([reviewed["scope"]])
    ):
        raise ContractError("BRIEF_HANDOFF: graph and reviewed brief selection differ")

    reopened = resolve_evidence(context, **citation)
    if (
        {key: reopened[key] for key in citation} != citation
        or not any(item["reference"] == reference for item in reopened["authorized_by"])
        or digest_bytes(reopened["text"].encode("utf8")) != citation["content_sha256"]
    ):
        raise ContractError(
            "BRIEF_HANDOFF: exact evidence no longer resolves under current authority"
        )
    files["from-brief.md"] = (
        "# Optional linked-data companion\n\n"
        "This graph covers one reviewed entry from the fictional garden brief. "
        "Reopen evidence using a current authorized Mindgarden session.\n\n"
        f"- [Local JSON-LD graph](graph.jsonld) · SHA-256 `{digest_bytes(files['graph.jsonld'])}`\n"
        f"- Reviewed record `{selected}`\n"
        f"- Exact evidence locator `{locator}`\n"
    ).encode("utf8")
    if sum(map(len, files.values())) > packet["mg:combinedMaxBytes"]:
        raise ContractError(
            "LINKED_DATA_BUDGET: complete brief companion exceeds byte limit"
        )
    context.ensure_bundle(files)
    return files


def run_handoff(workspace):
    with (
        patch("socket.socket", side_effect=AssertionError("Network attempted")),
        patch("urllib.request.urlopen", side_effect=AssertionError("HTTP attempted")),
        patch(
            "subprocess.run", side_effect=AssertionError("External process attempted")
        ),
    ):
        bindings, session = prepare_demo(Path(workspace))
        auth = ("--local-config", str(bindings), "--scope", str(session))
        brief = command("brief", *auth)
        assistant = command(
            "llms", "--repository-root", str(bindings.parent / "garden"), *auth
        )
        ledger = entrypoint_ledger(assistant)
        reference, citation = represented_citation(brief, ledger)
        context = QueryContext.load(bindings, session)
        files = build_handoff(context, ledger, reference, citation)
        digest = digest_bytes(
            canonical_json(
                {name: digest_bytes(content) for name, content in files.items()}
            )
        )
        limit = min(
            MAX_BYTES,
            context.output_byte_limit,
            context.session["budgets"]["max_context_bytes"],
        )
        if sum(map(len, complete_generated(files, digest).values())) > limit:
            raise ContractError(
                "LINKED_DATA_BUDGET: complete owned companion exceeds byte limit"
            )
        directory = bindings.parent.parent / OUTPUT
        apply_generated(
            directory,
            files,
            digest,
            digest,
            check_live=context.check_live,
            verify_inputs=lambda: verified_metadata(context),
            validate_output=context.ensure_bundle,
        )
    return directory


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    arguments = parser.parse_args()
    if not Path(mindgarden.__file__).resolve().is_relative_to(ROOT / "src"):
        parser.error("Use the source checkout with PYTHONPATH=src")
    try:
        directory = run_handoff(arguments.workspace)
    except (ContractError, OSError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(directory / "from-brief.md")


if __name__ == "__main__":
    main()
