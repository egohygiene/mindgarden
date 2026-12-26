#!/usr/bin/env python3
"""Exercise skills-first local onboarding with authored fictional data."""

from argparse import ArgumentParser
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

# Make the checked-in demo helper visible when Python uses isolated mode.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from private_garden_demo import TIME, cli, cli_json, mindgarden, mindgarden_main

from mindgarden.adapters.registry_files import control_path, create_control
from mindgarden.application.bindings import garden_fingerprint
from mindgarden.application.records import UNREVIEWED
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.scope import local_scope
from mindgarden.interfaces.cli import ExitCode

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("profiles/agent/mindgarden-onboarding/SKILL.md")
GARDEN = "synthetic-onboarding"
VAULT = "synthetic-vault"
SOURCE = b"The fictional observatory runs a shadow experiment in spring.\n"
QUERY = "shadow experiment"
EXPIRY = "2099-01-01T00:00:00Z"


def save_json(path, value):
    create_control(path, canonical_json(value))


def plan_and_apply(arguments):
    plan = cli_json([*arguments, "--plan"])
    result = cli_json([*arguments, "--apply", "--plan-digest", plan["plan_sha256"]])
    return plan, result


def new_session(config, path):
    cli_json(
        [
            "scope",
            "--local-config",
            str(config),
            "--session-id",
            path.stem,
            "--readable-garden",
            GARDEN,
            "--allowed-visibility",
            "personal",
            "--allowed-review-state",
            "approved",
            "--projection",
            "search",
            "--projection",
            "evidence",
            "--expires-at",
            EXPIRY,
            "--output",
            str(path),
        ]
    )
    return read_object(path)


def expect_denial(arguments, code, *, json_diagnostic=False):
    with redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
        status = mindgarden_main(arguments)
    assert status == ExitCode.CONTRACT and stdout.getvalue() == ""
    if json_diagnostic:
        assert [
            item["code"] for item in json.loads(stderr.getvalue())["diagnostics"]
        ] == [code]
    else:
        assert code in stderr.getvalue(), stderr.getvalue()
    return stderr.getvalue()


def preview_curation(config, plan):
    return cli_json(["gardenize", "--local-config", str(config), "--plan", str(plan)])


def curation_apply(config, plan, digest):
    return [
        "gardenize",
        "--local-config",
        str(config),
        "--apply",
        str(plan),
        "--plan-digest",
        digest,
    ]


def candidate(citation, identity, body):
    template = read_object(
        ROOT / "tests/fixtures/conversation-archives/authored-plan.json"
    )
    template.update(garden=GARDEN, id=identity, review_authority=None)
    item = template["candidates"][0]
    item.update(
        action="summarize",
        rationale="Authored fictional onboarding summary.",
        sources=[citation],
    )
    item["output"].update(
        id=identity,
        title="Fictional " + identity.replace("-", " "),
        body=body,
        review=deepcopy(UNREVIEWED),
        status="proposed",
    )
    return template


def approve_fixture(proposal):
    approved = deepcopy(proposal)
    approved["review_authority"] = {"kind": "human", "id": "synthetic-reviewer"}
    approved["candidates"][0]["output"].update(
        status="active",
        review={
            "state": "approved",
            "reviewers": ["synthetic-reviewer"],
            "reviewed_at": TIME,
            "rationale": "Simulated operator review of fictional text.",
        },
    )
    return approved


def workspace_setup(workspace, skill):
    control_path(workspace / "bindings.json")
    if workspace.exists() and (not workspace.is_dir() or any(workspace.iterdir())):
        raise ValueError("Choose a new or empty private fictional workspace")
    create_control(
        workspace / ".agents" / "skills" / SKILL.parent.name / SKILL.name, skill
    )
    garden, source_vault = workspace / "garden", workspace / "source-vault"
    garden.mkdir(mode=0o700)
    init = [
        "init",
        "--repository-root",
        str(garden),
        "--garden-id",
        GARDEN,
        "--title",
        "Fictional onboarding",
        "--visibility",
        "private",
        "--kind",
        "personal",
        "--owner",
        "synthetic-owner",
    ]
    plan = cli_json(init)
    cli([*init, "--apply", "--plan-digest", plan["plan_sha256"]])
    assert (
        cli_json(["validate", "--repository-root", str(garden), "--format", "json"])[
            "status"
        ]
        == "valid"
    )
    config = workspace / "bindings.json"
    save_json(
        config,
        {
            "schema": "mindgarden.local-bindings/v1",
            "gardens": [{"id": GARDEN, "root": str(garden), "scope": local_scope()}],
            "vaults": [
                {"id": VAULT, "adapter": "filesystem", "root": str(source_vault)}
            ],
            "revoked_sessions": [],
        },
    )
    vault = ["--local-config", str(config), "--vault-id", VAULT]
    plan_and_apply(["vault", "init", *vault])
    return garden, config, vault


def capture_fixture(workspace, garden, vault):
    source = workspace / "selected.txt"
    create_control(source, SOURCE)
    ingest = [
        "ingest",
        "--repository-root",
        str(garden),
        *vault,
        "--input",
        str(source),
        "--source-id",
        "synthetic-shadow-experiment",
        "--title",
        "Fictional source",
        "--origin",
        "urn:synthetic:onboarding",
        "--captured",
        TIME,
        "--owner",
        "synthetic-owner",
        "--rights",
        "Authored synthetic text.",
        "--media-type",
        "text/plain",
        "--adapter",
        "plain-text",
    ]
    plan, applied = plan_and_apply(ingest)
    assert applied["applied"] and not plan_and_apply(ingest)[1]["applied"]
    citation = plan["inputs"]["normalized_sources"][0]["evidence"][0]
    assert citation["content_sha256"] == digest_bytes(SOURCE)
    return citation


def recall(config, garden, session):
    return cli_json(
        [
            "search",
            "--repository-root",
            str(garden),
            "--local-config",
            str(config),
            "--scope",
            str(session),
            "--query",
            QUERY,
        ]
    )["results"]


def research(workspace, config, garden, session_path, session, citation):
    request = workspace / "research.json"
    save_json(
        request,
        {
            "schema": "mindgarden.research-request/v1",
            "id": "synthetic-request",
            "question": "What did the fictional observatory schedule?",
            "planner": {"id": "local-manual", "kind": "external-client"},
            "gardens": session["readable"],
            "sources": [citation],
            "allowed_tools": ["evidence"],
            "expires_at": session["expires_at"],
            "budgets": {
                "max_steps": 1,
                "max_results": 1,
                "max_bytes": 16384,
                "max_elapsed_ms": 60000,
                "max_model_calls": 0,
            },
            "steps": [{"operation": "evidence", "citation": citation}],
        },
    )
    arguments = [
        "research",
        "--local-config",
        str(config),
        "--scope",
        str(session_path),
        "--input",
        str(request),
        "--diagnostic-format",
        "json",
    ]
    before = garden_fingerprint(garden)
    result = cli_json(arguments)
    evidence = result["observations"][0]["payload"]
    assert result["scope"]["publication"] == "never-exportable"
    assert result["interpretations"] == [] and result["usage"]["model_calls"] == 0
    assert evidence["trust"] == "untrusted-evidence"
    assert evidence["source_review"]["state"] == "unreviewed"
    assert all(evidence[k] == v for k, v in citation.items())
    assert evidence["text"].encode() == SOURCE and garden_fingerprint(garden) == before
    return arguments, result


def synthesize(workspace, garden, config, citation):
    draft = candidate(
        citation,
        "research-summary",
        "The fictional shadow experiment is scheduled in spring. Timing is provisional.\n",
    )
    draft_path = workspace / "summary-proposal.json"
    save_json(draft_path, draft)
    initial = garden_fingerprint(garden)
    preview = preview_curation(config, draft_path)
    assert garden_fingerprint(garden) == initial
    reviewed_path = workspace / "summary-reviewed.json"
    approved = approve_fixture(draft)
    save_json(reviewed_path, approved)
    expect_denial(
        curation_apply(config, reviewed_path, preview["plan_sha256"]), "PLAN_STALE"
    )
    assert garden_fingerprint(garden) == initial
    digest = preview_curation(config, reviewed_path)["plan_sha256"]
    assert cli_json(curation_apply(config, reviewed_path, digest))["applied"]
    expect_denial(curation_apply(config, reviewed_path, digest), "PLAN_STALE")
    refreshed = preview_curation(config, reviewed_path)["plan_sha256"]
    assert not cli_json(curation_apply(config, reviewed_path, refreshed))["applied"]
    conflicting_path = workspace / "summary-conflict.json"
    approved["candidates"][0]["output"]["body"] = "Conflicting synthetic content.\n"
    save_json(conflicting_path, approved)
    saved = garden_fingerprint(garden)
    expect_denial(
        ["gardenize", "--local-config", str(config), "--plan", str(conflicting_path)],
        "CURATION_CONFLICT",
    )
    assert garden_fingerprint(garden) == saved


def run_demo(workspace, skill):
    workspace = workspace.expanduser().absolute()
    with (
        patch.dict(os.environ, {}, clear=True),
        patch("socket.socket", side_effect=AssertionError("Network attempted")),
        patch("urllib.request.urlopen", side_effect=AssertionError("HTTP attempted")),
        patch(
            "subprocess.Popen", side_effect=AssertionError("External process attempted")
        ),
    ):
        garden, config, vault = workspace_setup(workspace, skill)
        citation = capture_fixture(workspace, garden, vault)
        session_path = workspace / "initial-read.json"
        new_session(config, session_path)
        assert recall(config, garden, session_path) == []
        drive = workspace / "unconfigured-drive.json"
        fixture = ROOT / "tests/fixtures/contracts/v1/valid/drive-binding.json"
        create_control(drive, fixture.read_bytes())
        with redirect_stdout(StringIO()) as output:
            status = mindgarden_main(
                [
                    "pilot",
                    "preflight",
                    *vault,
                    "--scope",
                    str(session_path),
                    "--garden-id",
                    GARDEN,
                    "--classification",
                    "personal",
                    "--drive-binding",
                    str(drive),
                ]
            )
        assert status == ExitCode.CONTRACT
        preflight = json.loads(output.getvalue())
        assert preflight["status"] == "blocked" and preflight["network_calls"] == 0
        assert {
            "check": "cached-drive-credential",
            "status": "unavailable",
        } in preflight["checks"]

        # An explicitly reviewed fixture supplies the first recallable record.
        seed = approve_fixture(
            candidate(
                citation,
                "reviewed-source-note",
                "Shadow experiment: fictional observatory schedule.\n",
            )
        )
        seed_path = workspace / "seed-review.json"
        save_json(seed_path, seed)
        digest = preview_curation(config, seed_path)["plan_sha256"]
        assert cli_json(curation_apply(config, seed_path, digest))["applied"]
        session_path = workspace / "reviewed-read.json"
        session = new_session(config, session_path)
        (entry,) = recall(config, garden, session_path)
        assert entry["sources"] == [citation] and entry["review"]["state"] == "approved"
        request, result = research(
            workspace, config, garden, session_path, session, citation
        )
        synthesize(workspace, garden, config, citation)
        expect_denial(request, "SESSION_REVISION", json_diagnostic=True)

        fresh_path = workspace / "final-read.json"
        fresh_session = new_session(config, fresh_path)
        assert {
            item["reference"]["id"] for item in recall(config, garden, fresh_path)
        } == {
            "reviewed-source-note",
            "research-summary",
        }
        revoked = read_object(config)
        revoked["revoked_sessions"] = [fresh_session["id"]]
        revoked_path = workspace / "revoked-bindings.json"
        save_json(revoked_path, revoked)
        diagnostic = expect_denial(
            [
                "search",
                "--repository-root",
                str(garden),
                "--local-config",
                str(revoked_path),
                "--scope",
                str(fresh_path),
                "--query",
                QUERY,
                "--diagnostic-format",
                "json",
            ],
            "SESSION_REVOKED",
            json_diagnostic=True,
        )
        assert str(workspace) not in diagnostic
        assert cli_json(["vault", "audit", *vault])["status"] == "verified"
        assert (workspace / "selected.txt").read_bytes() == SOURCE
    return {
        "schema": "mindgarden.synthetic-agent-onboarding-proof/v1",
        "status": "passed",
        "workflows": ["initialize", "capture", "recall", "research", "synthesize"],
        "skill_sha256": digest_bytes(skill),
        "skill_scope": "fictional-workspace",
        "citation": citation,
        "research_sha256": digest_bytes(canonical_json(result)),
        "model_calls": 0,
        "missing_drive": "blocked",
        "stale_session": "SESSION_REVISION",
        "revoked_session": "SESSION_REVOKED",
        "replay": "verified-no-overwrite",
        "vault": "verified",
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
        help="New or empty owned fictional workspace outside Git",
    )
    engine = parser.add_mutually_exclusive_group()
    engine.add_argument("--require-source", action="store_true")
    engine.add_argument("--require-installed", action="store_true")
    args = parser.parse_args()
    engine_path = Path(mindgarden.__file__).resolve()
    source = engine_path.is_relative_to(ROOT / "src")
    if args.require_source and not source:
        parser.error("This checkout's source engine is required")
    if args.require_installed and (
        source or not engine_path.is_relative_to(Path(sys.prefix).resolve())
    ):
        parser.error(
            "An engine installed in the current interpreter prefix is required"
        )
    skill_path = (
        ROOT / SKILL if source else Path(sys.prefix) / "share/mindgarden" / SKILL
    )
    receipt = run_demo(args.workspace, skill_path.read_bytes())
    print(canonical_json(receipt).decode(), end="")


if __name__ == "__main__":
    main()
