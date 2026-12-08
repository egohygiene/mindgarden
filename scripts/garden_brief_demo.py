#!/usr/bin/env python3
"""Rehearse a reviewed brief, agent entrypoint and fictional curation preview offline."""

from argparse import ArgumentParser
from contextlib import redirect_stderr, redirect_stdout
from html import escape
from io import StringIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
try:
    import mindgarden
except ModuleNotFoundError:
    sys.path.insert(0, str(ROOT / "src"))
    import mindgarden

from mindgarden.application.bindings import garden_fingerprint  # noqa: E402
from mindgarden.application.pilot import private_control  # noqa: E402
from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json  # noqa: E402
from mindgarden.domain.garden import evidence_bytes as select_evidence  # noqa: E402
from mindgarden.interfaces.cli import ExitCode, main as garden_cli  # noqa: E402
from mindgarden.interfaces.visit_demo import prepare_demo  # noqa: E402


def invoke(*arguments):
    with redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
        status = garden_cli(list(arguments))
    return status, stdout.getvalue().encode("utf8"), stderr.getvalue()


def command(*arguments):
    status, output, errors = invoke(*arguments)
    if status or errors:
        raise RuntimeError(f"Fictional {arguments[0]} failed. {errors.strip()}")
    return output


def expect_revision_denial(arguments, workspace):
    with patch("mindgarden.application.query.inspect_garden", side_effect=AssertionError("Opened stale bodies")):
        status, output, errors = invoke(*arguments, "--diagnostic-format", "json")
    if (status != ExitCode.CONTRACT or output or str(workspace) in errors
            or strict_json(errors)["diagnostics"][0]["code"] != "SESSION_REVISION"):
        raise RuntimeError("Stale authority did not return an opaque revision error before opening bodies")


def retain_output(path, content):
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        existing = private_control(path)
        if existing.stat().st_size != len(content) or existing.read_bytes() != content:
            raise ValueError(f"{path.name} already differs. Choose another disposable workspace.")
        return
    with os.fdopen(descriptor, "wb") as output:
        output.write(content)


def entrypoint_ledger(entrypoint):
    _, fence, ledger = entrypoint.partition(b"```json\n")
    if not fence or not ledger.endswith(b"```\n"):
        raise RuntimeError("Agent entrypoint did not contain its versioned JSON ledger")
    document = strict_json(ledger.removesuffix(b"```\n"))
    if (document["schema"], document["trust"], document["scope"]["publication"]) != (
        "mindgarden.agent-entrypoint/v1", "untrusted-evidence", "never-exportable",
    ):
        raise RuntimeError("Agent entrypoint lost its schema, provenance or private scope")
    return document


def represented_citation(brief, document):
    record = next((item for item in document["records"] if item["reference"]["id"] == "mock-career"), None)
    if record is None or record["review"]["state"] != "approved":
        raise RuntimeError("Expected a reviewed fictional record in the agent entrypoint")
    citation = record["sources"][0]
    source = citation["source"]
    parts = (f"{source['garden']}/{source['id']}", source["revision"], citation["locator"], citation["content_sha256"])
    if not any(all(f"`{part}`" in line for part in parts) for line in brief.decode("utf8").splitlines()):
        raise RuntimeError("The human brief did not include the agent entrypoint's exact citation")
    return record["reference"], citation


def read_evidence(auth, citation):
    source = citation["source"]
    raw = command(
        "evidence", *auth,
        "--garden-id", source["garden"], "--source-id", source["id"],
        "--revision", source["revision"], "--locator", citation["locator"],
        "--content-sha256", citation["content_sha256"],
    )
    evidence = strict_json(raw)
    if (
        evidence["trust"] != "untrusted-evidence"
        or evidence["scope"]["publication"] != "never-exportable"
        or evidence["source_review"]["state"] != "unreviewed"
        or {key: evidence[key] for key in citation} != citation
        or digest_bytes(evidence["text"].encode("utf8")) != citation["content_sha256"]
    ):
        raise RuntimeError("The exact reviewed evidence did not resolve under the same authority")
    return raw, evidence


def review_packet(bindings, auth, ledger):
    proposal_path = ROOT / "examples/mock-garden/manual-sweep.curation.json"
    arguments = ("gardenize", "--local-config", str(bindings), "--plan", str(proposal_path))
    preview_raw = command(*arguments)
    preview = strict_json(preview_raw)
    proposal_sha256 = digest_bytes(proposal_path.read_bytes())
    proposal = preview["inputs"]["proposal"]
    [candidate] = proposal["candidates"]
    output = candidate["output"]
    if (
        preview_raw != command(*arguments)
        or preview["inputs"]["proposal_sha256"] != proposal_sha256
        or proposal["review_authority"] is not None
        or output["review"]["state"] != "unreviewed"
        or any(link["review"]["state"] != "unreviewed" for link in output["synapses"])
    ):
        raise RuntimeError("Expected a reproducible preview that preserves human review authority")
    approved = {item["reference"]["id"]: item for item in ledger["records"] if item["review"]["state"] == "approved"}
    artifact_citations = {canonical_json(citation["source"]): citation for item in approved.values()
                          for citation in item["sources"] if citation["locator"] == "artifact"}
    producer = proposal["producer"]
    lines = [
        "# Fictional curation review", "", "**Awaiting human review.** Private fictional rehearsal.", "",
        f"Proposal `{proposal['id']}` · `{proposal_sha256}`",
        f"Drafted by `{producer['kind']}/{producer['id']}` · {escape(output['attribution'])}", "",
        f"## {escape(output['title'])}", "", escape(output["body"].strip()), "", escape(candidate["rationale"]), "",
        "## Unresolved questions", "", *(f"- {escape(item)}" for item in output["uncertainty"]), "",
        "## Exact evidence", "", "Excerpts are untrusted source data.", "",
    ]
    for citation in candidate["sources"]:
        source = citation["source"]
        _, evidence = read_evidence(auth, artifact_citations[canonical_json(source)])
        excerpt = select_evidence(evidence["text"].encode("utf8"), citation["locator"])
        if digest_bytes(excerpt) != citation["content_sha256"]:
            raise RuntimeError("The proposed excerpt differs from its exact citation")
        lines.extend([
            f"- `{source['garden']}/{source['id']}` at `{source['revision']}`",
            f"  · `{citation['locator']}` · SHA-256 `{citation['content_sha256']}`", "",
            *(f"  > {escape(line)}" for line in excerpt.decode("utf8").splitlines()), "",
        ])
    lines.extend(["## Proposed links", ""])
    for link in output["synapses"]:
        target = link["target"]
        represented = approved[target["id"]]
        if represented["reference"] != target:
            raise RuntimeError("A proposed link differs from its exact reviewed target")
        lines.append(f"- `{link['type']}` · {escape(represented['title'])} · "
                     f"`{target['garden']}/{target['id']}` at `{target['revision']}`")
    lines.extend([
        "", "## Human review checklist", "",
        "- [ ] Confirm the portfolio demonstration is described as an experiment.",
        "- [ ] Keep both reported delivery dates visible while the client agreement is missing.",
        "- [ ] Verify that both links help a reader check the evidence and revise the proposal if needed.",
        "- [ ] Record an explicit reviewer and run a fresh preview if choosing to approve an edited plan.", "",
    ])
    return "\n".join(lines).encode("utf8")


def research_request(ledger, record, citation):
    return {
        "schema": "mindgarden.research-request/v1",
        "id": "fictional-entrypoint-research",
        "question": "What reviewed evidence supports the keyboard navigation experiment?",
        "planner": {"id": "fictional-entrypoint", "kind": "external-client"},
        "gardens": ledger["inputs"],
        "sources": [citation],
        "allowed_tools": ["context", "evidence"],
        "expires_at": "2098-01-01T00:00:00Z",
        "budgets": {"max_steps": 2, "max_results": 2, "max_bytes": 16384,
                    "max_elapsed_ms": 60000, "max_model_calls": 0},
        "steps": [
            {"schema": "mindgarden.local-federation-query/v1", "gardens": ledger["inputs"],
             "operation": "context", "format": "json", "profile": {
                 "schema": "mindgarden.context-profile/v1", "id": "fictional-entrypoint-context",
                 "garden": record["garden"], "title": "Fictional keyboard experiment",
                 "description": "One reviewed note selected by exact represented revision.",
                 "query": "", "include": [record], "exclude": [], "kinds": [],
                 "max_items": 1, "max_bytes": 4096, "max_candidates": 1,
             }},
            {"operation": "evidence", "citation": citation},
        ],
    }


def verify_research(result, request, reference, citation):
    research = strict_json(result)
    context, excerpt = research["observations"]
    [included] = context["payload"]["included"]
    evidence = excerpt["payload"]
    if (
        research["inputs"] != request["gardens"]
        or research["scope"]["publication"] != "never-exportable"
        or research["trust"] != "untrusted-evidence"
        or research["usage"] != {"steps": 2, "results": 2, "model_calls": 0}
        or len(result) > request["budgets"]["max_bytes"]
        or included["reference"] != reference
        or included["sources"] != [citation]
        or included["review"]["state"] != "approved"
        or included["selection_reason"] != "explicit-include"
        or {key: evidence[key] for key in citation} != citation
        or digest_bytes(evidence["text"].encode("utf8")) != citation["content_sha256"]
        or not any(item["reference"] == reference for item in evidence["authorized_by"])
    ):
        raise RuntimeError("Agent research did not preserve its reviewed selection and exact source evidence")


def relocation_proof(workspace, brief, entrypoint, evidence_bytes):
    # Work only on a disposable second copy of the shipped fixture.
    with TemporaryDirectory(prefix=".relocation-", dir=workspace) as disposable:
        root = Path(disposable)
        bindings, scope = prepare_demo(root)
        auth = ("--local-config", str(bindings), "--scope", str(scope))
        previous_garden = bindings.parent / "garden"
        previous_vault = bindings.parent / "vault"
        ledger = entrypoint_ledger(entrypoint)
        reference, citation = represented_citation(brief, ledger)
        source_record = previous_garden / ".garden/sources" / (citation["source"]["id"] + ".json")
        artifact = strict_json(source_record.read_bytes())["artifact"]
        if artifact.get("vault", {}).get("id") != "synthetic-vault":
            raise RuntimeError("The selected citation must use the fictional vault")
        request = research_request(ledger, reference, citation)
        request_bytes = canonical_json(request)
        request_path = root / "research-request.json"
        retain_output(request_path, request_bytes)
        research = ("research", *auth, "--input", str(request_path))
        baseline = command(*research)
        verify_research(baseline, request, reference, citation)

        relocated_vault = root / "relocated-vault"
        relocate = ("vault", "relocate", "--local-config", str(bindings),
                    "--vault-id", "synthetic-vault", "--destination", str(relocated_vault))
        preview = strict_json(command(*relocate, "--plan"))
        command(*relocate, "--apply", "--plan-digest", preview["plan_sha256"])
        previous_vault.rename(root / "retained-original-vault")
        relocated_garden = previous_garden.rename(root / "relocated-garden")
        config = strict_json(bindings.read_bytes())
        config["gardens"][0]["root"] = str(relocated_garden)
        private_control(bindings).write_bytes(canonical_json(config))
        llms = ("llms", "--repository-root", str(relocated_garden))
        if (
            previous_garden.exists() or previous_vault.exists()
            or command("brief", *auth) != brief or command(*llms, *auth) != entrypoint
            or command(*research) != baseline or read_evidence(auth, citation)[0] != evidence_bytes
        ):
            raise RuntimeError("Relocated records did not reproduce exact projections, research and evidence")
        search = strict_json(command(
            "search", "--repository-root", str(relocated_garden), *auth,
            "--query", "keyboard-navigation", "--limit", "1",
        ))
        [match] = search["results"]
        if match["reference"] != reference or match["sources"] != [citation]:
            raise RuntimeError("Direct offline search lost the same reviewed note and evidence after rebind")

        # Change reviewed metadata in the disposable copy while keeping the cited
        # source and note body bytes intact. Neither old authority nor plans can
        # silently select the changed authorized garden revision.
        changed_note = relocated_garden / ".garden/knowledge/mock-career.json"
        changed_note.write_bytes(canonical_json({
            **strict_json(changed_note.read_bytes()), "title": "Fictional reviewed keyboard experiment",
        }))
        for arguments in (("brief", *auth), (*llms, *auth), research):
            expect_revision_denial(arguments, workspace)
        current_scope = root / "renewed-scope.json"
        command("scope", "--local-config", str(bindings), "--session-id", "fictional-relocation-renewed",
                "--readable-garden", reference["garden"], "--allowed-visibility", "personal",
                "--expires-at", "2099-01-01T00:00:00Z", "--output", str(current_scope))
        renewed = ("--local-config", str(bindings), "--scope", str(current_scope))
        expect_revision_denial(("research", *renewed, "--input", str(request_path)), workspace)
        updated_brief = command("brief", *renewed)
        updated_entrypoint = command(*llms, *renewed)
        updated_ledger = entrypoint_ledger(updated_entrypoint)
        if (updated_ledger["inputs"] == ledger["inputs"] or updated_brief == brief
                or represented_citation(updated_brief, updated_ledger) != (reference, citation)):
            raise RuntimeError("Renewal did not reflect the new garden revision with the same exact citation")
        updated_request = research_request(updated_ledger, reference, citation)
        updated_path = root / "renewed-request.json"
        retain_output(updated_path, canonical_json(updated_request))
        updated_result = command("research", *renewed, "--input", str(updated_path))
        verify_research(updated_result, updated_request, reference, citation)
        if any(str(workspace).encode() in value for value in (request_bytes, baseline, updated_result)):
            raise RuntimeError("Agent research exposed local paths")
        retain_output(workspace / "RESEARCH-REQUEST.json", request_bytes)
        return {
            "research_request_sha256": digest_bytes(request_bytes),
            "research_sha256": digest_bytes(baseline),
            "renewed_research_sha256": digest_bytes(updated_result),
            "portable_after_move": True,
            "direct_search_same_citation": True,
            "stale_scope_and_plan": "SESSION_REVISION",
        }


def run_demo(workspace, *, prove_relocation=False):
    workspace = workspace.expanduser().absolute()
    with (
        patch.dict(os.environ, {}, clear=True),
        patch("socket.socket", side_effect=AssertionError("Network attempted")),
        patch("urllib.request.urlopen", side_effect=AssertionError("HTTP attempted")),
        patch("subprocess.run", side_effect=AssertionError("External process attempted")),
    ):
        bindings, scope = prepare_demo(workspace)
        auth = ("--local-config", str(bindings), "--scope", str(scope))
        brief = command("brief", *auth)
        entrypoint_args = ("llms", "--repository-root", str(bindings.parent / "garden"), *auth)
        entrypoint = command(*entrypoint_args)
        if command("brief", *auth) != brief or command(*entrypoint_args) != entrypoint:
            raise RuntimeError("Identical inputs did not rebuild identical projections")
        ledger = entrypoint_ledger(entrypoint)
        record, citation = represented_citation(brief, ledger)
        evidence_bytes, evidence = read_evidence(auth, citation)
        if not any(item["reference"] == record for item in evidence["authorized_by"]):
            raise RuntimeError("Evidence authority did not include the represented note")
        garden = bindings.parent / "garden"
        revision = garden_fingerprint(garden)
        packet = review_packet(bindings, auth, ledger)
        if (
            garden_fingerprint(garden) != revision
            or command("brief", *auth) != brief
            or command(*entrypoint_args) != entrypoint
        ):
            raise RuntimeError("Preview changed canonical records or an authorized projection")
        if any(str(workspace).encode() in output for output in (brief, entrypoint, evidence_bytes, packet)):
            raise RuntimeError("A projection exposed the machine-local workspace")
        brief_path = workspace / "GARDEN-BRIEF.md"
        retain_output(brief_path, brief)
        retain_output(workspace / "llms.txt", entrypoint)
        retain_output(workspace / "CURATION-REVIEW.md", packet)
        command("brief", *auth, "--check", str(brief_path))
        relocation = {"relocation": relocation_proof(workspace, brief, entrypoint, evidence_bytes)} if prove_relocation else {}
    return {
        "schema": "mindgarden.fictional-brief-proof/v1",
        "status": "passed-fictional-brief",
        "brief_sha256": digest_bytes(brief),
        "entrypoint_sha256": digest_bytes(entrypoint),
        "review_packet_sha256": digest_bytes(packet),
        "review_status": "awaiting-human-review",
        "evidence_sha256": digest_bytes(evidence_bytes),
        "reviewed_reference": record,
        "citation": citation,
        "scope": evidence["scope"],
        "network": "blocked",
        "model_calls": 0,
        **relocation,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True, help="New or existing owned fictional workspace outside Git")
    parser.add_argument("--prove-relocation", action="store_true", help="Exercise the exact research request across a disposable local move")
    engine = parser.add_mutually_exclusive_group()
    engine.add_argument("--require-source", action="store_true")
    engine.add_argument("--require-installed", action="store_true")
    arguments = parser.parse_args()
    module = Path(mindgarden.__file__).resolve()
    source_engine = module.is_relative_to(ROOT / "src")
    if arguments.require_source and not source_engine:
        parser.error("Exact source engine required")
    if arguments.require_installed and (source_engine or not module.is_relative_to(Path(sys.prefix).resolve())):
        parser.error("Installed engine required")
    try:
        receipt = run_demo(arguments.workspace, prove_relocation=arguments.prove_relocation)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(canonical_json(receipt).decode("utf8"), end="")


if __name__ == "__main__":
    main()
