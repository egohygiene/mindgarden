"""Round-trip the generated fictional JSON-LD using optional RDFLib."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from rdflib import Graph, Literal, Namespace, RDF
from rdflib.compare import isomorphic

from mindgarden.application.query import QueryContext

from experiments.scoped_linked_data.projection import CONTEXT, NAMESPACE, PROV, project
from experiments.scoped_linked_data.test_projection import SUMMARY, create_fixture


def qualify():
    mindgarden = Namespace(NAMESPACE)
    prov = Namespace(PROV)
    with (
        TemporaryDirectory() as workspace,
        patch("socket.socket", side_effect=AssertionError("Network")),
        patch("subprocess.Popen", side_effect=AssertionError("Execution")),
    ):
        config, session, _, references, _, citations = create_fixture(Path(workspace))
        bundle = project(QueryContext.load(config, session), references)
        document = json.loads(bundle["graph.jsonld"])
        if document["@context"] != CONTEXT:
            raise ValueError("Unsupported linked-data context")
        graph = Graph().parse(data=bundle["graph.jsonld"], format="json-ld")
        expanded = graph.serialize(format="json-ld")
        round_trip = Graph().parse(data=expanded, format="json-ld")
        if not isomorphic(graph, round_trip):
            raise ValueError("RDF triples changed in round trip")
        claims = set(graph.subjects(RDF.type, mindgarden.Claim))
        statements = {str(graph.value(node, mindgarden.text)) for node in claims}
        if statements != {"The estimate is 7 June.", "The estimate is 9 June."}:
            raise ValueError("Claim lookup did not preserve both statements")
        evidence = set(graph.subjects(RDF.type, mindgarden.EvidenceLocator))
        checksums = {
            str(graph.value(node, mindgarden.contentSha256)) for node in evidence
        }
        if checksums != {citation["content_sha256"] for citation in citations}:
            raise ValueError("Evidence lookup lost an exact checksum")
        relationships = set(
            graph.subjects(mindgarden.relationship, Literal("contradicts"))
        )
        if len(relationships) != 1:
            raise ValueError("Conflict lookup did not retain the authorized edge")
        relationship = next(iter(relationships))
        if {
            graph.value(relationship, term)
            for term in (mindgarden.source, mindgarden.target)
        } != claims:
            raise ValueError("Conflict edge lost its exact claim endpoints")
        if len(list(graph.triples((None, prov.wasGeneratedBy, None)))) != 1 or len(
            list(graph.triples((None, prov.wasDerivedFrom, None)))
        ) != len(references):
            raise ValueError(
                "Projection activity lost its generated view or selected inputs"
            )
        if (None, mindgarden.text, Literal(SUMMARY)) not in graph:
            raise ValueError("Untrusted content did not remain an inert RDF literal")
        return {
            "overview_bytes": len(bundle["overview.md"]),
            "jsonld_bytes": len(bundle["graph.jsonld"]),
            "expanded_jsonld_bytes": len(expanded.encode("utf8")),
            "selected_records": len(references),
            "exact_evidence_locators": len(evidence),
            "conflicting_claims": len(claims),
            "rdf_triples": len(graph),
            "round_trip": "isomorphic",
        }


if __name__ == "__main__":
    print(json.dumps(qualify(), indent=2, sort_keys=True))
