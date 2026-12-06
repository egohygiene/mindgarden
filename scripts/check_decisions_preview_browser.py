#!/usr/bin/env python3
"""Check the pinned Relay Decisions preview beside caller-owned pages."""

from argparse import ArgumentParser
from copy import deepcopy
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urljoin, urlsplit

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
    inherited_revision_label_matches = None
    inferred_relationship_label_matches = None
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
                for node in expected["nodes"]:
                    card = page.locator(f'[data-entity-id="{node["id"]}"]')
                    link = card.get_by_role("link", name="Open canonical ADR")
                    expect(link).to_have_attribute("href", node["source"])
                    revision = card.locator(".ri-decision__source code").inner_text()
                    if node["decision_scope"] == "organization":
                        inherited_revision_label_matches = (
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
                    "async () => { const { violations, incomplete } = await axe.run(); return {violations: violations.map(x => x.id), incomplete: incomplete.map(x => x.id)}; }"
                )
                audit["viewport"] = width
                audit["horizontal_overflow"] = page.evaluate(
                    "document.documentElement.scrollWidth - innerWidth"
                )
                audits.append(audit)
                page.close()

            page = browser.new_page(java_script_enabled=False)
            page.route("http*://**/*", route_request)
            page.goto(origin + "/intelligence/decisions/")
            expect(page.get_by_role("link", name="Open canonical ADR")).to_have_count(
                len(expected["nodes"])
            )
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
    return audits, inherited_revision_label_matches, inferred_relationship_label_matches


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--owner-sources", type=Path, required=True)
    parser.add_argument("--chromium", required=True)
    parser.add_argument("--axe-script", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    with TemporaryDirectory(prefix="mindgarden-decisions-preview-") as workspace:
        portal = Path(workspace)
        proof, preview = build_preview(args.owner_sources.absolute(), portal)
        audits, revision, assertion = inspect_preview(
            portal, args.chromium, args.axe_script.absolute()
        )
    print(
        json.dumps(
            {
                "browser_audits": audits,
                "decision_page_sha256": preview["decisions/index.html"],
                "identical_rebuild_files": len(preview),
                "inherited_revision_label_matches_canonical_link": revision,
                "inferred_relationship_label_matches_projection": assertion,
                "owner_revisions": proof["owner_revisions"],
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
