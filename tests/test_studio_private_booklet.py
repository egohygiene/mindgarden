"""Private Studio booklet reads and downloads under explicit local authority."""

from contextlib import closing, redirect_stderr
from copy import deepcopy
from http.client import HTTPConnection
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.booklet import ReviewedBooklet
from mindgarden.application.query import QueryContext
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.cli import ExitCode, main
from mindgarden.interfaces.local_web import make_server
from tests.consultation_fixture import create_fixture
from tests.support_v1 import write_json


SELECTION = "/api/booklet/selection"
RELOAD = "/api/booklet/reload"
PREVIEW = "/api/booklet/preview"
ARTIFACT = "/api/booklet/artifact"
SOURCE = "/api/booklet/source"
TIMEZONE = "America/New_York"


class PrivateBookletTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        workspace = TemporaryDirectory()
        cls.addClassCleanup(workspace.cleanup)
        cls.workspace = Path(workspace.name).resolve()
        cls.fixture = create_fixture(cls.workspace / "ledger")

    def setUp(self):
        workspace = TemporaryDirectory(dir=self.workspace)
        self.addCleanup(workspace.cleanup)
        root = Path(workspace.name)
        self.configuration = root / "bindings.json"
        write_json(self.configuration, read_object(self.fixture["configuration"]))
        self.scope = root / "session.json"
        write_json(self.scope, read_object(self.fixture["session_path"]))
        self.request = deepcopy(self.fixture["request"])
        self.request_path = root / "consultation-request.json"
        self.write_request()

    def write_request(self):
        write_json(self.request_path, self.request)
        self.request_path.chmod(0o600)

    def launch(self, **choices):
        options = {
            "interface": "studio",
            "booklet_request": self.request_path,
            "booklet_timezone": TIMEZONE,
        }
        with patch("mindgarden.interfaces.local_web.browser_assets", return_value={}):
            self.server = make_server(
                self.configuration, self.scope, **{**options, **choices}
            )
        self.addCleanup(self.server.server_close)
        worker = Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.015},
            daemon=True,
        )
        worker.start()
        self.addCleanup(worker.join, 5)
        self.addCleanup(self.server.shutdown)

    def http(self, path, *, payload=None, status=200, auth=True, origin=None):
        headers = {}
        if auth:
            headers["Authorization"] = "Bearer " + self.server.access_token
        if payload is not None:
            headers.update(
                {
                    "Content-Type": "application/json",
                    "Origin": origin or self.server.origin,
                }
            )
        with closing(
            HTTPConnection(*self.server.server_address, timeout=45)
        ) as connection:
            body = canonical_json(payload) if payload is not None else None
            connection.request(
                "GET" if payload is None else "POST", path, body, headers
            )
            response = connection.getresponse()
            raw = response.read()
            self.assertEqual(response.status, status, raw[:100])
            self.assertEqual(response.getheader("Cache-Control"), "no-store")
            self.assertNotIn(str(self.workspace).encode(), raw)
            self.assertNotIn(self.server.access_token.encode(), raw)
            return raw, response.getheader("Content-Disposition")

    def read_json(self, path, **options):
        return json.loads(self.http(path, **options)[0])

    def error(self, path, status, code, **options):
        body = self.read_json(path, status=status, **options)
        self.assertEqual(set(body), {"error"})
        self.assertEqual(body["error"]["code"], code)
        self.assertNotIn("account-a", json.dumps(body))

    def test_entire_private_workflow_and_revocation(self):
        self.launch()
        garden = self.read_json("/api/garden")
        self.assertFalse(garden["demo"])
        self.assertTrue(garden["capabilities"]["booklet"])
        for name in ("assistant", "models", "booklet_correction"):
            self.assertFalse(garden["capabilities"][name])

        self.error(SELECTION, 403, "WEB_ACCESS", auth=False)
        self.error(SELECTION + "?path=arbitrary", 400, "WEB_QUERY")
        self.error("/api/booklet/correction", 405, "WEB_METHOD", payload={})
        self.error(
            "/api/models/check", 405, "WEB_METHOD", payload={"provider": "gemini"}
        )
        selection = self.read_json(SELECTION)
        self.assertEqual(selection["month"], "2026-01")
        self.assertEqual(selection["timezone"], TIMEZONE)
        self.assertEqual(selection["accounts"], self.request["accounts"])

        chosen = {"selection_sha256": selection["selection_sha256"]}
        self.error(
            PREVIEW, 403, "WEB_ORIGIN", payload=chosen, origin="https://wrong.example"
        )
        self.error(
            PREVIEW, 409, "BOOKLET_REVIEW", payload={"selection_sha256": "0" * 64}
        )
        self.error(
            PREVIEW,
            400,
            "WEB_QUERY",
            payload={**chosen, "path": str(self.request_path)},
        )

        preview = self.read_json(PREVIEW, payload=chosen)
        self.assertFalse(preview["fictional"])
        self.assertEqual(preview["edition"], "reviewed")
        self.assertEqual(preview["scope"]["publication"], "never-exportable")
        self.assertEqual(preview["selection_sha256"], selection["selection_sha256"])
        self.assertEqual(preview["totals"][0]["net_movement"], "2259.76")
        self.assertEqual(preview["totals"][0]["refund"], "10.00")
        self.assertEqual(preview["coverage"][2]["status"], "no-supplied-transactions")
        approved = {**chosen, "plan_sha256": preview["plan_sha256"]}
        source = {**approved, "citation": 0}
        self.error(SOURCE, 403, "WEB_ACCESS", payload=source, auth=False)
        self.error(
            SOURCE, 403, "WEB_ORIGIN", payload=source, origin="https://wrong.example"
        )
        self.error(SOURCE, 400, "WEB_QUERY", payload={**source, "citation": True})
        self.error(SOURCE, 400, "WEB_QUERY", payload={**source, "citation": -1})
        self.error(
            SOURCE, 400, "WEB_QUERY", payload={**source, "source": self.request["sources"][0]}
        )
        for field in ("selection_sha256", "plan_sha256"):
            self.error(SOURCE, 409, "BOOKLET_REVIEW", payload={**source, field: "0" * 64})
        self.error(
            SOURCE, 404, "BOOKLET_UNAVAILABLE",
            payload={**source, "citation": len(preview["evidence"])},
        )
        excerpt = self.read_json(SOURCE, payload=source)
        expected = self.request["sources"][0]
        self.assertEqual({key: excerpt[key] for key in expected}, expected)
        self.assertEqual(
            digest_bytes(excerpt["text"].encode("utf-8")), expected["content_sha256"]
        )
        self.assertEqual(
            json.loads(excerpt["text"])["schema"], "mindgarden.ledger-row/v1"
        )
        self.assertEqual(excerpt["authorization"], "session-source-grant")
        self.assertEqual(excerpt["scope"], preview["scope"])
        self.assertEqual(
            set(excerpt), {*expected, "text", "scope", "trust", "authorization"}
        )
        self.error(
            ARTIFACT,
            409,
            "BOOKLET_REVIEW",
            payload={**approved, "plan_sha256": "0" * 64, "format": "pdf"},
        )
        pdf, filename = self.http(ARTIFACT, payload={**approved, "format": "pdf"})
        manifest = self.read_json(ARTIFACT, payload={**approved, "format": "evidence"})
        self.assertIn(
            f"mindgarden-booklet-2026-01-{preview['plan_sha256'][:16]}.pdf", filename
        )
        self.assertEqual(
            manifest, {**preview, "schema": "mindgarden.monthly-booklet-evidence/v1"}
        )
        self.assertEqual(manifest["pdf_sha256"], digest_bytes(pdf))
        self.assertEqual(manifest["evidence"], self.request["sources"])
        self.assertIn(b"Mindgarden / 2026-01", pdf)
        self.assertIn(TIMEZONE.encode(), pdf)
        self.assertNotIn(b"Fictional ledger", pdf)
        for citation in manifest["evidence"]:
            self.assertIn(citation["source"]["revision"].encode(), pdf)

        configuration = read_object(self.configuration)
        configuration["revoked_sessions"] = [read_object(self.scope)["id"]]
        write_json(self.configuration, configuration)
        self.error(SELECTION, 403, "SESSION_REVOKED")
        self.error(RELOAD, 403, "SESSION_REVOKED", payload={})
        self.error(SOURCE, 403, "SESSION_REVOKED", payload=source)
        self.error(
            ARTIFACT, 403, "SESSION_REVOKED", payload={**approved, "format": "evidence"}
        )

    def test_replaced_request_can_reload_without_carrying_prior_approval(self):
        self.launch()
        initial = self.server.reviewed_booklet
        selection = self.read_json(SELECTION)
        chosen = {"selection_sha256": selection["selection_sha256"]}
        preview = self.read_json(PREVIEW, payload=chosen)
        approval = {**chosen, "plan_sha256": preview["plan_sha256"], "format": "pdf"}
        previous_pdf = self.http(ARTIFACT, payload=approval)[0]
        archive = self.request_path.with_name("earlier-approved-edition.pdf")
        archive.write_bytes(previous_pdf)

        self.request["questions"].append("What does the refreshed budget cover?")
        self.request["review"]["rationale"] = (
            "Fictional operator reviewed a corrected question."
        )
        self.write_request()
        self.error(SELECTION, 409, "BOOKLET_STALE")
        self.error(PREVIEW, 409, "BOOKLET_STALE", payload=chosen)
        self.error(
            SOURCE, 409, "BOOKLET_STALE",
            payload={**chosen, "plan_sha256": preview["plan_sha256"], "citation": 0},
        )
        self.error(ARTIFACT, 409, "BOOKLET_STALE", payload=approval)
        self.error(RELOAD, 404, "WEB_NOT_FOUND")
        self.error(RELOAD, 403, "WEB_ACCESS", payload={}, auth=False)
        self.error(RELOAD, 403, "WEB_ORIGIN", payload={}, origin="https://wrong.example")
        self.error(RELOAD, 400, "WEB_QUERY", payload={"path": str(self.request_path)})
        self.assertIs(self.server.reviewed_booklet, initial)

        self.request["review"]["state"] = "in-review"
        self.write_request()
        self.error(RELOAD, 503, "WEB_UNAVAILABLE", payload={})
        self.assertIs(self.server.reviewed_booklet, initial)
        self.request["review"]["state"] = "approved"
        self.write_request()
        refreshed = self.read_json(RELOAD, payload={})
        self.assertEqual(set(refreshed), set(selection))
        self.assertEqual(self.read_json(SELECTION), refreshed)
        self.assertNotEqual(refreshed["selection_sha256"], chosen["selection_sha256"])
        self.assertEqual(refreshed["timezone"], selection["timezone"])
        self.error(PREVIEW, 409, "BOOKLET_REVIEW", payload=chosen)
        self.error(
            SOURCE, 409, "BOOKLET_REVIEW",
            payload={**chosen, "plan_sha256": preview["plan_sha256"], "citation": 0},
        )
        self.error(ARTIFACT, 409, "BOOKLET_REVIEW", payload=approval)

        current = {"selection_sha256": refreshed["selection_sha256"]}
        self.error(ARTIFACT, 409, "BOOKLET_REVIEW", payload={**approval, **current})
        replacement = self.read_json(PREVIEW, payload=current)
        self.assertIn(self.request["questions"][-1], replacement["questions"])
        approved = {**current, "plan_sha256": replacement["plan_sha256"], "format": "pdf"}
        new_pdf = self.http(ARTIFACT, payload=approved)[0]
        self.assertEqual(digest_bytes(new_pdf), replacement["pdf_sha256"])
        self.assertNotEqual(new_pdf, previous_pdf)

        again = self.read_json(RELOAD, payload={})
        self.assertNotEqual(again["selection_sha256"], current["selection_sha256"])
        self.error(ARTIFACT, 409, "BOOKLET_REVIEW", payload=approved)
        self.assertEqual(archive.read_bytes(), previous_pdf)

    def test_no_implicit_consent_on_an_ordinary_private_visit(self):
        self.launch(booklet_request=None, booklet_timezone=None)
        self.assertFalse(self.read_json("/api/garden")["capabilities"]["booklet"])
        self.error(SELECTION, 404, "WEB_NOT_FOUND")
        self.error(PREVIEW, 405, "WEB_METHOD", payload={})
        self.error(SOURCE, 405, "WEB_METHOD", payload={})
        self.error(RELOAD, 405, "WEB_METHOD", payload={})

    def test_reload_rejects_ungranted_sources_and_change_during_validation(self):
        self.launch()
        initial = self.server.reviewed_booklet
        original_sources = deepcopy(self.request["sources"])
        self.request["sources"][0]["source"]["revision"] = "sha256:" + "f" * 64
        self.write_request()
        with patch.object(QueryContext, "snapshots", side_effect=AssertionError("Opened an ungranted source")):
            self.error(RELOAD, 503, "WEB_UNAVAILABLE", payload={})
        self.assertIs(self.server.reviewed_booklet, initial)

        self.request["sources"] = original_sources
        self.request["questions"].append("First fictional revision")
        self.write_request()
        initial_ensure_output = QueryContext.ensure_output
        checked = []

        def change_at_final_check(context, content):
            initial_ensure_output(context, content)
            if set(json.loads(content)) == {"month", "timezone", "accounts", "selection_sha256"}:
                checked.append(True)
                if len(checked) == 2:
                    self.request["questions"].append("Second fictional revision")
                    self.write_request()

        with patch.object(QueryContext, "ensure_output", change_at_final_check):
            self.error(RELOAD, 409, "BOOKLET_STALE", payload={})
        self.assertEqual(len(checked), 2)
        self.assertIs(self.server.reviewed_booklet, initial)

    def test_reload_rechecks_revocation_after_the_final_file_read(self):
        self.launch()
        initial = self.server.reviewed_booklet
        self.request["questions"].append("Fictional replacement at final review")
        self.write_request()
        ensure_output = QueryContext.ensure_output
        check_current = ReviewedBooklet.check_current
        selection_checks = []

        def track_selection(context, content):
            ensure_output(context, content)
            if set(json.loads(content)) == {"month", "timezone", "accounts", "selection_sha256"}:
                selection_checks.append(True)

        def revoke_after_file_check(booklet):
            check_current(booklet)
            if len(selection_checks) == 2:
                config = read_object(self.configuration)
                config["revoked_sessions"] = [read_object(self.scope)["id"]]
                write_json(self.configuration, config)

        with (
            patch.object(QueryContext, "ensure_output", track_selection),
            patch.object(ReviewedBooklet, "check_current", revoke_after_file_check),
        ):
            self.error(RELOAD, 403, "SESSION_REVOKED", payload={})
        self.assertEqual(len(selection_checks), 2)
        self.assertIs(self.server.reviewed_booklet, initial)

    def test_selection_does_not_grant_authority_to_extra_sources(self):
        subset = read_object(self.scope)
        subset["source_grants"] = subset["source_grants"][:1]
        write_json(self.scope, bind_session_revisions(self.configuration, subset))
        with (
            patch(
                "mindgarden.application.query.QueryContext.snapshots",
                side_effect=AssertionError("Read ungranted source"),
            ),
            self.assertRaisesRegex(ContractError, "SOURCE_GRANT"),
        ):
            self.launch()

    def test_startup_rejects_invalid_period_unreviewed_request_and_unsafe_path(self):
        self.request["period"]["end"] = "2026-01-30"
        self.write_request()
        with self.assertRaisesRegex(ContractError, "BOOKLET_FORMAT"):
            self.launch()
        self.request["period"]["end"] = "2026-01-31"
        self.request["review"]["state"] = "in-review"
        self.write_request()
        with self.assertRaisesRegex(ContractError, "PACKET_REVIEW"):
            self.launch()
        self.request["review"]["state"] = "approved"
        self.write_request()
        with self.assertRaisesRegex(ContractError, "BOOKLET_FORMAT"):
            self.launch(booklet_timezone="Mars/Olympus")
        self.request_path.chmod(0o644)
        with self.assertRaisesRegex(ContractError, "REGISTRY_PERMISSIONS"):
            self.launch()

    def test_cli_requires_an_explicit_private_studio_and_both_selection_flags(self):
        explicit = [
            "visit",
            "--local-config",
            str(self.configuration),
            "--scope",
            str(self.scope),
        ]
        flags = [
            "--booklet-request",
            str(self.request_path),
            "--booklet-timezone",
            TIMEZONE,
        ]
        for command in (
            [*explicit, *flags],
            [*explicit, "--interface", "studio", *flags[:2]],
            [
                "visit",
                "--demo",
                "--workspace",
                str(self.workspace),
                "--interface",
                "studio",
                *flags,
            ],
        ):
            with (
                self.subTest(command=command),
                patch("mindgarden.interfaces.local_web.serve_garden") as serve,
                redirect_stderr(StringIO()) as diagnostic,
            ):
                self.assertEqual(main(command), ExitCode.CONTRACT)
                self.assertIn("VISIT_ARGUMENTS", diagnostic.getvalue())
                serve.assert_not_called()
