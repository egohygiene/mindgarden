"""Exercise Studio's fictional assistant and cited booklet in Chromium."""

from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CAREER = "Fictional career and accessibility learning"
DISPUTE = "Fictional client conversation and disputed date"
DENIED_ID = "chat-unreviewed-canary"
DENIED_TEXT = "fictionalprivatecanaryonly"
QUESTION = "What accessibility experiment is proposed?"
RELOAD_QUESTION = "What accessibility experiment matches fictionaltabonlymarker?"


def seed_denied_note(workspace):
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
    from mindgarden.interfaces.visit_demo import prepare_demo
    from tests.support_v1 import add_knowledge

    bindings, _ = prepare_demo(Path(workspace), assistant=True)
    add_knowledge(bindings.parent / "garden", DENIED_ID, body=DENIED_TEXT, reviewed=False)


def check_clicked_citation(page, button, expected, expect):
    with page.expect_response("**/api/evidence?*") as reopened:
        button.click()
    exact = reopened.value.json()
    assert {key: exact[key] for key in expected} == expected
    assert sha256(exact["text"].encode("utf8")).hexdigest() == expected["content_sha256"]
    expect(page.get_by_text("Exact source excerpt", exact=True)).to_have_count(1)
    expect(page.get_by_role("blockquote")).to_contain_text(exact["text"].strip())
    expect(page.get_by_role("button", name="Hide source excerpt", exact=False)).to_be_focused()
    return parse_qs(urlsplit(reopened.value.url).query)["citation"]


def check_chat_gaps(page, nav, question, expect, access):
    def preview(prompt):
        question.fill(prompt)
        with page.expect_response("**/api/assistant/preview") as response:
            page.get_by_role("button", name="Preview context").click()
        return response.value.json()

    nav.get_by_role("button", name="Connections", exact=True).click()
    page.get_by_role("region", name="Visible notes").get_by_role("button", name=f"Focus {DISPUTE}").click()
    page.get_by_role("region", name=DISPUTE).get_by_role("button", name="Open note", exact=True).click()
    page.get_by_role("button", name="Ask about this note").click()
    expect(page.get_by_role("combobox", name="Scope")).to_have_value("synthetic-garden/mock-conversation")
    [disputed] = preview("What deadline did the client agree to?")["records"]
    assert disputed["reference"]["id"] == "mock-conversation"
    context = page.get_by_role("region", name="Context preview")
    context.get_by_text(DISPUTE, exact=True).click()
    for date in ("2026-05-15", "2026-05-22", "conflicting dates"):
        expect(context.get_by_text(date, exact=False)).to_be_visible()
    expect(context).not_to_contain_text("publish every private file")

    page.get_by_role("button", name="Run fictional assistant").click()
    cited = page.get_by_role("button", name="Open cited source", exact=True)
    expect(cited).to_have_count(2)
    assert check_clicked_citation(page, cited.last, disputed["sources"][1], expect) == ["1"]
    expect(page.get_by_role("button", name="Open source excerpt", exact=False)).to_have_count(1)
    page.get_by_role("button", name="Back to chat").click()
    expect(cited.last).to_be_enabled()

    def change_revision(route):
        response = route.fetch()
        body = response.json()
        body["note"]["reference"]["revision"] = "sha256:" + "2" * 64
        route.fulfill(response=response, json=body)

    evidence_requests = []
    def record_evidence(request):
        if urlsplit(request.url).path == "/api/evidence":
            evidence_requests.append(request.url)

    page.on("request", record_evidence)
    page.route("**/api/note?*", change_revision, times=1)
    cited.last.click()
    expect(page.get_by_role("alert")).to_have_text("The cited source is unavailable in the active visit.")
    expect(page.get_by_text("Exact source excerpt", exact=True)).to_have_count(0)
    assert not evidence_requests
    page.remove_listener("request", record_evidence)
    page.get_by_role("button", name="Back to chat").click()

    scope_options = page.get_by_role("combobox", name="Scope").get_by_role("option")
    assert f"synthetic-garden/{DENIED_ID}" not in scope_options.evaluate_all("options => options.map(option => option.value)")
    expect(scope_options.filter(has_text="Synthetic prompt bank entry")).to_have_count(0)
    denied, missing = page.evaluate("""async ({ access, denied }) => {
      return Promise.all([denied, 'missing'].map(async (id) => {
        const reply = await fetch('/api/assistant/preview', {
          method: 'POST', headers: { Authorization: `Bearer ${access}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({ question: 'Is this reviewed?', lens: 'garden', focus: `synthetic-garden/${id}` }),
        });
        return [reply.status, await reply.json()];
      }));
    }""", {"access": access, "denied": DENIED_ID})
    assert denied == missing and denied[0] == 404 and denied[1]["error"]["code"] == "ASSISTANT_FOCUS"
    assert all(canary not in json.dumps(denied) for canary in (DENIED_ID, DENIED_TEXT))
    page.get_by_role("combobox", name="Scope").select_option("")
    denied_query = preview(DENIED_TEXT)
    empty = preview("qzxqzxqzx")
    assert empty["records"] == []
    assert {key: value for key, value in denied_query.items() if key != "preview_sha256"} == {
        key: value for key, value in empty.items() if key != "preview_sha256"
    }
    expect(context.get_by_text("No reviewed evidence matched.", exact=False)).to_be_visible()
    page.get_by_role("button", name="Run fictional assistant").click()
    answer = page.get_by_role("region", name="Assistant response")
    expect(answer.get_by_text("No reviewed evidence matched this question in the selected view.")).to_be_visible()
    expect(answer.get_by_role("button", name="Open cited source", exact=False)).to_have_count(0)

    usable = preview("accessibility")
    expected = next(item for item in usable["records"] if item["reference"]["id"] == "mock-career")
    page.route("**/api/assistant/run", lambda route: route.fulfill(status=503, json={
        "error": {"code": "ASSISTANT_UNAVAILABLE", "message": "Fictional unavailable response"},
    }), times=1)
    page.get_by_role("button", name="Run fictional assistant").click()
    expect(page.get_by_role("alert")).to_have_text("The fictional assistant is unavailable in this session.")
    expect(answer).to_have_count(0)
    page.get_by_role("button", name="Open context packs", exact=True).click()
    context_query = page.get_by_role("searchbox", name="Topic or keywords")
    expect(context_query).to_have_value("")
    context_query.fill("accessibility")
    with page.expect_response("**/api/context?*") as context_pack:
        page.get_by_role("button", name="Build context pack").click()
    expect(page.get_by_role("button", name=CAREER, exact=True)).to_be_visible()
    pack = context_pack.value.json()
    [represented] = [item for item in pack["included"] if item["reference"]["id"] == "mock-career"]
    assert represented["reference"] == expected["reference"] and represented["sources"] == expected["sources"]
    assert len(context_pack.value.body()) <= pack["budget"]["max_bytes"]


def check_tab_only_history(page, nav, expect):
    nav.get_by_role("button", name="Chat", exact=True).click()
    expect(page.get_by_text("Fictional local provider · Codex disconnected", exact=True)).to_be_visible()
    question = page.get_by_role("textbox", name="Question")
    answer = page.get_by_role("region", name="Assistant response")
    run = page.get_by_role("button", name="Run fictional assistant", exact=True)
    question.fill(RELOAD_QUESTION)
    with page.expect_response("**/api/assistant/preview") as response:
        page.get_by_role("button", name="Preview context", exact=True).click()
    reviewed = response.value.json()
    run.click()
    expect(answer).to_contain_text(RELOAD_QUESTION)
    expect(page.get_by_role("button", name="Open cited source", exact=True).first).to_be_enabled()
    for value in (RELOAD_QUESTION, "fictionaltabonlymarker", reviewed["preview_sha256"]):
        assert value not in page.url
        assert value not in page.evaluate("JSON.stringify([localStorage, sessionStorage])")

    page.reload()
    nav.get_by_role("button", name="Chat", exact=True).click()
    expect(page.get_by_text("Fictional local provider · Codex disconnected", exact=True)).to_be_visible()
    expect(question).to_have_value("")
    expect(answer).to_have_count(0)
    expect(run).to_have_count(0)
    expect(page.get_by_role("button", name="Open cited source", exact=True)).to_have_count(0)
    expect(page.get_by_role("button", name="Preview context", exact=True)).to_be_disabled()


def check_studio(url, chromium, axe, artifacts):
    from playwright.sync_api import expect, sync_playwright

    expect.set_options(timeout=20_000)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chromium)
        for width in (1440, 390):
            page = browser.new_page(
                viewport={"width": width, "height": 950},
                reduced_motion="reduce" if width < 760 else "no-preference",
            )
            failures = []

            def route_local(route):
                if urlsplit(route.request.url).netloc == urlsplit(url).netloc:
                    route.continue_()
                else:
                    failures.append("Unexpected remote request")
                    route.abort()

            def audit():
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if axe:
                    expect(page.locator("#main > div")).to_have_css("opacity", "1")
                    page.evaluate(axe)
                    issues = page.evaluate("async () => (await axe.run()).violations")
                    assert not issues, [issue["id"] for issue in issues]

            def save(name):
                if artifacts and width == 1440:
                    page.screenshot(path=artifacts / f"{name}.png", full_page=True, animations="disabled")

            page.on("pageerror", lambda error: failures.append(str(error)))
            page.route("http*://**/*", route_local)
            page.set_default_timeout(45_000)
            page.goto(url)
            main = page.get_by_role("main")
            expect(main.get_by_role("heading", name="Willow Garden", level=1)).to_be_visible()
            action = main.get_by_role("region", name="Next action", exact=True)
            action.get_by_role("button", name="Set next action", exact=True).click()
            related = action.get_by_label("Related note", exact=True)
            expect(related).to_be_visible()
            assert DENIED_ID not in related.inner_html()
            action.get_by_role("button", name="Cancel", exact=True).click()
            main.get_by_role("button", name="Open booklet", exact=True).click()
            expect(main.get_by_role("heading", name="Consultation booklet", level=1)).to_be_visible()
            expect(main.get_by_role("button", name="Preview booklet", exact=True)).to_be_disabled()
            nav = page.get_by_role("navigation", name="Garden", exact=True)
            nav.get_by_role("button", name="Connections", exact=True).click()
            page.get_by_role("region", name="Visible notes").get_by_role("button", name=f"Focus {CAREER}").click()
            page.get_by_role("region", name=CAREER).get_by_role("button", name="Open note", exact=True).click()
            expect(page.get_by_role("heading", name=CAREER, level=1)).to_be_visible()
            page.get_by_role("button", name="Ask about this note").click()
            expect(page.get_by_role("combobox", name="Scope")).to_have_value("synthetic-garden/mock-career")
            question = page.get_by_role("textbox", name="Question")
            question.fill(QUESTION)
            with page.expect_response("**/api/assistant/preview") as preview:
                page.get_by_role("button", name="Preview context").click()
            approved = preview.value.json()
            assert approved["provider"] == "fixture"
            assert len(approved["records"]) == 1
            assert "keyboard" in approved["records"][0]["content"]
            assert approved["records"][0]["sources"]
            assert "accessibility" not in page.url and "access=" not in page.url
            audit()

            page.get_by_role("button", name="Run fictional assistant").click()
            page.get_by_role("button", name="Cancel response").click()
            expect(page.get_by_text("Response canceled.", exact=True)).to_be_visible()
            expect(page.get_by_role("region", name="Assistant response")).to_have_count(0)
            with page.expect_response("**/api/assistant/run") as run:
                page.get_by_role("button", name="Run fictional assistant").click()
            assert run.value.request.post_data_json == {
                "question": QUESTION,
                "lens": "garden",
                "focus": "synthetic-garden/mock-career",
                "preview_sha256": approved["preview_sha256"],
            }
            citation = page.get_by_role("button", name="Open cited source", exact=True)
            expect(citation).to_be_enabled()
            assert run.value.headers["content-type"].startswith("application/x-ndjson")
            audit()
            save("studio-assistant")
            [expected] = approved["records"][0]["sources"]
            assert check_clicked_citation(page, citation, expected, expect) == ["0"]
            expect(page.get_by_role("heading", name=CAREER, level=1)).to_be_visible()

            page.get_by_role("button", name="Back to chat", exact=True).click()
            expect(citation).to_be_visible()
            answer = page.get_by_role("region", name="Assistant response")
            expect(answer).to_contain_text(QUESTION)
            page.get_by_role("combobox", name="Lens").select_option("finance")
            expect(answer).to_have_count(0)
            expect(citation).to_have_count(0)
            expect(page.get_by_role("button", name="Run fictional assistant", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="Preview context")).to_be_disabled()
            page.get_by_role("combobox", name="Scope").select_option("")
            question.fill("What do the spending notes say about my monthly finances and booklet?")
            with page.expect_response("**/api/assistant/preview") as preview:
                page.get_by_role("button", name="Preview context").click()
            finance_context = preview.value.json()
            assert finance_context["lens"] == "finance"
            assert finance_context["records"] and all(record["sources"] for record in finance_context["records"])
            assert all(record["title"] != CAREER for record in finance_context["records"])
            question.fill("Make me a simple booklet for last month.")
            with page.expect_response("**/api/assistant/preview"):
                page.get_by_role("button", name="Preview context").click()
            page.get_by_role("button", name="Run fictional assistant").click()
            page.get_by_role("button", name="Open consultation booklet", exact=True).click()
            expect(page.get_by_role("button", name="Preview booklet")).to_be_disabled()
            expect(page.get_by_text("account-a, account-b, missing-account", exact=False)).to_be_visible()
            page.get_by_role("checkbox", name="Confirm month, timezone and accounts").check()
            with page.expect_response("**/api/booklet/preview") as preview:
                page.get_by_role("button", name="Preview booklet").click()
            reviewed = preview.value.json()
            assert reviewed["month"] == "2026-01" and reviewed["timezone"] == "UTC"
            assert reviewed["accounts"] == ["account-a", "account-b", "missing-account"]
            assert re.fullmatch("[0-9a-f]{64}", reviewed["plan_sha256"])
            assert reviewed["totals"][0]["net_movement"] == "2259.76"
            assert len(reviewed["evidence"]) == 8
            expect(page.get_by_role("heading", name="Open questions")).to_be_visible()
            for question_text in reviewed["questions"]:
                expect(page.get_by_text(question_text, exact=True)).to_be_visible()
            page.get_by_text("8 selected transactions", exact=True).click()
            transactions = page.get_by_role("list", name="Selected transactions").get_by_role("listitem")
            expect(transactions).to_have_count(len(reviewed["transactions"]))
            for row, transaction in zip(transactions.all(), reviewed["transactions"]):
                expect(row).to_contain_text(transaction["date"])
                expect(row).to_contain_text(transaction["amount"] + " " + transaction["currency"])
                expect(row).to_contain_text(transaction["citation"])
            expect(page.get_by_role("button", name="Download PDF")).to_be_disabled()
            audit()
            page.get_by_role("button", name="Approve preview for download").click()
            with page.expect_download() as downloaded_pdf:
                page.get_by_role("button", name="Download PDF").click()
            payload = Path(downloaded_pdf.value.path()).read_bytes()
            assert payload.startswith(b"%PDF-") and payload.rstrip().endswith(b"%%EOF")
            with page.expect_download() as downloaded_evidence:
                page.get_by_role("button", name="Download evidence").click()
            evidence = Path(downloaded_evidence.value.path()).read_bytes()
            manifest = json.loads(evidence)
            assert manifest["pdf_sha256"] == sha256(payload).hexdigest()
            assert manifest["evidence"] == reviewed["evidence"]
            audit()
            save("studio-booklet")
            if artifacts and width == 1440:
                (artifacts / "fictional-monthly-booklet.pdf").write_bytes(payload)
                (artifacts / "fictional-booklet-evidence.json").write_bytes(evidence)
            if width == 390:
                with page.expect_response("**/api/booklet/correction", timeout=90_000) as correction:
                    page.get_by_role("button", name="Open fictional correction").click()
                corrected = correction.value.json()
                assert corrected["supersedes_plan_sha256"] == reviewed["plan_sha256"]
                assert {row["currency"]: row["net_movement"] for row in corrected["totals"]} == {
                    "EUR": "79.50", "USD": "2159.76",
                }
                expect(page.get_by_text("The original edition is superseded.", exact=False)).to_be_visible()
                expect(page.get_by_role("button", name="Download PDF")).to_be_disabled()
                page.get_by_role("button", name="Approve preview for download").click()
                with page.expect_download() as corrected_download:
                    page.get_by_role("button", name="Download PDF").click()
                updated_path = Path(corrected_download.value.path())
                updated_bytes = updated_path.read_bytes()
                assert corrected_download.value.suggested_filename == "mindgarden-booklet-2026-01-corrected.pdf"
                assert sha256(updated_bytes).hexdigest() == corrected["pdf_sha256"]
                assert Path(downloaded_pdf.value.path()).read_bytes() == payload
                with page.expect_download() as corrected_evidence:
                    page.get_by_role("button", name="Download evidence").click()
                corrected_manifest = Path(corrected_evidence.value.path()).read_bytes()
                assert json.loads(corrected_manifest)["evidence"] == corrected["evidence"]
                audit()
                if artifacts:
                    (artifacts / "fictional-corrected-booklet.pdf").write_bytes(updated_bytes)
                    (artifacts / "fictional-corrected-booklet-evidence.json").write_bytes(corrected_manifest)
            check_chat_gaps(page, nav, question, expect, urlsplit(url).fragment.removeprefix("access="))
            check_tab_only_history(page, nav, expect)
            audit()
            assert not failures, failures
            page.close()
        browser.close()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Path to a local Chromium binary")
    parser.add_argument("--axe", type=Path, help="Path to a local axe-core bundle")
    parser.add_argument("--artifacts", type=Path, help="Optional directory for fictional outputs")
    args = parser.parse_args()
    if args.artifacts:
        args.artifacts.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="mindgarden-assistant-proof-") as workspace:
        seed_denied_note(workspace)
        with subprocess.Popen(
            [sys.executable, "-m", "mindgarden", "visit", "--interface", "studio",
             "--demo", "--assistant", "fixture", "--workspace", workspace],
            cwd=ROOT,
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
            stdout=subprocess.PIPE,
            text=True,
        ) as server:
            try:
                url = server.stdout.readline().strip()
                assert urlsplit(url).hostname == "127.0.0.1", "Studio did not print a loopback launch link"
                check_studio(url, args.chromium, args.axe.read_text() if args.axe else None, args.artifacts)
            finally:
                if server.poll() is None:
                    server.send_signal(signal.SIGINT)
            assert server.wait(timeout=10) == 0
    print(
        "Fictional graph-to-chat, evidence, private tab history, context fallback, "
        "and booklet passed at 1440 and 390 pixels."
    )


if __name__ == "__main__":
    main()
