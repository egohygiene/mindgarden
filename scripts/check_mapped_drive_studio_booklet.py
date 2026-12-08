"""Verify a synthetic mapped Drive capture through the local Studio booklet API."""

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
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from drive_consultation_demo import captured_fixture  # noqa: E402

from mindgarden.domain.contracts import canonical_json, digest_bytes  # noqa: E402
from tests.mapped_drive_fixture import MappedFixtureDrive, normalization  # noqa: E402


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


def check_visit(workspace):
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
    for control in (configuration, scope, reviewed):
        control.chmod(0o600)
    originals = tuple(
        (workspace / f"capture-{edition}" / "capture.zip").read_bytes()
        for edition in (1, 2)
    )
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
            selection = json.loads(request(url, "/api/booklet/selection"))
            assert (
                selection["month"] == "2026-01"
                and selection["timezone"] == "America/New_York"
            )
            approved = {"selection_sha256": selection["selection_sha256"]}
            preview = json.loads(request(url, "/api/booklet/preview", approved))
            assert preview["totals"][0]["net_movement"] == "2259.76"
            assert preview["evidence"] == fixture["request"]["sources"]
            download = {**approved, "plan_sha256": preview["plan_sha256"]}
            source = json.loads(
                request(url, "/api/booklet/source", {**download, "citation": 0})
            )
            citation = preview["evidence"][0]
            assert {key: source[key] for key in citation} == citation
            assert digest_bytes(source["text"].encode("utf8")) == citation["content_sha256"]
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
                request(url, "/api/booklet/source", {**download, "citation": 0}, status=409)
            )
            assert set(stale_source) == {"error"}
            assert stale_source["error"]["code"] == "BOOKLET_STALE"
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
    with TemporaryDirectory(prefix="mindgarden-mapped-booklet-") as directory:
        check_visit(Path(directory).resolve())
    print(
        "Synthetic Drive capture and refresh reached an approved Studio PDF and eight exact citations with AI off."
    )
