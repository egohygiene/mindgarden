"""Follow reviewed synthetic Drive evidence through the local Studio booklet."""

from argparse import ArgumentParser
import json
import os
import select
import signal
import subprocess
import sys
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from drive_consultation_demo import captured_fixture  # noqa: E402

from mindgarden.application.sessions import bind_session_revisions  # noqa: E402
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object  # noqa: E402
from tests.mapped_drive_fixture import MappedFixtureDrive, normalization  # noqa: E402
from tests.support_v1 import add_knowledge, write_json  # noqa: E402


NOTE_ID = "synthetic-consultation-summary"
NOTE_QUERY = "consultation preparation"


def request(url, path, payload=None, *, status=200):
    headers = {"Authorization": "Bearer " + url.fragment.removeprefix("access=")}
    body = None
    if payload is not None:
        headers.update(
            {"Origin": f"http://{url.netloc}", "Content-Type": "application/json"}
        )
        body = canonical_json(payload)
    connection = HTTPConnection(url.hostname, url.port, timeout=45)
    try:
        connection.request("GET" if body is None else "POST", path, body, headers)
        response = connection.getresponse()
        content = response.read()
        assert response.status == status, (path, response.status)
        assert response.getheader("Cache-Control") == "no-store"
        return content
    finally:
        connection.close()


def check_sources_card(url, chromium, title, ordinal, excerpt):
    from playwright.sync_api import expect, sync_playwright

    requests = []

    def local_only(route):
        address = urlsplit(route.request.url)
        if address.netloc != url.netloc or address.path.startswith(
            ("/api/models", "/api/assistant")
        ):
            requests.append(address.path)
            route.abort()
        else:
            route.continue_()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=chromium, args=["--disable-webgl"]
        )
        try:
            page = browser.new_page(reduced_motion="reduce")
            page.route("http*://**/*", local_only)
            page.goto(url.geturl())
            navigation = page.get_by_role("navigation", name="Garden", exact=True)
            navigation.get_by_role("button", name="Sources", exact=True).click()
            drive = page.get_by_role("article").filter(
                has=page.get_by_role("heading", name="Google Drive", exact=True)
            )
            expect(drive.get_by_text("Captured evidence", exact=True)).to_be_visible()
            expect(
                drive.get_by_text("8 reviewed citations", exact=True)
            ).to_be_visible()

            navigation.get_by_role("button", name="Library", exact=True).click()
            page.get_by_role("main").get_by_role(
                "button", name=title, exact=True
            ).click()
            page.get_by_role("button", name="Open source excerpt", exact=False).nth(
                ordinal
            ).click()
            expect(page.get_by_text("Exact source excerpt", exact=True)).to_be_visible()
            expect(page.get_by_role("blockquote")).to_have_text(excerpt.strip())
            assert not requests, (
                "The mapped Studio visit attempted external or model requests"
            )
        finally:
            browser.close()


def check_visit(workspace, *, chromium=None):
    with patch(
        "socket.socket", side_effect=AssertionError("Unexpected network during capture")
    ):
        fixture = captured_fixture(
            workspace,
            provider=MappedFixtureDrive(),
            normalization=normalization(),
        )
    configuration, scope, reviewed = (
        fixture[key] for key in ("configuration", "session_path", "request_path")
    )
    garden, citations = fixture["garden"], fixture["request"]["sources"]
    assert len(citations) == 8
    note_fixture = add_knowledge(
        garden,
        NOTE_ID,
        "Synthetic January consultation preparation retains the coverage gaps.\n",
        sources=citations,
    )
    session = bind_session_revisions(configuration, read_object(scope))
    write_json(scope, session)
    for control in (configuration, scope, reviewed):
        control.chmod(0o600)
    originals = tuple(
        (workspace / f"capture-{edition}" / "capture.zip").read_bytes()
        for edition in (1, 2)
    )
    # The rename refresh preserves the original lineage for unchanged rows.
    refreshed = read_object(workspace / "capture-2.capture-checkpoint.json")
    assert refreshed["entries"]["file-a"]["metadata"]["version"] == "2"
    citation = citations[0]
    normalized = read_object(
        garden / ".garden/sources" / (citation["source"]["id"] + ".json")
    )
    [capture] = normalized["inputs"]
    assert capture["revision"] == "sha256:" + digest_bytes(originals[0])
    assert capture["revision"] != "sha256:" + digest_bytes(originals[1])

    command = [
        sys.executable,
        "-m",
        "mindgarden",
        "visit",
        "--interface",
        "studio",
        "--local-config",
        str(configuration),
        "--scope",
        str(scope),
        "--booklet-request",
        str(reviewed),
        "--booklet-timezone",
        "America/New_York",
    ]
    environment = {"PYTHONPATH": str(ROOT / "src"), "PATH": os.defpath}
    with subprocess.Popen(
        command, cwd=ROOT, env=environment, stdout=subprocess.PIPE, text=True
    ) as server:
        try:
            ready, _, _ = select.select([server.stdout], [], [], 60)
            assert ready, "Timed out waiting for the local Studio visit"
            url = urlsplit(server.stdout.readline().strip())
            assert (
                url.scheme == "http"
                and url.hostname == "127.0.0.1"
                and url.fragment.startswith("access=")
            )
            garden = json.loads(request(url, "/api/garden"))
            capabilities = garden["capabilities"]
            assert (
                capabilities["booklet"]
                and not capabilities["assistant"]
                and not capabilities["models"]
            )
            connectors = {
                "google_drive": {"state": "captured", "citation_count": 8},
                "local_vault": {"state": "visible-evidence", "citation_count": 8},
            }
            assert json.loads(request(url, "/api/connectors")) == connectors
            reference = note_fixture["garden"] + "/" + note_fixture["id"]
            note = json.loads(request(url, f"/api/note?ref={reference}"))["note"]
            assert note["review"]["state"] == "approved" and note["sources"] == sorted(
                citations, key=canonical_json
            )
            ordinal = note["sources"].index(citation)
            evidence_path = f"/api/evidence?ref={reference}&citation={ordinal}"
            note_excerpt = json.loads(request(url, evidence_path))
            assert {key: note_excerpt[key] for key in citation} == citation
            assert (
                digest_bytes(note_excerpt["text"].encode("utf8"))
                == citation["content_sha256"]
            )
            context_path = "/api/context?" + urlencode({"q": NOTE_QUERY})
            pack = request(url, context_path)
            assert len(pack) <= 16384
            [entry] = json.loads(pack)["included"]
            assert (
                entry["reference"] == note["reference"]
                and entry["sources"] == note["sources"]
            )

            if chromium is not None:
                check_sources_card(
                    url, chromium, note["title"], ordinal, note_excerpt["text"]
                )

            selection = json.loads(request(url, "/api/booklet/selection"))
            assert (
                selection["month"] == "2026-01"
                and selection["timezone"] == "America/New_York"
            )
            approved = {"selection_sha256": selection["selection_sha256"]}
            preview = json.loads(request(url, "/api/booklet/preview", approved))
            assert preview["totals"][0]["net_movement"] == "2259.76"
            assert preview["evidence"] == citations
            assert sorted(preview["evidence"], key=canonical_json) == entry["sources"]
            download = {**approved, "plan_sha256": preview["plan_sha256"]}
            source = json.loads(
                request(url, "/api/booklet/source", {**download, "citation": 0})
            )
            assert {key: source[key] for key in citation} == citation
            assert source["text"] == note_excerpt["text"]
            assert source["scope"] == preview["scope"]
            assert set(source) == {*citation, "text", "scope", "trust", "authorization"}
            pdf = request(url, "/api/booklet/artifact", {**download, "format": "pdf"})
            evidence = request(
                url, "/api/booklet/artifact", {**download, "format": "evidence"}
            )
            manifest = json.loads(evidence)
            assert manifest["pdf_sha256"] == digest_bytes(pdf)
            assert manifest["evidence"] == preview["evidence"]
            assert (
                str(workspace).encode() not in evidence
                and b"Net movement 2259.76" in pdf
            )
            for citation in manifest["evidence"]:
                assert citation["content_sha256"].encode() in pdf
            changed = fixture["request"]
            changed["review"]["rationale"] = (
                "Synthetic review changed after the launch."
            )
            reviewed.write_bytes(canonical_json(changed))
            stale = request(
                url, "/api/booklet/artifact", {**download, "format": "pdf"}, status=409
            )
            assert json.loads(stale)["error"]["code"] == "BOOKLET_STALE"
            stale_source = json.loads(
                request(
                    url, "/api/booklet/source", {**download, "citation": 0}, status=409
                )
            )
            assert set(stale_source) == {"error"}
            assert stale_source["error"]["code"] == "BOOKLET_STALE"
            assert json.loads(request(url, "/api/connectors")) == connectors

            write_json(
                configuration,
                {**read_object(configuration), "revoked_sessions": [session["id"]]},
            )
            for path in ("/api/connectors", evidence_path, context_path):
                denied = json.loads(request(url, path, status=403))
                assert set(denied) == {"error"}
                assert set(denied["error"]) == {"code", "message"}
                assert denied["error"]["code"] == "SESSION_REVOKED"
        finally:
            if server.poll() is None:
                server.send_signal(signal.SIGINT)
                try:
                    server.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    assert (
        tuple(
            (workspace / f"capture-{edition}" / "capture.zip").read_bytes()
            for edition in (1, 2)
        )
        == originals
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chromium", help="Also check the Sources card and excerpt in local Chromium"
    )
    arguments = parser.parse_args()
    with TemporaryDirectory(prefix="mindgarden-mapped-booklet-") as directory:
        check_visit(Path(directory).resolve(), chromium=arguments.chromium)
    print(
        "Synthetic Drive capture and refresh reached reviewed Sources, exact note and context citations, and the approved Studio PDF with AI off."
    )
