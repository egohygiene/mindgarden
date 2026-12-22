#!/usr/bin/env python3
"""Check the pinned Relay Decisions preview beside caller-owned pages."""

from argparse import ArgumentParser
from copy import deepcopy
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import parse_qs, urljoin, urlsplit

from verify_decision_relationships import FIXTURES, ROOT, module, verify


def file_hashes(root):
    from mindgarden.domain.contracts import digest_bytes

    return {
        str(path.relative_to(root)): digest_bytes(path.read_bytes())
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def build_preview(owner_sources, portal):
    from mindgarden.domain.contracts import read_object

    proof = verify(owner_sources)
    action = owner_sources / "relay/actions/repository-intelligence"
    relay = module(
        "decision_browser_relay",
        action / "scripts/generate_repository_intelligence_site.py",
    )
    snapshot = read_object(FIXTURES / "relationships-snapshot.json")
    repository = snapshot["repository"]["repository"]
    commit = snapshot["represented_commit"]
    summary = {"repository": {"name": repository, "source_commit": commit}}
    provenance = {"consumer": {"repository": repository, "source_commit": commit}}
    relay.validate_site_contracts(summary, provenance, repository, commit)
    relay.validate_snapshot(snapshot, repository, commit)

    for name in ("garden", "history", "decisions"):
        page = portal / name / "index.html"
        page.parent.mkdir()
        page.write_text(
            f"<!doctype html><title>Caller-owned {name}</title>\n", encoding="utf-8"
        )
    siblings = file_hashes(portal)
    output = portal / "intelligence"

    def render(model, directory):
        if model is not None:
            relay.validate_snapshot(model, repository, commit)
        relay.write_site(
            output_root=directory,
            summary=summary,
            provenance=provenance,
            snapshot=model,
            repository=repository,
            source_commit=commit,
            stylesheet_source=action / "assets/site.css",
            script_source=action / "assets/site.js",
        )

    render(snapshot, output)
    first = file_hashes(output)
    render(snapshot, output)
    assert file_hashes(output) == first
    after = file_hashes(portal)
    assert {path: after[path] for path in siblings} == siblings

    def with_collection(**changes):
        result = deepcopy(snapshot)
        claim = result["coverage"]["domains"]["decisions"]
        claim.update(changes)
        for view in result["views"].values():
            coverage = view.get("collection_coverage", {})
            if "decisions" in coverage:
                coverage["decisions"] = claim
        return result

    empty = with_collection(collection="observed_empty")
    empty["views"]["decisions"]["decisions"] = []
    render(empty, portal / "empty")
    render(None, portal / "unavailable")
    render(with_collection(freshness="stale"), portal / "stale")
    render(with_collection(collection="partial", reason="filtered"), portal / "partial")
    try:
        render({**snapshot, "represented_commit": "0" * 40}, portal / "invalid")
    except relay.SiteInputError:
        assert not (portal / "invalid").exists()
    else:
        raise AssertionError("Relay accepted a snapshot for a different commit")
    return proof, first


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def inspect_controls(page, nodes, expect):
    inherited = next(node for node in nodes if node["decision_scope"] == "organization")
    local = next(node for node in nodes if node["status"] == "superseded")
    visible_cards = page.locator("[data-decision-record]:visible")
    scope = page.get_by_role("combobox", name="Authority", exact=True)
    scope.select_option("organization")
    expect(visible_cards).to_have_count(1)
    expect(visible_cards).to_have_attribute("data-entity-id", inherited["id"])
    assert parse_qs(urlsplit(page.url).query)["scope"] == ["organization"]
    assert page.reload().ok
    expect(scope).to_have_value("organization")
    expect(visible_cards).to_have_count(1)
    scope.select_option("all")
    expect(visible_cards).to_have_count(len(nodes))

    first = page.get_by_role("combobox", name="First decision")
    second = page.get_by_role("combobox", name="Second decision")
    first.select_option(inherited["id"])
    second.select_option(local["id"])
    comparison = page.get_by_role("table", name="Projected decision comparison")
    expect(comparison.get_by_role("link", name=inherited["title"])).to_be_visible()
    expect(comparison.get_by_role("link", name=local["title"])).to_be_visible()
    page.get_by_role("button", name="Swap", exact=True).click()
    assert page.reload().ok
    expect(first).to_have_value(local["id"])
    expect(second).to_have_value(inherited["id"])
    expect(comparison).to_be_visible()


def inspect_preview(portal, chromium, axe_script):
    from playwright.sync_api import expect, sync_playwright

    expected = json.loads((FIXTURES / "expected-relationships.json").read_bytes())
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(QuietHandler, directory=portal)
    )
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    audits = []
    unexpected = []

    def route_request(route):
        address = urlsplit(route.request.url)
        if f"{address.scheme}://{address.netloc}" == origin:
            route.continue_()
        else:
            unexpected.append(address.hostname)
            route.abort()

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=chromium)
            for width in (1440, 390, 320):
                page = browser.new_page(
                    viewport={"width": width, "height": 900}, reduced_motion="reduce"
                )
                page.route("http*://**/*", route_request)
                assert page.goto(origin + "/intelligence/decisions/").ok
                cards = page.locator("[data-decision-record]")
                expect(cards).to_have_count(len(expected["nodes"]))
                inherited_revisions = []
                for node in expected["nodes"]:
                    card = page.locator(f'[data-entity-id="{node["id"]}"]')
                    link = card.get_by_role("link", name="Open canonical ADR")
                    expect(link).to_have_attribute("href", node["source"])
                    revision = card.locator(".ri-decision__source code").inner_text()
                    if node["decision_scope"] == "organization":
                        inherited_revisions.append(
                            revision == node["represented_commit"][:12]
                        )
                    else:
                        assert revision == node["represented_commit"][:12]
                page.keyboard.press("Tab")
                expect(
                    page.get_by_role("link", name="Skip to view content")
                ).to_be_focused()
                page.keyboard.press("Enter")
                expect(page.get_by_role("main")).to_be_focused()
                superseded = page.locator(
                    '[data-decision-record][data-state="superseded"]'
                )
                lineage = superseded.get_by_role(
                    "link", name="superseded by", exact=False
                ).first
                original = urlsplit(page.url)
                target = urlsplit(urljoin(page.url, lineage.get_attribute("href")))
                assert (target.netloc, target.path) == (original.netloc, original.path)
                assert target.fragment
                lineage.focus()
                page.keyboard.press("Enter")
                expect(page).to_have_url(re.compile(f"#{re.escape(target.fragment)}$"))
                successor = page.locator(f"#{target.fragment}")
                expect(successor).to_be_visible()
                evidence = successor.locator("[data-decision-evidence]")
                if evidence.get_attribute("open") is None:
                    evidence.locator("summary").press("Enter")
                inferred_edge = next(
                    edge
                    for edge in expected["edges"]
                    if edge["assertion"] == "inferred"
                )
                artifact = next(
                    item
                    for item in expected["artifacts"]
                    if item["id"] == inferred_edge["target"]
                )
                evidence_row = evidence.locator(".ri-evidence-list > li").filter(
                    has_text=artifact["title"]
                )
                expect(evidence_row).to_be_visible()
                inferred_relationship_label_matches = (
                    evidence_row.get_by_text("Inferred", exact=True).count() == 1
                )
                assert page.evaluate(
                    "matchMedia('(prefers-reduced-motion: reduce)').matches"
                )
                page.add_script_tag(path=axe_script)
                audit = page.evaluate(
                    """async () => {
                        const { violations, incomplete } = await axe.run();
                        return {
                            violations: violations.map(rule => rule.id),
                            violation_targets: Object.fromEntries(violations.map(rule => [
                                rule.id, rule.nodes.map(node => node.target)
                            ])),
                            incomplete: incomplete.map(rule => rule.id)
                        };
                    }"""
                )
                audit["viewport"] = width
                audit["horizontal_overflow"] = page.evaluate(
                    "document.documentElement.scrollWidth - innerWidth"
                )
                audit["inherited_revision_label_matches_canonical_link"] = (
                    bool(inherited_revisions) and all(inherited_revisions)
                )
                audit["inferred_relationship_label_matches_projection"] = (
                    inferred_relationship_label_matches
                )
                inspect_controls(page, expected["nodes"], expect)
                audits.append(audit)
                page.close()

            page = browser.new_page(java_script_enabled=False)
            page.route("http*://**/*", route_request)
            page.goto(origin + "/intelligence/decisions/")
            expect(page.get_by_role("link", name="Open canonical ADR")).to_have_count(
                len(expected["nodes"])
            )
            page.emulate_media(media="print")
            expect(page.locator("[data-decision-compare]")).to_be_hidden()
            expect(page.get_by_role("link", name="Open canonical ADR").first).to_be_visible()
            page.emulate_media(media="screen")
            for route, expected_text in (
                ("empty", "No ADRs projected"),
                ("unavailable", "Observatory decision history unavailable"),
            ):
                page.goto(f"{origin}/{route}/decisions/")
                expect(
                    page.get_by_text(expected_text, exact=True).first
                ).to_be_visible()
            for state in ("stale", "partial"):
                page.goto(f"{origin}/{state}/decisions/")
                expect(
                    page.locator(f'[aria-label="Evidence freshness: {state.title()}"]')
                ).to_be_visible()
            browser.close()
    finally:
        server.shutdown()
        worker.join()
        server.server_close()
    assert not unexpected, "Unexpected browser network destination"
    return audits


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--owner-sources", type=Path, required=True)
    parser.add_argument("--chromium", required=True)
    parser.add_argument("--axe-script", type=Path, required=True)
    parser.add_argument(
        "--output-directory", type=Path,
        help="Retain the synthetic static preview in a new directory",
    )
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    output = args.output_directory.absolute() if args.output_directory else None
    if output is not None and (
        not output.parent.is_dir()
        or output.exists()
        or any(path.is_symlink() for path in (output, *output.parents))
    ):
        parser.error("Choose a new preview directory under an existing directory without symlinks")
    with TemporaryDirectory(prefix="mindgarden-decisions-preview-") as workspace:
        portal = Path(workspace)
        proof, preview = build_preview(args.owner_sources.absolute(), portal)
        if output is not None:
            shutil.copytree(portal / "intelligence", output)
            assert file_hashes(output) == preview
        audits = inspect_preview(portal, args.chromium, args.axe_script.absolute())
    revision = all(audit["inherited_revision_label_matches_canonical_link"] for audit in audits)
    assertion = all(audit["inferred_relationship_label_matches_projection"] for audit in audits)
    print(
        json.dumps(
            {
                "browser_audits": audits,
                "decision_page_sha256": preview["decisions/index.html"],
                "identical_rebuild_files": len(preview),
                "inherited_revision_label_matches_canonical_link": revision,
                "inferred_relationship_label_matches_projection": assertion,
                "owner_revisions": proof["owner_revisions"],
                "preview_retained": output is not None,
                "unchanged_sibling_routes": ["/decisions/", "/garden/", "/history/"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return int(
        not (revision and assertion)
        or any(
            audit["violations"] or audit["horizontal_overflow"] > 0 for audit in audits
        )
    )


if __name__ == "__main__":
    sys.exit(main())
