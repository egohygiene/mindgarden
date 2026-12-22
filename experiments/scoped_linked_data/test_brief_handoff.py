"""Verify exact shared citations for the optional, local brief companion."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.adapters.registry_files import create_control
from mindgarden.application.query import QueryContext
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import (
    canonical_json,
    digest_bytes,
    read_object,
    strict_json,
)
from mindgarden.domain.validation import ContractError
from scripts.garden_brief_demo import (
    command,
    entrypoint_ledger,
    prepare_demo,
    represented_citation,
    retain_output,
)

from .brief_handoff import build_handoff, run_handoff
from .projection import reference_iri


class BriefHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.workspace = self.root / "first"
        self.bindings, self.session = prepare_demo(self.workspace)
        self.auth = ("--local-config", str(self.bindings), "--scope", str(self.session))
        self.entrypoint_command = (
            "llms",
            "--repository-root",
            str(self.bindings.parent / "garden"),
            *self.auth,
        )
        self.brief = command("brief", *self.auth)
        self.entrypoint = command(*self.entrypoint_command)
        self.ledger = entrypoint_ledger(self.entrypoint)
        self.reference, self.citation = represented_citation(self.brief, self.ledger)

    def test_local_companion_rebuilds_and_ordinary_brief_and_entrypoint_stay_identical(
        self,
    ):
        brief_path = self.workspace / "GARDEN-BRIEF.md"
        entrypoint_path = self.workspace / "llms.txt"
        retain_output(brief_path, self.brief)
        retain_output(entrypoint_path, self.entrypoint)

        first = run_handoff(self.workspace)
        inventory = {path.name: path.read_bytes() for path in first.iterdir()}
        second = run_handoff(self.root / "second")
        self.assertEqual(
            inventory, {path.name: path.read_bytes() for path in second.iterdir()}
        )
        self.assertEqual(run_handoff(self.workspace), first)
        self.assertEqual(
            inventory, {path.name: path.read_bytes() for path in first.iterdir()}
        )
        self.assertEqual(brief_path.read_bytes(), self.brief)
        self.assertEqual(entrypoint_path.read_bytes(), self.entrypoint)
        self.assertEqual(command("brief", *self.auth), self.brief)
        self.assertEqual(command(*self.entrypoint_command), self.entrypoint)
        self.assertEqual(
            command("brief", *self.auth, "--check", str(brief_path)),
            b"mindgarden brief is current\n",
        )

        graph = inventory["graph.jsonld"]
        pointer = inventory["from-brief.md"]
        self.assertIn(b"[Local JSON-LD graph](graph.jsonld)", pointer)
        self.assertIn(digest_bytes(graph).encode(), pointer)
        self.assertIn(reference_iri(self.reference).encode(), pointer)
        nodes = strict_json(graph)["@graph"]
        packet = next(node for node in nodes if "mg:Packet" in node["@type"])
        self.assertEqual(
            packet["mg:representedInputs"]["@value"], self.ledger["inputs"]
        )
        self.assertEqual(
            packet["mg:scope"]["@value"]["publication"], "never-exportable"
        )
        for path in first.iterdir():
            self.assertEqual(path.stat().st_mode & 0o077, 0)
            self.assertNotIn(str(self.root).encode(), path.read_bytes())

    def test_saved_pins_do_not_bypass_fresh_authority_or_budget(self):
        context = QueryContext.load(self.bindings, self.session)
        with self.assertRaisesRegex(ContractError, "LINKED_DATA_BUDGET"):
            build_handoff(
                context, self.ledger, self.reference, self.citation, max_bytes=512
            )

        session = read_object(self.session)
        denied_path = self.session.with_name("other-scope.json")
        denied = {
            **session,
            "id": "fictional-public-only-reader",
            "allowed_visibilities": ["public"],
        }
        create_control(
            denied_path, canonical_json(bind_session_revisions(self.bindings, denied))
        )
        denied = QueryContext.load(self.bindings, denied_path)
        with self.assertRaisesRegex(
            ContractError, "^LINKED_DATA_SELECTION: selected revision unavailable$"
        ):
            build_handoff(denied, self.ledger, self.reference, self.citation)

        note = self.bindings.parent / "garden/.garden/knowledge/mock-career.json"
        note.write_bytes(
            canonical_json(
                {**read_object(note), "title": "Updated reviewed fixture title"}
            )
        )
        with (
            patch(
                "mindgarden.application.query.inspect_garden",
                side_effect=AssertionError("Opened stale bodies"),
            ),
            self.assertRaisesRegex(ContractError, "SESSION_REVISION"),
        ):
            build_handoff(context, self.ledger, self.reference, self.citation)

        current_session = self.session.with_name("renewed-scope.json")
        create_control(
            current_session,
            canonical_json(bind_session_revisions(self.bindings, session)),
        )
        renewed_auth = (
            "--local-config",
            str(self.bindings),
            "--scope",
            str(current_session),
        )
        current_ledger = entrypoint_ledger(
            command(
                "llms",
                "--repository-root",
                str(self.bindings.parent / "garden"),
                *renewed_auth,
            )
        )
        current_brief = command("brief", *renewed_auth)
        self.assertNotEqual(current_ledger["inputs"], self.ledger["inputs"])
        self.assertEqual(
            represented_citation(current_brief, current_ledger),
            (self.reference, self.citation),
        )
        renewed = QueryContext.load(self.bindings, current_session)
        with (
            patch(
                "experiments.scoped_linked_data.brief_handoff.resolve_evidence",
                side_effect=AssertionError("Reopened evidence for stale ledger"),
            ),
            self.assertRaisesRegex(
                ContractError,
                "BRIEF_HANDOFF: graph and reviewed brief selection differ",
            ),
        ):
            build_handoff(renewed, self.ledger, self.reference, self.citation)
