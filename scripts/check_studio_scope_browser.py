"""Verify cached Studio views and local exports after authority changes in Chromium."""

from argparse import ArgumentParser
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mindgarden.domain.contracts import canonical_json, read_object  # noqa: E402
from mindgarden.interfaces.local_web import make_server  # noqa: E402
from mindgarden.interfaces.visit_demo import prepare_demo  # noqa: E402


CAREER_NOTE = "Fictional career and accessibility learning"
CLIPBOARD_SENTINEL = "fictional-previous-clipboard"
NEXT_ACTION = "Return to the fictional keyboard test."


def check_scope(browser, workspace, status, *, next_action=False):
    from playwright.sync_api import expect

    models = status == "SESSION_EXPIRED"
    config, scope = prepare_demo(workspace, assistant=models)
    with make_server(config, scope, demo=True, interface="studio", assistant="providers" if models else "off") as server:
        now = [datetime.now(timezone.utc)]
        server.context.clock = lambda: now[0]
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.025}, daemon=True)
        worker.start()
        try:
            page = browser.new_page(reduced_motion="reduce", accept_downloads=True)
            if status != "SESSION_REVOKED":
                page.clock.install(time=datetime.now(timezone.utc))
            external = []

            def rejected_session(response):
                return response.url == server.origin + "/api/session" and response.status == 403

            def pause_polling():
                at = datetime.fromtimestamp(page.evaluate("Date.now()") / 1000, timezone.utc)
                page.clock.pause_at(at + timedelta(milliseconds=250))

            def local_only(route):
                if urlsplit(route.request.url).netloc != server.authority:
                    external.append(route.request.resource_type)
                    route.abort()
                else:
                    route.continue_()

            page.route("http*://**/*", local_only)
            page.goto(server.url)
            nav = page.get_by_role("navigation", name="Garden", exact=True)
            main = page.get_by_role("main")
            expect(main.get_by_text("Visible notes", exact=True)).to_be_visible()
            session = read_object(scope)

            if next_action:
                action = main.get_by_role("region", name="Next action", exact=True)
                action.get_by_role("button", name="Set next action", exact=True).click()
                action.get_by_label("Action", exact=True).fill(NEXT_ACTION)
                action.get_by_label("Related note", exact=True).select_option(label=CAREER_NOTE)
                action.get_by_role("button", name="Save next action", exact=True).click()
                expect(action.get_by_text(NEXT_ACTION, exact=True)).to_be_visible()
                with page.expect_response(rejected_session, timeout=15_000) as denied:
                    config.write_bytes(canonical_json({**read_object(config), "revoked_sessions": [session["id"]]}))
                expect(main.get_by_text(NEXT_ACTION, exact=True)).to_have_count(0)
                expect(action).to_have_count(0)
                assert NEXT_ACTION not in page.evaluate("JSON.stringify([localStorage, sessionStorage])")
            elif status == "SESSION_REVOKED":
                nav.get_by_role("button", name="Library", exact=True).click()
                main.get_by_role("button", name=CAREER_NOTE, exact=True).click()
                citation = main.locator(".fv-citation").first
                source_id = citation.locator(".fv-citation-name").inner_text()
                citation.get_by_text("Revision and checksum", exact=True).click()
                excerpt_digest = citation.locator("dd code").last.inner_text()
                assert len(excerpt_digest) == 64 and set(excerpt_digest) <= set("0123456789abcdef")
                main.get_by_role("button", name="Open source excerpt", exact=False).first.click()
                expect(main.get_by_text("Exact source excerpt", exact=True)).to_be_visible()
                expect(main.locator("blockquote")).to_contain_text("keyboard")
                with page.expect_response(rejected_session, timeout=15_000) as denied:
                    config.write_bytes(canonical_json({**read_object(config), "revoked_sessions": [session["id"]]}))
                expect(main.get_by_text("Exact source excerpt", exact=True)).to_have_count(0)
                expect(main.get_by_text(CAREER_NOTE, exact=True)).to_have_count(0)
                expect(main.get_by_text(source_id, exact=True)).to_have_count(0)
                expect(main.get_by_text(excerpt_digest, exact=True)).to_have_count(0)
                expect(main.locator("blockquote")).to_have_count(0)
            elif status == "SESSION_STALE":
                nav.get_by_role("button", name="Context packs", exact=True).click()
                main.get_by_role("searchbox", name="Topic or keywords").fill("accessibility")
                with page.expect_response("**/api/context?*") as preview:
                    main.get_by_role("button", name="Build context pack").click()
                expect(main.get_by_role("heading", name="Included notes")).to_be_visible()
                expect(main.get_by_text(CAREER_NOTE, exact=True)).to_be_visible()
                download = main.get_by_role("button", name="Download JSON")
                expect(download).to_be_enabled()
                with page.expect_download() as allowed:
                    download.click()
                assert Path(allowed.value.path()).read_bytes() == preview.value.body()
                downloads = []
                page.on("download", lambda event: downloads.append(event))
                # Pause the periodic browser check so only the click can discover stale authority.
                pause_polling()
                scope.write_bytes(canonical_json({**session, "budgets": {
                    **session["budgets"], "max_results": session["budgets"]["max_results"] - 1,
                }}))
                with page.expect_response(rejected_session, timeout=15_000) as denied:
                    download.evaluate("(button) => button.click()")
                expect(main.get_by_text(CAREER_NOTE, exact=True)).to_have_count(0)
                assert downloads == [], "Studio downloaded stale context bytes"
            else:
                expect(main.get_by_text("Fictional example · 8 reviewed citations", exact=True)).to_be_visible()
                page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=server.origin)
                nav.get_by_role("button", name="Diagnostics", exact=True).click()
                copy = main.get_by_role("button", name="Copy visible events")
                expect(copy).to_be_enabled()
                expect(main.get_by_text("SOURCES_OK", exact=True).first).to_be_visible()
                copy.click()
                expect(main.get_by_text("Visible diagnostics copied.", exact=True)).to_be_visible()
                assert "SOURCES_OK" in page.evaluate("navigator.clipboard.readText()")
                page.evaluate("(text) => navigator.clipboard.writeText(text)", CLIPBOARD_SENTINEL)
                # A stopped browser timer leaves diagnostics displayed until the copy recheck.
                pause_polling()
                now[0] = datetime.fromisoformat(session["expires_at"].replace("Z", "+00:00"))
                with page.expect_response(rejected_session, timeout=15_000) as denied:
                    copy.evaluate("(button) => button.click()")
                expect(main.get_by_text("SOURCES_OK", exact=True)).to_have_count(0)
                assert page.evaluate("navigator.clipboard.readText()") == CLIPBOARD_SENTINEL

            result = denied.value
            assert result.header_value("cache-control") == "no-store"
            diagnostic = result.json()
            assert diagnostic["error"]["code"] == status, diagnostic
            assert set(diagnostic) == {"error"} and set(diagnostic["error"]) == {"code", "message"}
            assert CAREER_NOTE not in result.text() and str(workspace) not in result.text()
            if next_action:
                assert NEXT_ACTION not in result.text()
            elif status == "SESSION_REVOKED":
                assert source_id not in result.text() and excerpt_digest not in result.text()
            expect(main.get_by_role("heading", name="Open your garden", level=1)).to_be_visible()
            expect(main.get_by_role("alert")).to_contain_text("Restart Mindgarden")
            assert not external, external
            page.close()
        finally:
            server.shutdown()
            worker.join(timeout=5)


def main():
    from playwright.sync_api import expect, sync_playwright

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Path to an optional local Chromium binary")
    args = parser.parse_args()
    expect.set_options(timeout=15_000)
    with TemporaryDirectory(prefix="mindgarden-studio-scope-") as workspace, sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium, args=["--disable-webgl"])
        try:
            for status in ("SESSION_REVOKED", "SESSION_STALE", "SESSION_EXPIRED"):
                check_scope(browser, Path(workspace) / status.lower(), status)
            check_scope(browser, Path(workspace) / "revoked-action", "SESSION_REVOKED", next_action=True)
        finally:
            browser.close()
    print("Studio scope qualification passed for revoked excerpts and next actions, stale context downloads, and expired diagnostics copies.")


if __name__ == "__main__":
    main()
