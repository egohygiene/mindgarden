"""Bounded reviewed Markdown, exact evidence, and opaque freshness failures."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.brief import note_block
from mindgarden.application.retrieval import build_index
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.scope import local_scope
from mindgarden.interfaces.cli import ExitCode, main
from tests import test_v1_retrieval as retrieval_tests
from tests.support_v1 import add_knowledge, write_json


class GardenBriefTests(unittest.TestCase):
    def setUp(self):
        retrieval_tests.RetrievalTests.setUp(self)
        self.arguments = [
            "brief", "--local-config", str(self.configuration), "--scope", str(self.session_path),
        ]

    def invoke(self, *arguments, projection="brief"):
        stdout, stderr = StringIO(), StringIO()
        shared = self.arguments[1:]
        if projection == "llms":
            shared = [*shared, "--repository-root", str(self.workspace)]
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main([projection, *shared, *arguments])
        return code, stdout.getvalue(), stderr.getvalue()

    def refresh(self, **changes):
        session = json.loads(self.session_path.read_bytes())
        session.update(changes)
        write_json(self.session_path, bind_session_revisions(self.configuration, session))

    def brief(self):
        code, output, errors = self.invoke()
        self.assertEqual((code, errors), (ExitCode.SUCCESS, ""))
        return output

    def entrypoint(self):
        code, output, errors = self.invoke(projection="llms")
        self.assertEqual((code, errors), (ExitCode.SUCCESS, ""))
        return output

    def fail(self, failure, *arguments, projection="brief"):
        code, output, errors = self.invoke(*arguments, "--diagnostic-format", "json", projection=projection)
        self.assertEqual((code, output), (ExitCode.CONTRACT, ""))
        self.assertEqual(json.loads(errors)["diagnostics"][0]["code"], failure)
        self.assertNotIn(str(self.root), errors)
        self.assertNotIn("private-canary", errors)

    def test_reviewed_titles_citations_connections_and_qualifications(self):
        citation = next(record["sources"][0] for record in build_index(self.context)["records"]
                        if record["id"] == "synthetic-prompt")
        record_path = self.workspace / ".garden/knowledge/synthetic-prompt.json"
        note = json.loads(record_path.read_bytes())
        note.update(title="Reviewed <img src=x> [[link]]\n# Fake heading",
                    **{"x-curation": {
                        "caveats": ["Only fictional source data."],
                        "uncertainty": ["Check the date?"],
                    }})
        write_json(record_path, note)
        self.refresh()
        output = self.brief()
        self.assertEqual(output, self.brief())
        self.assertIn("## Represented garden revisions", output)
        self.assertIn("`synthetic-garden/synthetic-prompt` · approved", output)
        self.assertIn("Open question · Check the date?", output)
        self.assertIn("Caveat · Only fictional source data&#46;", output)
        self.assertIn("`synthetic-garden/synthetic-prompt` → `synthetic-garden/second-note` · `supports`", output)
        source = citation["source"]
        for exact in (f"{source['garden']}/{source['id']}", source["revision"], citation["locator"], citation["content_sha256"]):
            self.assertIn(f"`{exact}`", output)
        entrypoint = json.loads(self.entrypoint().partition("```json\n")[2].removesuffix("```\n"))
        record = next(item for item in entrypoint["records"] if item["reference"]["id"] == "synthetic-prompt")
        self.assertIn(citation, record["sources"])
        self.assertIn("`mindgarden llms`", output)
        self.assertIn("`mindgarden research`", output)
        self.assertNotIn("<img", output)
        self.assertNotIn("[[link]]", output)
        self.assertNotIn("\n# Fake heading", output)
        self.assertNotIn("A second reviewed synthetic procedure.", output)
        self.assertNotIn(str(self.root), output)

    def test_denied_changes_do_not_affect_text_revisions_or_counts(self):
        baseline = (self.brief(), self.entrypoint())
        add_knowledge(self.workspace, "private-canary-unreviewed", body="private-canary-body", reviewed=False)
        denied = add_knowledge(self.workspace, "private-canary-restricted", body="private-canary-body")
        denied["scope"] = local_scope("restricted")
        write_json(self.workspace / ".garden/knowledge/private-canary-restricted.json", denied)
        self.assertEqual((self.brief(), self.entrypoint()), baseline)
        for projection in baseline:
            self.assertNotIn("unreviewed-unique-marker", projection)
            self.assertNotIn("private-canary", projection)

    def test_revocation_during_rendering_suppresses_both_outputs(self):
        self.refresh(projections=["index", "llms"])
        configuration = json.loads(self.configuration.read_bytes())

        def revoke():
            write_json(self.configuration, {
                **configuration,
                "revoked_sessions": [self.context.session["id"]],
            })

        def revoke_during_note(record):
            block = note_block(record)
            revoke()
            return block

        def revoke_after_index(*arguments, **options):
            index = build_index(*arguments, **options)
            revoke()
            return index

        for projection, target, action in (
            ("brief", "mindgarden.application.brief.note_block", revoke_during_note),
            ("llms", "mindgarden.application.retrieval.build_index", revoke_after_index),
        ):
            with self.subTest(projection=projection), patch(target, side_effect=action) as revoked:
                self.fail("SESSION_REVOKED", projection=projection)
                self.assertTrue(revoked.called)
            write_json(self.configuration, configuration)

    def test_projection_gates_and_tight_budgets(self):
        budgets = self.context.session["budgets"]
        self.refresh(projections=["index"])
        output = self.brief()
        self.assertGreater(output.count(" · approved · "), 1)
        self.assertNotIn("## Connections", output)
        self.assertNotIn("mindgarden graph", output)
        self.assertNotIn("mindgarden evidence", output)
        self.assertNotIn("mindgarden research", output)

        self.refresh(projections=["index"], budgets={**budgets, "max_results": 1, "max_output_bytes": 1600})
        output = self.brief()
        self.assertEqual(output.count(" · approved · "), 1)
        self.assertLessEqual(len(output.encode("utf8")), 1600)
        self.refresh(projections=["index", "graph"], budgets={**budgets, "max_results": 1})
        self.assertNotIn("## Connections", self.brief())
        self.refresh(projections=["index"], budgets={**budgets, "max_output_bytes": 256})
        self.fail("CONTEXT_BUDGET")
        self.refresh(projections=["index"], budgets={**budgets, "max_context_bytes": 128})
        self.fail("CONTEXT_BUDGET")
        self.refresh(projections=["graph"], budgets=budgets)
        self.fail("PROJECTION_DENIED")

    def test_check_requires_fresh_authority_then_current_bytes(self):
        output_path = self.root / "private-canary-brief.md"
        unchecked = self.brief().encode("utf8")
        prior_ledger = json.loads(self.entrypoint().partition("```json\n")[2].removesuffix("```\n"))
        output_path.write_bytes(unchecked)
        self.assertEqual(self.invoke("--check", str(output_path)), (ExitCode.SUCCESS, "mindgarden brief is current\n", ""))
        output_path.write_bytes(unchecked + b"\nprivate-canary")
        self.fail("PROJECTION_STALE", "--check", str(output_path))
        output_path.write_bytes(unchecked)

        record_path = self.workspace / ".garden/knowledge/synthetic-prompt.json"
        note = json.loads(record_path.read_bytes())
        write_json(record_path, {**note, "title": "Revised approved synthetic prompt"})
        self.fail("SESSION_REVISION", "--check", str(output_path))
        self.fail("SESSION_REVISION", projection="llms")
        self.refresh()
        self.fail("PROJECTION_STALE", "--check", str(output_path))
        current_ledger = json.loads(self.entrypoint().partition("```json\n")[2].removesuffix("```\n"))
        self.assertNotEqual(prior_ledger["inputs"], current_ledger["inputs"])
        self.assertIn("Revised approved synthetic prompt", [item["title"] for item in current_ledger["records"]])
        self.assertEqual(output_path.read_bytes(), unchecked)
        updated = self.brief().encode("utf8")
        self.assertIn(b"Revised approved synthetic prompt", updated)
        self.assertNotEqual(updated, unchecked)
        output_path.write_bytes(updated)
        self.assertEqual(self.invoke("--check", str(output_path))[0], ExitCode.SUCCESS)

        config = json.loads(self.configuration.read_bytes())
        config["revoked_sessions"] = [self.context.session["id"]]
        write_json(self.configuration, config)
        self.fail("SESSION_REVOKED", "--check", str(output_path))
        self.fail("SESSION_REVOKED", projection="llms")
