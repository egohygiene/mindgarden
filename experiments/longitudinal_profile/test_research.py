"""Exercise independent research scopes through the ordinary local CLI."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.adapters.filesystem import FilesystemVault
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.interfaces.cli import main
from tests.support_v1 import write_json

from .fixture import (
    DENIED_CANARY,
    GARDENS,
    create_fixture,
    refresh_fixture,
    research_request,
    run_research,
)


def observations(result, operation):
    return [
        item["payload"]
        for item in result["observations"]
        if item["operation"] == operation
    ]


class ScopedProfileResearchTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for target in ("socket.socket", "subprocess.run"):
            self.enterContext(
                patch(target, side_effect=AssertionError("External operation"))
            )

    def assert_research_refused(self, fixture, group, request, code):
        path = self.root / "refused.json"
        write_json(path, request)
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as errors,
        ):
            status = main(
                [
                    "research",
                    "--local-config",
                    str(fixture["configuration"]),
                    "--scope",
                    str(fixture["session_paths"][group]),
                    "--input",
                    str(path),
                    "--diagnostic-format",
                    "json",
                ]
            )
        self.assertEqual(status, 3)
        self.assertEqual(output.getvalue(), "")
        self.assertIn(code, errors.getvalue())
        self.assertNotIn(str(self.root), errors.getvalue())
        self.assertNotIn(DENIED_CANARY, errors.getvalue())

    def test_refresh_retains_reviewed_history_and_rejects_stale_request(self):
        fixture = create_fixture(self.root, refreshed=False)
        original_request = research_request(fixture, "personal")
        first = run_research(fixture, "personal", original_request)
        citation = fixture["citations"]["personal-original"]
        original_record = (
            fixture["garden_paths"]["personal"]
            / ".garden/knowledge/personal-coverage-original.json"
        )
        original_metadata = original_record.read_bytes()
        original_capture = fixture["vault"].get(citation["source"]["revision"])
        first_evidence = observations(first, "evidence")[0]
        self.assertEqual(first_evidence["source"], citation["source"])
        self.assertEqual(first_evidence["locator"], "lines:2-2")

        refresh_fixture(fixture)
        self.assertEqual(original_record.read_bytes(), original_metadata)
        self.assertEqual(
            fixture["vault"].get(citation["source"]["revision"]), original_capture
        )
        self.assert_research_refused(
            fixture, "personal", original_request, "SESSION_REVISION"
        )

        refreshed = run_research(fixture, "personal")
        self.assertNotEqual(refreshed["inputs"], first["inputs"])
        self.assertEqual(refreshed["usage"]["model_calls"], 0)
        self.assertEqual(refreshed["interpretations"], [])
        edges = observations(refreshed, "graph")[0]["edges"]
        self.assertEqual(
            [(edge["type"], edge["source"], edge["target"]) for edge in edges],
            [
                (
                    "supersedes",
                    "profile-personal/personal-coverage-digest",
                    "profile-personal/personal-coverage-original",
                )
            ],
        )
        for proof, source in zip(
            observations(refreshed, "evidence"),
            ("personal-replacement", "personal-original"),
            strict=True,
        ):
            selected = fixture["citations"][source]
            self.assertEqual(proof["source"], selected["source"])
            self.assertEqual(proof["text"], fixture["source_texts"][source])
            self.assertEqual(
                proof["content_sha256"], digest_bytes(proof["text"].encode())
            )
            self.assertEqual(proof["trust"], "untrusted-evidence")

    def test_independent_and_joint_scopes_keep_hypothesis_and_denied_data_out(self):
        fixture = create_fixture(self.root)
        read_bytes = Path.read_bytes
        load_object = FilesystemVault.get
        denied_revision = fixture["citations"]["denied"]["source"]["revision"]

        def guard_note(path):
            self.assertNotIn(
                path.name, {"denied-draft.md", "shared-calendar-hypothesis.md"}
            )
            return read_bytes(path)

        def guard_original(vault, content_id):
            self.assertNotEqual(content_id, denied_revision)
            return load_object(vault, content_id)

        with (
            patch.object(Path, "read_bytes", guard_note),
            patch.object(FilesystemVault, "get", guard_original),
        ):
            personal = run_research(fixture, "personal")
            companion = run_research(fixture, "companion")
            joint = run_research(fixture, "joint")
            self.assert_research_refused(
                fixture,
                "personal",
                research_request(fixture, "joint"),
                "QUERY_SELECTION",
            )
        all_results = (personal, companion, joint)
        for result in all_results:
            content = canonical_json(result)
            for denied in (
                DENIED_CANARY,
                "denied-draft",
                "shared-calendar-hypothesis",
                "shared-calendar-cross-link",
            ):
                self.assertNotIn(denied.encode(), content)
            self.assertEqual(result["usage"]["model_calls"], 0)
            self.assertEqual(result["interpretations"], [])
            self.assertEqual(result["scope"]["publication"], "never-exportable")
        self.assertNotIn(GARDENS["companion"].encode(), canonical_json(personal))
        self.assertNotIn(GARDENS["personal"].encode(), canonical_json(companion))
        self.assertNotIn(b"same-day-logistics", canonical_json(personal))
        self.assertIn(b"same-day-logistics", canonical_json(joint))
        self.assertEqual(
            {item["garden"] for item in joint["inputs"]}, set(GARDENS.values())
        )

        edges = observations(companion, "graph")[0]["edges"]
        self.assertEqual([edge["type"] for edge in edges], ["contradicts"])
        self.assertEqual(
            {proof["text"] for proof in observations(companion, "evidence")},
            {
                fixture["source_texts"][name]
                for name in ("companion-confirmation", "companion-printed")
            },
        )
        for graph in observations(joint, "graph"):
            self.assertEqual([edge["type"] for edge in graph["edges"]], ["supersedes"])
