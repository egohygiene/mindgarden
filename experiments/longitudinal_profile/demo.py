"""Rehearse a fictional care workflow in a fresh private workspace."""

from argparse import ArgumentParser
from pathlib import Path

from mindgarden.adapters.generated_files import apply_generated
from mindgarden.adapters.registry_files import control_path
from mindgarden.application.brief import markdown_text
from mindgarden.application.query import QueryContext
from mindgarden.domain.contracts import canonical_json, digest_bytes

from .fixture import (
    create_fixture,
    knowledge_reference,
    refresh_fixture,
    run_research,
    timeline_entries,
)
from .packet import export_packet, preview_packet, reopen_original
from .timeline import build_timeline

AS_OF = "2026-03-10"
QUESTIONS = {
    "personal": "personal-coverage-question",
    "companion": "companion-checkin-question",
}


def write_bundle(context, directory, files):
    digest = digest_bytes(
        canonical_json(
            {
                "authority_sha256": context.scope_digest(),
                "files": {
                    name: digest_bytes(content) for name, content in files.items()
                },
            }
        )
    )
    apply_generated(
        directory,
        files,
        digest,
        digest,
        check_live=context.check_live,
        verify_inputs=context.check_live,
        validate_output=context.ensure_bundle,
    )


def render_timeline(timeline):
    lines = ["# Fictional profile timeline", "", f"As of {timeline['as_of']}.", ""]
    for state in timeline["states"]:
        lines.append(f"- {markdown_text(state['topic'])} — {state['status']}")
    lines.extend(
        [
            "",
            "| Reviewed record | Effective from | Until (exclusive) | Captured | Verified | State |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in timeline["entries"]:
        identity = markdown_text(row["reference"]["id"])
        start, end, captured, verified = [
            row[field] or "Unknown"
            for field in (
                "effective_start",
                "effective_end",
                "captured_on",
                "verified_on",
            )
        ]
        lines.append(
            f"| {identity} | {start} | {end} | {captured} | {verified} | {row['state']} |"
        )
    lines.extend(
        ["", "Exact represented revisions and citations are in `timeline.json`.", ""]
    )
    return "\n".join(lines).encode()


def research_digest(fixture, groups):
    """Summarize demonstrated reads and leave original evidence in the vault."""
    digest = {}
    for group in groups:
        result = run_research(fixture, group)
        selected, citations = [], []
        for item in result["observations"]:
            if item["operation"] == "search":
                selected.extend(
                    {
                        "reference": record["reference"],
                        "title": record["title"],
                        "review": record["review"]["state"],
                    }
                    for record in item["payload"]["results"]
                )
            if item["operation"] == "evidence":
                citations.append(
                    {
                        key: item["payload"][key]
                        for key in ("source", "locator", "content_sha256")
                    }
                )
        digest[group] = {
            "inputs": result["inputs"],
            "matches": selected,
            "exact_citations": citations,
            "model_calls": result["usage"]["model_calls"],
        }
    return digest


def write_edition(workspace, edition, fixture, groups):
    context = QueryContext.load(
        fixture["configuration"], fixture["session_paths"]["joint"]
    )
    timeline = build_timeline(context, timeline_entries(fixture), as_of=AS_OF)
    digest = research_digest(fixture, groups)
    write_bundle(
        context,
        workspace / edition,
        {
            "timeline.md": render_timeline(timeline),
            "timeline.json": canonical_json(timeline),
            "research-digest.json": canonical_json(digest),
        },
    )


def run_demo(workspace, *, question_profile="personal"):
    question_id = QUESTIONS[question_profile]
    workspace = Path(workspace).absolute()
    control_path(workspace / "demo-control.json")
    workspace.mkdir(mode=0o700)
    fixture = create_fixture(workspace / "fictional-inputs", refreshed=False)
    write_edition(workspace, "earlier-edition", fixture, ("personal", "companion"))

    refresh_fixture(fixture)
    write_edition(
        workspace, "revised-edition", fixture, ("personal", "companion", "joint")
    )
    owner = QueryContext.load(
        fixture["configuration"], fixture["session_paths"][question_profile]
    )
    question = knowledge_reference(fixture["records"][question_id])
    plan = preview_packet(owner, [question])
    citation = plan["selected"][0]["citations"][0]
    original = reopen_original(owner, question, citation)
    if original["citation"] != citation:
        raise ValueError(
            "The reviewed original did not resolve to the selected citation"
        )
    questions = export_packet(owner, [question], plan_digest=plan["plan_sha256"])
    write_bundle(
        owner,
        workspace / "question-review",
        {"private-preview.json": canonical_json(plan)},
    )
    write_bundle(owner, workspace / "selected-questions", questions)
    return workspace


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument(
        "--question-profile", choices=tuple(QUESTIONS), default="personal"
    )
    args = parser.parse_args()
    workspace = run_demo(args.workspace, question_profile=args.question_profile)
    print(workspace / "revised-edition" / "timeline.md")
    print(workspace / "selected-questions" / "questions.md")


if __name__ == "__main__":
    main()
