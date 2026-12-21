#!/usr/bin/env python3
"""Optional real Quartz/browser/portal proof using only synthetic public gardens."""

from argparse import ArgumentParser
from copy import deepcopy
import functools
from html.parser import HTMLParser
import http.server
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
from unittest.mock import patch
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from mindgarden.adapters.site_files import read_site
from mindgarden.application.portal import build_portal
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import build_index
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.application.site import build_site
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.site import QUARTZ_COMMIT, SITE_MARKER, verify_site
from mindgarden.domain.validation import ContractError
from tests.site_fixture import create_fixture
from tests.support_v1 import add_knowledge, add_source, reference, write_json


def fixture(root, variant):
    data = create_fixture(root, empty=variant == "empty")
    data["served_directory"] = data["export"]
    if variant in {"small", "alternate", "neutral"}:
        identity = "synthetic-source-" + "long-citation-" * 5 + "evidence"
        content = b"Synthetic long-citation source; retain exact provenance.\n"
        source = add_source(data["workspace"], content, record_id=identity)
        source["visibility"] = "public"
        write_json(data["workspace"] / ".garden/sources" / (identity + ".json"), source)
        path = data["workspace"] / ".garden/knowledge/reviewed-prompt.json"
        prompt = read_object(path)
        prompt["sources"].append(
            {
                "source": reference(
                    "repository-garden", identity, digest_bytes(content)
                ),
                "locator": "lines:1-1",
                "content_sha256": digest_bytes(content),
            }
        )
        write_json(path, prompt)
        data["evidence"] = prompt["sources"]
        session = read_object(data["session_path"])
        write_json(
            data["session_path"], bind_session_revisions(data["configuration"], session)
        )
        data["context"] = QueryContext.load(data["configuration"], data["session_path"])
        index = build_index(data["context"])
        data["profile"].update(
            source_revision=index["inputs"][0]["revision"],
            inputs=[record["reference"] for record in index["records"]],
        )
    if variant == "large":
        for index in range(202):
            record = add_knowledge(
                data["workspace"],
                f"synthetic-{index:03d}",
                body=f"Synthetic public procedure {index}: retain exact evidence.\n",
                visibility="public",
                sources=data["evidence"],
            )
            record["publication"] = "eligible"
            write_json(
                data["workspace"] / ".garden/knowledge" / (record["id"] + ".json"),
                record,
            )
        session = read_object(data["session_path"])
        session["budgets"]["max_results"] = 1000
        write_json(
            data["session_path"], bind_session_revisions(data["configuration"], session)
        )
        data["context"] = QueryContext.load(data["configuration"], data["session_path"])
        index = build_index(data["context"])
        data["profile"].update(
            source_revision=next(
                item["revision"]
                for item in index["inputs"]
                if item["garden"] == "repository-garden"
            ),
            inputs=[record["reference"] for record in index["records"]],
        )
    if variant in {"alternate", "neutral"}:
        data["export"] /= "handbook"
        data["export"].mkdir()
        data["profile"]["base_uri"] = "https://consumer.example.test/handbook/garden/"
        data["profile"]["x-site"]["title"] = "Synthetic handbook"
    if variant != "neutral":
        data["profile"]["x-site"]["theme"] = "mindgarden-v1"
    write_json(data["profile_path"], data["profile"])
    return data


class PageMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") == "canonical":
            self.canonicals.append(attributes["href"])
        if tag == "meta":
            key = attributes.get("property") or attributes.get("name")
            if key and "content" in attributes:
                self.tags[key] = attributes["content"]


def metadata_proof(files, manifest):
    base = manifest["base_uri"]
    theme = manifest["renderer"].get("theme")
    assert ("static/mindgarden/theme.css" in files) == bool(theme)
    urls = []
    for name, content in sorted(files.items()):
        if not name.endswith(".html"):
            continue
        page = PageMetadata()
        page.feed(content.decode())
        route = name.removesuffix("index.html") if name == "index.html" or name.endswith("/index.html") else name
        url = base + route
        if name == "404.html":
            assert not page.canonicals and page.tags["robots"] == "noindex"
        else:
            assert page.canonicals == [url], (name, page.canonicals)
            urls.append(url)
        assert page.tags["og:url"] == page.tags["twitter:url"] == url, name
        assert page.tags["twitter:domain"] == urlsplit(base).hostname
        assert page.tags["og:title"] == page.tags["twitter:title"]
        assert page.tags["og:description"] == page.tags["twitter:description"]
        image = page.tags["og:image"]
        assert image == page.tags["twitter:image"] and image.startswith(base)
        assert files[image.removeprefix(base)].startswith(b"\x89PNG\r\n\x1a\n")
        assert page.tags["og:image:type"] == "image/png"
        assert page.tags["og:site_name"] == manifest["renderer"]["title"]
    sitemap = ElementTree.fromstring(files["sitemap.xml"])  # noqa: S314 - freshly rendered synthetic bytes
    assert [loc.text for loc in sitemap.findall("{*}url/{*}loc")] == urls
    assert ("Sitemap: " + base + "sitemap.xml").encode() in files["robots.txt"]
    assert all(item["url"] in urls for item in manifest["routes"])
    return {"base_uri": base, "sitemap_urls": len(urls), "theme": theme,
            "canonical_and_social_metadata": "matched", "missing_page": "noindex"}


def render(data, renderer, npm_cache):
    engine = data["engine"]
    engine.parent.mkdir(parents=True)
    subprocess.run(
        [
            "git",
            "clone",
            "--quiet",
            "--shared",
            "--no-checkout",
            "--",
            str(renderer),
            str(engine),
        ],
        check=True,
    )
    subprocess.run(
        ["git", "checkout", "--quiet", "--detach", QUARTZ_COMMIT],
        cwd=engine,
        check=True,
    )
    shutil.copytree(
        npm_cache, engine.parent / "npm", ignore=shutil.ignore_patterns("_logs")
    )
    projection = build_site(
        data["context"], data["profile"], profile_path=data["profile_path"]
    )
    started = time.monotonic()
    plan = projection.plan(
        data["context"], data["export"], operation="build", engine_directory=engine
    )
    assert projection.apply(
        data["context"],
        data["export"],
        plan["plan_sha256"],
        operation="build",
        engine_directory=engine,
    )
    duration = round(time.monotonic() - started, 3)
    files = read_site(data["export"] / "garden")
    manifest = verify_site(files)
    metadata = metadata_proof(files, manifest)
    for canary in (
        "unreviewed-body-canary",
        "private-review-rationale-canary",
        "hidden-root-canary",
        str(data["workspace"]),
    ):
        assert canary.encode() not in b"".join(files.values())
    # A second real render proves declared byte determinism, not a mocked renderer.
    if len(manifest["routes"]) == 3:
        second = data["export"].parent / "render-repeat"
        second.mkdir()
        repeated = projection.plan(
            data["context"], second, operation="build", engine_directory=engine
        )
        assert projection.apply(
            data["context"],
            second,
            repeated["plan_sha256"],
            operation="build",
            engine_directory=engine,
        )
        assert read_site(second / "garden") == files
    return {
        "nodes": len(manifest["routes"]),
        "files": len(files),
        "revision": manifest["revision"],
        "manifest_sha256": digest_bytes(files[SITE_MARKER]),
        "build_seconds": duration,
        "metadata": metadata,
    }


def portal_proof(source, destination):
    shutil.copytree(ROOT / "tests/fixtures/portal-composition", destination)
    siblings = {
        path.relative_to(destination).as_posix(): path.read_bytes()
        for path in destination.rglob("*")
        if path.is_file()
    }
    files = read_site(source)
    manifest = verify_site(files)
    request = {
        "schema": "mindgarden.portal-request/v1",
        "classification": "machine-local-control",
        "publication": "never-exportable",
        "source": {
            "directory": str(source),
            "expected_revision": manifest["revision"],
            "expected_manifest_sha256": digest_bytes(files[SITE_MARKER]),
        },
        "portal": {
            "directory": str(destination),
            "base_uri": manifest["base_uri"].removesuffix("garden/"),
            "mount": "garden",
        },
    }
    composition = build_portal(request)
    plan = composition.plan()
    assert not (destination / "garden").exists()
    with patch(
        "mindgarden.application.portal.create_receipt",
        side_effect=ContractError("SYNTHETIC_INTERRUPTION: receipt unavailable"),
    ):
        try:
            composition.apply(plan["plan_sha256"])
        except ContractError:
            pass
        else:
            raise AssertionError("Interrupted publication gate was ignored")
    assert not (destination / ".mindgarden-portal.json").exists()
    try:
        composition.verify()
    except ContractError:
        pass
    else:
        raise AssertionError("Incomplete receipt was accepted")
    assert composition.apply(plan["plan_sha256"])
    assert not composition.apply(plan["plan_sha256"])
    receipt = composition.verify()
    assert read_site(destination / "garden") == files
    assert all(
        (destination / name).read_bytes() == content
        for name, content in siblings.items()
    )
    # A later damaged candidate fails while a complete prior portal is retained.
    damaged = source.parent / "damaged-site"
    shutil.copytree(source, damaged)
    (damaged / "index.html").write_bytes(b"Synthetic corrupted candidate")
    changed = deepcopy(request)
    changed["source"]["directory"] = str(damaged)
    try:
        build_portal(changed)
    except ContractError:
        pass
    else:
        raise AssertionError("Corrupted candidate was accepted")
    assert composition.verify() == receipt
    return {
        "owned_files": len(receipt["owned"]),
        "receipt_sha256": digest_bytes(canonical_json(receipt)),
        "checks": [
            "actual-renderer-manifest",
            "receipt-failure-blocks-verification",
            "retry-and-repeat",
            "siblings-preserved",
            "corrupted-candidate-denied",
            "previous-portal-retained",
        ],
        "deployment": "not-invoked",
        "relay_action": "unavailable-at-inspected-pin",
    }


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_arguments):
        pass


def note_reading_proof(page, data, base, mount, axe_script):
    """Use actual search and links; compare both note views with served evidence."""
    page.goto(base + mount, wait_until="networkidle")
    page.get_by_role("button", name="Search", exact=True).press("Enter")
    search = page.get_by_role("textbox", name="Search for something...", exact=True)
    search.fill("evidence")
    result = page.locator(
        '.results-container a.result-card[href*="notes/reviewed-prompt"]'
    )
    result.wait_for(state="visible")
    result.focus()
    page.keyboard.press("Enter")
    page.wait_for_url("**/notes/reviewed-prompt/**")
    preview = page.evaluate(
        """async path => {const r=await fetch(new Request(path)); return {ok:r.ok,path:new URL(r.url).pathname}}""",
        mount + "notes/reviewed-prompt/index?synthetic=1",
    )
    assert preview == {"ok": True, "path": mount + "notes/reviewed-prompt/"}
    index = read_object(data["export"] / "garden/index.json")
    records = {record["reference"]["id"]: record for record in index["records"]}
    observations = []
    for identity, following in (
        ("reviewed-prompt", "reviewed-reference"),
        ("reviewed-reference", "reviewed-prompt"),
    ):
        page.get_by_role("heading", name="Exact evidence", exact=True).wait_for()
        actual = [
            json.loads(text)
            for text in page.locator("article pre code").all_text_contents()
            if text.lstrip().startswith("{")
        ]
        expected = records[identity]
        for source in expected["sources"]:
            assert source in actual, (identity, source)
        assert expected["reference"] in actual
        assert expected["qualifications"] in actual
        assert page.locator('.toc-content').count() == 1
        assert page.locator('.toc-header').evaluate(
            "button => document.querySelectorAll('#' + button.getAttribute('aria-controls')).length === 1 && document.getElementById(button.getAttribute('aria-controls')).matches('.toc-content')"
        )
        assert page.locator('.toc-header .fold').evaluate(
            "icon => parseFloat(getComputedStyle(icon).transitionDuration) <= 0.00001"
        )
        text = page.locator("article").inner_text()
        assert (
            "outbound · supports"
            if identity == "reviewed-prompt"
            else "backlink · supports"
        ) in text
        for denied in (
            "unreviewed-body-canary",
            "private-review-rationale-canary",
            "hidden-root-canary",
        ):
            assert denied not in text
        page.add_script_tag(path=str(axe_script))
        audits = []
        for theme in ("light", "dark"):
            if (
                page.evaluate("document.documentElement.getAttribute('saved-theme')")
                != theme
            ):
                page.get_by_role(
                    "button",
                    name="Dark mode" if theme == "dark" else "Light mode",
                    exact=True,
                ).click()
            result = page.evaluate(
                """async () => {const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});return {version:axe.version,violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target),details:v.nodes.map(n=>n.failureSummary)})),incomplete:r.incomplete.map(v=>v.id)}}"""
            )
            assert result["version"] == "4.10.3"
            assert not result["violations"], (identity, theme, result)
            assert not result["incomplete"], (identity, theme, result)
            audits.append({"theme": theme, **result})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.evaluate('document.documentElement.style.fontSize="200%"')
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.evaluate('document.documentElement.style.fontSize=""')
        link = page.locator(f'article a[href*="{following}"]').first
        link.focus()
        assert link.evaluate("element => element === document.activeElement")
        observations.append(
            {
                "record": expected["reference"],
                "exact_citations": len(expected["sources"]),
                "keyboard_relationship_link": following,
                "reflow_200_percent": "passed",
                "axe": audits,
            }
        )
        page.keyboard.press("Enter")
        page.wait_for_url(f"**/notes/{following}/**")
    return {
        "search_to_note": "keyboard",
        "note_to_relationship_and_backlink": "keyboard",
        "provenance": "exact-served-source-and-record-revisions",
        "notes": observations,
    }


def accessible_graph_proof(page, nodes):
    graph = page.get_by_role("region", name="Interactive relationships")
    group = graph.get_by_role("group", name="Reviewed knowledge nodes and relationships")
    assert "group" in group.aria_snapshot()
    status = graph.get_by_role("status").inner_text()
    links = group.get_by_role("link").all()
    connection = page.context.new_cdp_session(page)
    try:
        ax = connection.send("Accessibility.getFullAXTree")["nodes"]
    finally:
        connection.detach()
    roles = {node.get("role", {}).get("value") for node in ax if not node["ignored"]}
    assert {"main", "region", "status", "heading"} <= roles
    if 0 < nodes <= 200:
        assert len(links) == nodes
        assert len({link.get_attribute("aria-label") for link in links}) == nodes
        assert 'link "reviewed-prompt: Synthetic prompt bank entry"' in group.aria_snapshot()
        assert any(node.get("role", {}).get("value") == "link" and
                   node.get("name", {}).get("value") == "reviewed-prompt: Synthetic prompt bank entry"
                   for node in ax if not node["ignored"])
        for button in graph.get_by_role("button").all():
            box = button.bounding_box()
            assert box["width"] >= 44 and box["height"] >= 44
        graph.get_by_role("button", name="Reset zoom").focus()
        for link in links:
            page.keyboard.press("Tab")
            assert link.evaluate("node => node === document.activeElement")
            assert link.evaluate(
                "node => getComputedStyle(node.querySelector('circle')).strokeWidth"
            ) == "4px"
    else:
        assert not links
        assert ("200-node" if nodes else "No reviewed nodes") in status
    main = page.get_by_role("main")
    alternate = main.get_by_role("heading", name="Complete relationship list")
    assert alternate.is_visible()
    if nodes:
        assert main.get_by_role("link", name="reviewed-prompt", exact=True).first.is_visible()
    if nodes > 200:
        assert main.get_by_role("link", name="synthetic-201", exact=True).is_visible()
    reduced = alternate.evaluate("el => parseFloat(getComputedStyle(el).transitionDuration)")
    assert reduced <= 0.00001
    return {"named_graph_links": len(links), "text_relationship_list": "available",
            "chromium_accessibility_tree": "landmark, status, heading and graph links checked",
            "reduced_transition_seconds": reduced, "graph_status": status}


def graph_contrast(page):
    """Check fixed SVG colors axe cannot resolve against their SVG background."""
    colors = page.locator("#mindgarden-graph svg").evaluate("""svg => ({
      background: getComputedStyle(svg).backgroundColor,
      label: getComputedStyle(svg.querySelector('text')).fill,
      node: getComputedStyle(svg.querySelector('circle')).fill,
      edge: getComputedStyle(svg.querySelector('line')).stroke,
    })""")

    def luminance(color):
        red, green, blue = (int(c) / 255 for c in re.findall(r"\d+", color))
        values = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (red, green, blue)]
        return sum(value * weight for value, weight in zip(values, (0.2126, 0.7152, 0.0722), strict=True))

    background = luminance(colors.pop("background"))
    ratios = {}
    for name, color in colors.items():
        lighter, darker = sorted((background, luminance(color)), reverse=True)
        ratio = (lighter + 0.05) / (darker + 0.05)
        assert ratio >= (4.5 if name == "label" else 3), (name, ratio)
        ratios[name] = round(ratio, 2)
    return ratios


def auxiliary_reading_proof(page, base, mount, artifacts):
    page.goto(base + mount + "notes/reviewed-prompt/")
    tag = page.get_by_role("link", name="#domain/knowledge-systems", exact=True).first
    tag.focus()
    page.keyboard.press("Enter")
    page.wait_for_url(base + mount + "tags/domain/knowledge-systems.html")
    main = page.get_by_role("main")
    assert main.get_by_role("heading", name="domain/knowledge-systems", exact=True).is_visible()
    assert main.get_by_text("2 items with this tag.", exact=True).is_visible()
    results = main.get_by_role("link", name="Synthetic prompt bank entry", exact=True)
    assert len(results.all()) == 2 and all(link.is_visible() for link in results.all())
    assert 'link "Synthetic prompt bank entry"' in main.aria_snapshot()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if artifacts:
        page.screenshot(path=str(artifacts / f"tags-{page.viewport_size['width']}.png"), full_page=True)
    results.first.focus()
    page.keyboard.press("Enter")
    page.wait_for_url(base + mount + "notes/reviewed-prompt/")
    page.goto(base + mount + "notes/")
    assert page.get_by_role("heading", name="Selected notes", exact=True).is_visible()
    missing = page.goto(base + mount + "notes/unavailable-page/")
    assert missing.status == 404
    page.goto(base + mount + "404.html")
    recovery = page.get_by_role("main").get_by_role("link", name="Return to Homepage")
    recovery.focus()
    page.keyboard.press("Enter")
    page.wait_for_url(base + mount)
    return {"keyboard_tag_to_note": "passed", "tag_result_ax": "passed",
            "missing_status": missing.status, "error_home_link": "passed"}


def browser_proof(data, axe_script, chromium, artifacts=None):
    from playwright.sync_api import sync_playwright

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0),
        functools.partial(Handler, directory=str(data["served_directory"])),
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    mount = urlsplit(data["profile"]["base_uri"]).path
    nodes = len(data["profile"]["inputs"])
    observations = []
    outside_requests = []

    def loopback(route):
        if route.request.url.startswith(base + "/"):
            route.continue_()
        else:
            outside_requests.append(route.request.url)
            route.abort()

    try:
        with sync_playwright() as engine:
            browser = engine.chromium.launch(
                executable_path=chromium,
                headless=True,
                args=["--no-sandbox", "--disable-background-networking"],
            )
            try:
                for width in (320, 1280):
                    context = browser.new_context(
                        viewport={"width": width, "height": 900},
                        reduced_motion="reduce",
                    )
                    context.route("**/*", loopback)
                    page = context.new_page()
                    started = time.monotonic()
                    page.goto(base + mount + "relationships.html")
                    page.wait_for_function(
                        "!document.querySelector('#mindgarden-graph [role=status]').textContent.startsWith('Loading')"
                    )
                    elapsed = round(time.monotonic() - started, 3)
                    assert page.locator('[role="main"]').count() == 1
                    assert (
                        page.get_by_role(
                            "heading", name="Complete relationship list", exact=True
                        ).count()
                        == 1
                    )
                    assert page.locator("#mindgarden-graph a").count() == (
                        nodes if nodes <= 200 else 0
                    )
                    assert page.locator(
                        "#mindgarden-graph button:disabled"
                    ).count() == (3 if nodes == 0 or nodes > 200 else 0)
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"
                    )
                    assert page.evaluate(
                        'matchMedia("(prefers-reduced-motion: reduce)").matches'
                    )
                    page.keyboard.press("Tab")
                    assert page.locator(".mindgarden-skip-link").evaluate(
                        "element => element === document.activeElement"
                    )
                    page.keyboard.press("Enter")
                    page.wait_for_function(
                        'document.activeElement.id === "mindgarden-main"'
                    )
                    graph_access = accessible_graph_proof(page, nodes)
                    if 0 < nodes <= 200:
                        contrast = {}
                        for theme in ("light", "dark"):
                            page.locator("html").evaluate("(node, theme) => node.setAttribute('saved-theme', theme)", theme)
                            contrast[theme] = graph_contrast(page)
                        graph_access["contrast_ratios"] = contrast
                    if artifacts:
                        page.screenshot(path=str(artifacts / f"graph-{width}.png"), full_page=nodes <= 200)
                    if 0 < nodes <= 200:
                        zoom = page.locator('[data-zoom="in"]')
                        zoom.focus()
                        before = page.locator("#mindgarden-graph svg").get_attribute(
                            "viewBox"
                        )
                        page.keyboard.press("Enter")
                        assert (
                            page.locator("#mindgarden-graph svg").get_attribute(
                                "viewBox"
                            )
                            != before
                        )
                        page.locator("#mindgarden-graph a").first.focus()
                        page.keyboard.press("Enter")
                        page.wait_for_url("**/notes/**")
                        assert (
                            page.get_by_role(
                                "heading", name="Exact evidence", exact=True
                            ).count()
                            == 1
                        )
                    page.goto(base + mount)
                    if not nodes:
                        assert page.get_by_text("No reviewed notes have been selected yet.", exact=False).is_visible()
                    page.wait_for_function(
                        """() => [...document.querySelectorAll('.explorer')].length > 0 && [...document.querySelectorAll('.explorer')].every(panel => !panel.hasAttribute('aria-expanded') && [...panel.querySelectorAll('button.explorer-toggle')].every(button => button.getAttribute('aria-expanded') === String(!panel.classList.contains('collapsed')) && document.getElementById(button.getAttribute('aria-controls')) === panel.querySelector('.explorer-content')))"""
                    )
                    page.add_script_tag(path=str(axe_script))
                    expanded_audit = None
                    if width == 320:
                        explorer = page.locator(".explorer button.mobile-explorer")
                        explorer.focus()
                        page.keyboard.press("Enter")
                        page.wait_for_function(
                            """() => document.querySelector('.explorer button.mobile-explorer').getAttribute('aria-expanded') === 'true' && !document.querySelector('.explorer').hasAttribute('aria-expanded')"""
                        )
                        expanded_audit = page.evaluate(
                            """async () => {const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});return {version:axe.version, violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>v.id)}}"""
                        )
                        assert not expanded_audit["violations"], expanded_audit
                        page.keyboard.press("Space")
                        page.wait_for_function(
                            """() => document.querySelector('.explorer button.mobile-explorer').getAttribute('aria-expanded') === 'false' && !document.documentElement.classList.contains('mobile-no-scroll')"""
                        )
                    page.get_by_role("button", name="Search", exact=True).click()
                    search = page.get_by_role(
                        "textbox", name="Search for something...", exact=True
                    )
                    search.fill("evidence")
                    assert search.evaluate(
                        "element => element === document.activeElement"
                    )
                    page.keyboard.press("Escape")
                    audits = []
                    for theme in ("light", "dark"):
                        if (
                            page.evaluate(
                                "document.documentElement.getAttribute('saved-theme')"
                            )
                            != theme
                        ):
                            page.get_by_role(
                                "button",
                                name="Dark mode" if theme == "dark" else "Light mode",
                                exact=True,
                            ).click()
                        result = page.evaluate(
                            """async () => {const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});return {version:axe.version, violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target),details:v.nodes.map(n=>n.failureSummary)})),incomplete:r.incomplete.map(v=>v.id)}}"""
                        )
                        assert result["version"] == "4.10.3"
                        assert not result["violations"], result
                        audits.append({"theme": theme, **result})
                    page.evaluate('document.documentElement.style.fontSize="200%"')
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth"
                    )
                    reading = (
                        note_reading_proof(page, data, base, mount, axe_script)
                        if nodes == 3
                        else None
                    )
                    auxiliary = auxiliary_reading_proof(page, base, mount, artifacts) if nodes == 3 else None
                    observations.append(
                        {
                            "width": width,
                            "graph_ready_seconds": elapsed,
                            "checks": "passed",
                            "axe": audits,
                            "mobile_expanded_axe": expanded_audit,
                            "explorer_controls": "native-disclosure-state-and-controlled-content",
                            "reading_journey": reading,
                            "graph_accessibility": graph_access,
                            "auxiliary_reading": auxiliary,
                        }
                    )
                    context.close()
                static = browser.new_context(java_script_enabled=False)
                static.route("**/*", loopback)
                page = static.new_page()
                page.goto(base + mount + "relationships.html")
                assert (
                    page.get_by_role(
                        "heading", name="Complete relationship list", exact=True
                    ).count()
                    == 1
                )
                assert page.locator("#mindgarden-graph button:disabled").count() == 3
                if nodes:
                    page.goto(base + mount + "notes/reviewed-prompt/")
                    assert (
                        page.get_by_role(
                            "heading", name="Exact evidence", exact=True
                        ).count()
                        == 1
                    )
                    link = page.locator('article a[href*="reviewed-reference"]').first
                    assert link.get_attribute("href").endswith(
                        "/notes/reviewed-reference/"
                    )
                    link.focus()
                    page.keyboard.press("Enter")
                    page.wait_for_url("**/notes/reviewed-reference/**")
                    assert "backlink · supports" in page.locator("article").inner_text()
                static_auxiliary = auxiliary_reading_proof(page, base, mount, None) if nodes == 3 else None
                static.close()
                failed = browser.new_context()
                failed.route("**/*", loopback)
                failed.route(
                    base + mount + "graph.json",
                    lambda route: route.fulfill(
                        status=503, body="Synthetic unavailable graph"
                    ),
                )
                page = failed.new_page()
                page.goto(base + mount + "relationships.html")
                page.wait_for_function(
                    "document.querySelector('#mindgarden-graph [role=status]').textContent.includes('unavailable')"
                )
                assert page.locator("#mindgarden-graph button:disabled").count() == 3
                failed.close()
                assert not outside_requests, outside_requests
                return {
                    "chromium": browser.version,
                    "playwright": importlib.metadata.version("playwright"),
                    "viewports": observations,
                    "javascript_disabled_list": "passed",
                    "javascript_disabled_note": "passed"
                    if nodes
                    else "not-applicable-empty-selection",
                    "unavailable_graph": "passed",
                    "browser_requests": "loopback-only; no denied requests attempted",
                    "javascript_disabled_auxiliary_reading": static_auxiliary,
                }
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument(
        "--renderer",
        type=Path,
        required=True,
        help="Prepared immutable Quartz checkout; no acquisition here",
    )
    parser.add_argument("--npm-cache", type=Path, required=True)
    parser.add_argument(
        "--axe-script",
        type=Path,
        required=True,
        help="Locally prepared axe-core 4.10.3 axe.min.js",
    )
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--artifacts", type=Path, help="Write synthetic screenshots into a new directory")
    parser.add_argument(
        "--variant",
        action="append",
        choices=("empty", "small", "large", "alternate", "neutral"),
        help="Focus selected synthetic variants; default runs all five",
    )
    args = parser.parse_args()
    workspace = args.workspace.absolute()
    if (
        any(path.is_symlink() for path in (workspace, *workspace.parents))
        or workspace.exists()
        and any(workspace.iterdir())
    ):
        parser.error("Use a new or empty ordinary synthetic workspace")
    reports = {}
    if args.artifacts:
        args.artifacts.mkdir()
    for variant in dict.fromkeys(args.variant or ("empty", "small", "large", "alternate", "neutral")):
        data = fixture(workspace / variant, variant)
        artifacts = args.artifacts / variant if args.artifacts else None
        if artifacts:
            artifacts.mkdir()
        reports[variant] = {
            "render": render(data, args.renderer.absolute(), args.npm_cache.absolute()),
            "browser": browser_proof(data, args.axe_script.absolute(), args.chromium, artifacts),
        }
        if variant == "small":
            reports[variant]["portal"] = portal_proof(
                data["export"] / "garden", workspace / "portal"
            )
    report = {
        "schema": "mindgarden.rendered-browser-portal-proof/v1",
        "status": "passed-bounded-browser-checks",
        "renderer_commit": QUARTZ_COMMIT,
        "variants": reports,
        "models": "unused",
        "google": "unused",
        "limitations": [
            "Automated rules/keyboard checks are not full WCAG or screen-reader certification",
            "Relay #40 action, host promotion and production publication remain unverified",
        ],
    }
    content = canonical_json(report)
    if args.report:
        with args.report.open("xb") as output:
            output.write(content)
    print(content.decode(), end="")


if __name__ == "__main__":
    main()
