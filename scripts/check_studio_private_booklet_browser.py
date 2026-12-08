"""Verify a reviewed local booklet in Studio using a synthetic ledger."""

from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from select import select
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
TIMEZONE = "America/New_York"
SELECTION = {
    "month": "2026-01",
    "timezone": TIMEZONE,
    "accounts": ["account-a", "account-b", "missing-account"],
}
EXPECTED_USD = {
    "month": "2026-01",
    "currency": "USD",
    "net_movement": "2259.76",
    "income": "2500.00",
    "expense": "-230.25",
    "refund": "10.00",
    "transfer": "0.00",
    "uncategorized": "-19.99",
}


def build_fixture(workspace):
    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
    from tests.consultation_fixture import create_fixture

    fixture = create_fixture(workspace)
    for key in ("configuration", "session_path", "request_path"):
        fixture[key].chmod(0o600)
    return fixture


def check_booklet(url, chromium, axe, artifacts, fixture):
    from playwright.sync_api import expect, sync_playwright

    expect.set_options(timeout=30_000)
    expected_origin = urlsplit(url)
    failures = []
    downloads = []

    def only_local(route):
        address = urlsplit(route.request.url)
        if (address.scheme, address.netloc) != (
            expected_origin.scheme,
            expected_origin.netloc,
        ) or address.path.startswith(("/api/assistant", "/api/models")):
            failures.append(
                "The private booklet attempted an external or model request."
            )
            route.abort()
        else:
            route.continue_()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chromium)
        page = browser.new_page(
            viewport={"width": 1120, "height": 900},
            reduced_motion="reduce",
        )
        page.route("http*://**/*", only_local)
        page.on("pageerror", lambda error: failures.append(str(error)))
        page.on(
            "download", lambda download: downloads.append(download.suggested_filename)
        )
        page.set_default_timeout(60_000)
        with page.expect_response("**/api/garden") as response:
            page.goto(url)
        overview = response.value.json()
        assert not overview["demo"]
        assert overview["capabilities"]["booklet"]
        assert not overview["capabilities"]["assistant"]
        assert not overview["capabilities"]["models"]
        assert not overview["capabilities"]["booklet_correction"]
        navigation = page.get_by_role("navigation", name="Garden", exact=True)
        with page.expect_response("**/api/booklet/selection") as selected:
            navigation.get_by_role(
                "button", name="Consultation booklet", exact=True
            ).click()
        selection_response = selected.value
        assert selection_response.ok, selection_response.status
        selection = selection_response.json()
        assert {key: selection[key] for key in SELECTION} == SELECTION
        selection_digest = selection["selection_sha256"]
        expect(
            page.get_by_role("heading", name="Consultation booklet", exact=True)
        ).to_be_visible()
        expect(navigation.get_by_role("button", name="Chat", exact=True)).to_have_count(
            0
        )
        expect(
            navigation.get_by_role("button", name="Models", exact=True)
        ).to_have_count(0)
        assert "access=" not in page.url

        controls = page.get_by_role("region", name="Booklet controls")
        preview_button = controls.get_by_role(
            "button", name="Preview booklet", exact=True
        )
        expect(controls.get_by_text(TIMEZONE, exact=False)).to_be_visible()
        expect(
            controls.get_by_text(", ".join(SELECTION["accounts"]), exact=False)
        ).to_be_visible()
        expect(preview_button).to_be_disabled()
        controls.get_by_role(
            "checkbox", name="Confirm month, timezone and accounts"
        ).check()
        with page.expect_response("**/api/booklet/preview") as inspected:
            preview_button.click()
        response = inspected.value
        assert response.ok, response.status
        assert response.request.post_data_json == {"selection_sha256": selection_digest}
        preview = response.json()
        assert {key: preview[key] for key in SELECTION} == SELECTION
        assert preview["period"] == {"start": "2026-01-01", "end": "2026-01-31"}
        assert preview["fictional"] is False
        assert preview["selection_sha256"] == selection_digest
        assert preview["scope"] == fixture["request"]["scope"]
        assert preview["totals"] == [EXPECTED_USD]
        assert preview["evidence"] == fixture["request"]["sources"]
        assert len(preview["evidence"]) == 8
        assert len(preview["unresolved_transactions"]) == 1
        assert preview["coverage"][-1]["account"] == "missing-account"
        assert preview["coverage"][-1]["status"] == "no-supplied-transactions"
        expect(page.get_by_text("fictional", exact=False)).to_have_count(0)
        expect(
            controls.get_by_role("button", name="Open fictional correction")
        ).to_have_count(0)
        sheet = page.get_by_role("article", name="Booklet preview")
        citations = sheet.get_by_text("8 source citations", exact=True)
        citations.click()
        first_citation = preview["evidence"][0]["source"]
        expect(
            sheet.get_by_text(
                f"{first_citation['garden']}/{first_citation['id']}", exact=True
            )
        ).to_be_visible()
        open_excerpt = sheet.get_by_role("button", name="Open source excerpt E01")
        with page.expect_response("**/api/booklet/source") as opened:
            open_excerpt.click()
        source_reply = opened.value
        assert source_reply.ok, source_reply.status
        assert source_reply.request.post_data_json == {
            "selection_sha256": selection_digest,
            "plan_sha256": preview["plan_sha256"],
            "citation": 0,
        }
        excerpt = source_reply.json()
        assert excerpt["source"] == first_citation
        assert excerpt["authorization"] == "session-source-grant"
        assert (
            sha256(excerpt["text"].encode()).hexdigest()
            == preview["evidence"][0]["content_sha256"]
        )
        exact = sheet.get_by_role("blockquote")
        expect(exact).to_be_visible()
        assert exact.text_content() == excerpt["text"]
        sheet.get_by_role("button", name="Hide source excerpt E01").click()
        expect(exact).to_have_count(0)
        open_excerpt.click()
        expect(exact).to_be_visible()
        citations.click()
        expect(exact).to_have_count(0)
        citations.click()
        expect(open_excerpt).to_be_enabled()

        def alter_excerpt(route):
            current = route.fetch()
            assert current.ok, current.status
            route.fulfill(
                status=current.status,
                json={**current.json(), "text": "Unverified fixture edit"},
            )

        page.route("**/api/booklet/source", alter_excerpt, times=1)
        open_excerpt.click()
        expect(controls.get_by_role("alert")).to_be_visible()
        expect(exact).to_have_count(0)
        expect(sheet.get_by_text("Unverified fixture edit", exact=True)).to_have_count(0)
        citations.click()

        download_pdf = controls.get_by_role("button", name="Download PDF", exact=True)
        download_evidence = controls.get_by_role(
            "button", name="Download evidence", exact=True
        )
        expect(download_pdf).to_be_disabled()
        expect(download_evidence).to_be_disabled()
        controls.get_by_role("button", name="Approve preview for download").click()
        with page.expect_download() as pdf_download:
            download_pdf.click()
        with page.expect_download() as evidence_download:
            download_evidence.click()
        basename = f"mindgarden-booklet-2026-01-{preview['plan_sha256'][:16]}"
        assert pdf_download.value.suggested_filename == basename + ".pdf"
        assert evidence_download.value.suggested_filename == basename + "-evidence.json"
        pdf_path = Path(pdf_download.value.path())
        evidence_path = Path(evidence_download.value.path())
        pdf = pdf_path.read_bytes()
        evidence = evidence_path.read_bytes()
        manifest = json.loads(evidence)
        assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF")
        assert manifest["plan_sha256"] == preview["plan_sha256"]
        assert (
            manifest["pdf_sha256"] == preview["pdf_sha256"] == sha256(pdf).hexdigest()
        )
        for field in (
            "scope",
            "renderer",
            "selection_sha256",
            "represented_inputs",
            "accounts",
            "timezone",
            "period",
            "evidence",
        ):
            assert manifest[field] == preview[field]
        for citation in manifest["evidence"]:
            assert citation["source"]["id"].encode() in pdf
            assert citation["source"]["revision"].encode() in pdf
            assert citation["content_sha256"].encode() in pdf
            assert citation["locator"].encode() in pdf
        assert b"Willow" not in pdf
        assert b"Net movement 2259.76" in pdf and TIMEZONE.encode() in pdf
        assert str(fixture["root"]).encode() not in pdf + evidence + response.body()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if axe:
            page.evaluate(axe)
            violations = page.evaluate("async () => (await axe.run()).violations")
            assert not violations, [issue["id"] for issue in violations]
        if artifacts:
            (artifacts / "private-synthetic-booklet.pdf").write_bytes(pdf)
            (artifacts / "private-synthetic-booklet-evidence.json").write_bytes(
                evidence
            )
            page.screenshot(
                path=artifacts / "studio-private-booklet.png", full_page=True
            )

        # An edit is stale until the operator explicitly reloads and reviews it.
        request_file = fixture["request_path"]
        changed_text = "Synthetic replacement question for the next review."
        changed = {**fixture["request"], "questions": [changed_text]}
        request_file.write_text(json.dumps(changed), encoding="utf-8")
        with page.expect_response("**/api/booklet/artifact") as rejected:
            download_pdf.click()
        error = rejected.value.json()
        assert rejected.value.status == 409
        assert rejected.value.request.post_data_json == {
            "selection_sha256": selection_digest,
            "plan_sha256": preview["plan_sha256"],
            "format": "pdf",
        }
        assert error["error"]["code"] == "BOOKLET_STALE"
        assert changed_text not in json.dumps(error)
        assert str(request_file) not in json.dumps(error)
        expect(page.get_by_role("alert")).to_be_visible()
        assert pdf_path.read_bytes() == pdf and evidence_path.read_bytes() == evidence
        assert downloads == [basename + ".pdf", basename + "-evidence.json"]

        with page.expect_response("**/api/booklet/reload") as reloaded:
            controls.get_by_role("button", name="Reload reviewed request").click()
        reload_response = reloaded.value
        assert reload_response.ok, reload_response.status
        assert reload_response.request.post_data_json == {}
        refreshed = reload_response.json()
        assert {key: refreshed[key] for key in SELECTION} == SELECTION
        assert refreshed["selection_sha256"] != selection_digest
        assert changed_text not in json.dumps(refreshed)
        confirmation = controls.get_by_role("checkbox", name="Confirm month, timezone and accounts")
        expect(confirmation).not_to_be_checked()
        expect(preview_button).to_be_disabled()
        expect(download_pdf).to_have_count(0)
        confirmation.check()
        with page.expect_response("**/api/booklet/preview") as refreshed_preview:
            preview_button.click()
        refreshed_response = refreshed_preview.value
        assert refreshed_response.ok, refreshed_response.status
        assert refreshed_response.request.post_data_json == {"selection_sha256": refreshed["selection_sha256"]}
        edition = refreshed_response.json()
        expect(sheet.get_by_text(changed_text, exact=True)).to_be_visible()
        expect(download_pdf).to_be_disabled()
        controls.get_by_role("button", name="Approve preview for download").click()
        with page.expect_download() as renewed_download:
            download_pdf.click()
        renewed = renewed_download.value
        assert renewed.suggested_filename != pdf_download.value.suggested_filename
        assert sha256(Path(renewed.path()).read_bytes()).hexdigest() == edition["pdf_sha256"]
        assert pdf_path.read_bytes() == pdf and evidence_path.read_bytes() == evidence
        assert not failures, failures
        browser.close()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Path to a local Chromium binary")
    parser.add_argument("--axe", type=Path, help="Path to a local axe-core bundle")
    parser.add_argument(
        "--artifacts", type=Path, help="Optional directory for synthetic outputs"
    )
    args = parser.parse_args()
    if args.artifacts:
        args.artifacts.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="mindgarden-private-booklet-proof-") as directory:
        workspace = Path(directory).resolve()
        fixture = build_fixture(workspace)
        home = workspace / "proof-home"
        home.mkdir(mode=0o700)
        command = [
            sys.executable,
            "-m",
            "mindgarden",
            "visit",
            "--interface",
            "studio",
            "--local-config",
            str(fixture["configuration"]),
            "--scope",
            str(fixture["session_path"]),
            "--booklet-request",
            str(fixture["request_path"]),
            "--booklet-timezone",
            TIMEZONE,
        ]
        env = {
            "PATH": os.environ.get("PATH", os.defpath),
            "HOME": str(home),
            "PYTHONPATH": str(ROOT / "src"),
        }
        with (
            TemporaryFile(mode="w+t") as diagnostics,
            subprocess.Popen(
                command,
                cwd=ROOT,
                env=env,
                stdout=subprocess.PIPE,
                stderr=diagnostics,
                text=True,
            ) as server,
        ):
            try:
                ready, _, _ = select([server.stdout], [], [], 90)
                assert ready, "Studio did not finish starting"
                url = server.stdout.readline().strip()
                if urlsplit(url).hostname != "127.0.0.1":
                    diagnostics.seek(0)
                    raise AssertionError(
                        diagnostics.read() or "Studio did not provide a loopback link"
                    )
                check_booklet(
                    url,
                    args.chromium,
                    args.axe.read_text() if args.axe else None,
                    args.artifacts,
                    fixture,
                )
            finally:
                if server.poll() is None:
                    server.send_signal(signal.SIGINT)
                    try:
                        server.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        server.kill()
            assert server.wait(timeout=10) == 0
    print(
        "Private Studio booklet preview, verified downloads, stale request rejection, and explicit reload passed."
    )


if __name__ == "__main__":
    main()
