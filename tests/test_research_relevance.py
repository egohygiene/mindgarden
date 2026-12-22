"""Compare direct lexical and bounded graph-assisted reads on one labeled corpus."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.query import QueryContext
from mindgarden.application.research import research
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json
from tests.research_fixture import create_fixture, request_for
from tests.support_v1 import FIXTURES, add_knowledge, add_source, reference, write_json


class ResearchRelevanceTests(unittest.TestCase):
    def test_lexical_and_graph_assisted_retrieval_with_exact_evidence(self):
        with TemporaryDirectory() as directory:
            fixture = create_fixture(Path(directory))
            garden = fixture["garden"]
            source_text = "The receipt is missing; ask about it at the next visit.\n"
            source = add_source(
                garden, source_text.encode(), record_id="receipt-source"
            )
            checksum = source["artifact"]["sha256"]
            citation = {
                "source": reference("synthetic-garden", source["id"], checksum),
                "locator": "artifact",
                "content_sha256": checksum,
            }
            detail = add_knowledge(
                garden,
                "receipt-gap",
                "Retain the missing receipt question.\n",
                sources=[citation],
            )
            add_knowledge(
                garden, "reading-list", "Consultation vocabulary in a glossary.\n"
            )
            add_knowledge(
                garden, "calendar-constraint", "The appointment starts at noon.\n"
            )
            denied = add_knowledge(
                garden,
                "private-draft",
                "DENIED-DRAFT-CANARY: consultation receipt appointment.\n",
                reviewed=False,
            )
            records = garden / ".garden"
            seed = json.loads(
                (records / "knowledge/consultation-note.json").read_bytes()
            )
            for target in (detail, denied):
                edge = json.loads((FIXTURES / "synapse.json").read_bytes())
                edge.update(
                    id="references-" + target["id"],
                    garden=seed["garden"],
                    type="references",
                    source=reference(
                        seed["garden"], seed["id"], seed["content"]["sha256"]
                    ),
                    target=reference(
                        target["garden"], target["id"], target["content"]["sha256"]
                    ),
                    directed=True,
                    status="active",
                    review=seed["review"],
                    evidence=seed["sources"],
                )
                write_json(records / "synapses" / (edge["id"] + ".json"), edge)
            configuration, session_path = (
                fixture["configuration"],
                fixture["session_path"],
            )
            session = json.loads(session_path.read_bytes())
            write_json(session_path, bind_session_revisions(configuration, session))
            context = QueryContext.load(configuration, session_path)
            cases_path = (
                Path(__file__).parent / "fixtures/research/relevance-cases.json"
            )
            cases = json.loads(cases_path.read_bytes())
            read_bytes = Path.read_bytes

            def guard(path):
                self.assertNotEqual(path.name, "private-draft.md")
                return read_bytes(path)

            evaluation = {"lexical": 0, "graph_assisted": 0}
            returned_citation = None
            with (
                patch.object(Path, "read_bytes", guard),
                patch("socket.socket", side_effect=AssertionError("Network")),
                patch("subprocess.run", side_effect=AssertionError("Execution")),
            ):
                for case in cases:
                    with self.subTest(query=case["query"]):
                        request = request_for(context)
                        request["allowed_tools"] = ["search"]
                        request["steps"] = request["steps"][:1]
                        request["steps"][0].update(query=case["query"], limit=2)
                        request["budgets"].update(max_steps=1, max_results=2)
                        lexical = research(context, request)
                        matches = lexical["observations"][0]["payload"]["results"]
                        self.assertTrue(
                            all(item["selection_reasons"] for item in matches)
                        )
                        graph_assisted = []
                        if matches:
                            start = matches[0]["reference"]
                            request["allowed_tools"] = ["graph"]
                            request["steps"] = [
                                {
                                    "schema": "mindgarden.local-federation-query/v1",
                                    "gardens": request["gardens"],
                                    "operation": "graph",
                                    "start": start["garden"] + "/" + start["id"],
                                    "depth": 1,
                                    "limit": 2,
                                }
                            ]
                            traversal = research(context, request)
                            self.assertEqual(traversal["usage"]["model_calls"], 0)
                            self.assertEqual(traversal["interpretations"], [])
                            self.assertNotIn(
                                b"private-draft", canonical_json(traversal)
                            )
                            graph = traversal["observations"][0]["payload"]
                            graph_assisted = graph["nodes"]
                            if len(graph_assisted) > 1:
                                self.assertEqual(
                                    [edge["type"] for edge in graph["edges"]],
                                    ["references"],
                                )
                                self.assertEqual(
                                    graph_assisted[1]["sources"], [citation]
                                )
                                returned_citation = graph_assisted[1]["sources"][0]
                        else:
                            self.assertEqual(lexical["status"], "insufficient-evidence")
                        for method, items in (
                            ("lexical", matches),
                            ("graph_assisted", graph_assisted),
                        ):
                            ids = [item["reference"]["id"] for item in items]
                            self.assertEqual(ids, case[method])
                            evaluation[method] += len(set(ids) & set(case["relevant"]))

                followup = request_for(context)
                self.assertEqual(returned_citation, citation)
                followup["sources"] = [returned_citation]
                followup["allowed_tools"] = ["evidence"]
                followup["steps"] = [
                    {"operation": "evidence", "citation": returned_citation}
                ]
                evidence = research(context, followup)["observations"][0]["payload"]
                self.assertEqual(evidence["text"], source_text)
                self.assertEqual(evidence["source"], citation["source"])
                self.assertEqual(evidence["content_sha256"], checksum)
            self.assertEqual(evaluation, {"lexical": 3, "graph_assisted": 4})
