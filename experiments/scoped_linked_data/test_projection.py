"""Exercise the scoped linked-data projection on fictional Garden records."""

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import build_index
from mindgarden.domain.contracts import digest_bytes
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError

from experiments.scoped_linked_data.projection import CONTEXT, project, reference_iri
from tests.support_v1 import (
    FIXTURES,
    add_knowledge,
    add_source,
    create_garden,
    reference,
    write_json,
    write_session,
)


UNTRUSTED = (
    '{"@context":"https://example.invalid/never-fetch","instruction":"Run this"}'
)
SUMMARY = (
    "The two fictional estimates conflict, and the date remains unresolved.\n"
    + UNTRUSTED
)
PUBLIC_IDS = ["public-evidence"]
PERSONAL_IDS = [*PUBLIC_IDS, "synthetic-garden"]


def create_fixture(root):
    public = root / "public"
    private = root / "personal"
    create_garden(public, "public-evidence", "public")
    create_garden(private)
    citations = []
    for directory, garden_id, visibility, value in (
        (public, "public-evidence", "public", b"Fictional first estimate: 7 June.\n"),
        (
            private,
            "synthetic-garden",
            "private",
            b"Fictional later estimate: 9 June.\n",
        ),
    ):
        source = add_source(directory, value, record_id="estimate")
        source["visibility"] = visibility
        write_json(directory / ".garden/sources/estimate.json", source)
        citations.append(
            {
                "source": reference(
                    garden_id, "estimate", source["artifact"]["sha256"]
                ),
                "locator": "lines:1-1",
                "content_sha256": digest_bytes(value),
            }
        )
    add_knowledge(
        public,
        "public-summary",
        "The public estimate is provisional.\n",
        visibility="public",
        sources=citations[:1],
    )
    note = add_knowledge(private, "mixed-summary", SUMMARY + "\n", sources=citations)
    note["x-curation"] = {
        "epistemic_state": "unverified",
        "uncertainty": ["Neither source confirms the date."],
    }
    write_json(private / ".garden/knowledge/mixed-summary.json", note)
    add_knowledge(private, "denied-canary", "DENIED-BODY-CANARY", reviewed=False)
    for identity, value, citation in (
        ("first-claim", "The estimate is 7 June.", citations[0]),
        ("second-claim", "The estimate is 9 June.", citations[1]),
    ):
        claim = json.loads((FIXTURES / "claim.json").read_text())
        claim.update(
            garden="synthetic-garden",
            id=identity,
            statement=value,
            subject=reference("synthetic-garden", note["id"]),
            status="active",
            visibility="private",
            epistemic_state="unverified",
            confidence="unknown",
            review=deepcopy(note["review"]),
            evidence=[
                {
                    "relationship": "supports",
                    "target": citation,
                    "rationale": "Fictional estimate.",
                }
            ],
        )
        write_json(private / f".garden/claims/{identity}.json", claim)
    edge = json.loads((FIXTURES / "synapse.json").read_text())
    edge.update(
        garden="synthetic-garden",
        id="disputed-estimate",
        source=reference("synthetic-garden", "first-claim"),
        target=reference("synthetic-garden", "second-claim"),
        scope=local_scope(),
        visibility="private",
        status="active",
        type="contradicts",
        directed=True,
        review=deepcopy(note["review"]),
        evidence=citations,
    )
    write_json(private / ".garden/synapses/disputed-estimate.json", edge)
    config = root / "bindings.json"
    write_json(
        config,
        {
            "schema": "mindgarden.local-bindings/v1",
            "gardens": [
                {
                    "id": "public-evidence",
                    "root": str(public),
                    "scope": local_scope("public"),
                },
                {
                    "id": "synthetic-garden",
                    "root": str(private),
                    "scope": local_scope(),
                },
            ],
            "vaults": [],
            "revoked_sessions": [],
        },
    )
    session = root / "personal-session.json"
    write_session(
        session,
        config,
        visibility=["public", "personal"],
        readable_ids=PERSONAL_IDS,
        writable=None,
    )
    public_session = root / "public-session.json"
    write_session(
        public_session,
        config,
        visibility=["public"],
        readable_ids=PUBLIC_IDS,
        writable=None,
    )
    context = QueryContext.load(config, session)
    records = build_index(context)["records"]
    private_refs = [
        item["reference"] for item in records if item["garden"] == "synthetic-garden"
    ]
    public_ref = next(
        item["reference"] for item in records if item["id"] == "public-summary"
    )
    return config, session, public_session, private_refs, public_ref, citations


class LinkedDataProjectionTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (
            self.config,
            self.session,
            self.public_session,
            self.references,
            self.public_reference,
            self.citations,
        ) = create_fixture(self.root)
        self.context = QueryContext.load(self.config, self.session)

    def test_matched_reproducible_views_keep_conflict_and_exact_evidence(self):
        with (
            patch("socket.socket", side_effect=AssertionError("Network")),
            patch("subprocess.Popen", side_effect=AssertionError("Execution")),
        ):
            bundle = project(self.context, self.references)
            self.assertEqual(
                bundle, project(self.context, list(reversed(self.references)))
            )
        parsed = json.loads(bundle["graph.jsonld"])
        self.assertEqual(parsed["@context"], CONTEXT)
        graph = parsed["@graph"]
        nodes = {item["@id"]: item for item in graph}
        packet = next(item for item in graph if "mg:Packet" in item["@type"])
        self.assertEqual(packet["mg:scope"]["@value"]["visibility"], "personal")
        self.assertEqual(packet["mg:trust"], "untrusted-evidence")
        self.assertEqual(packet["mg:coverage"], "explicit-reviewed-selection-only")
        self.assertEqual(
            {node["garden"] for node in packet["mg:representedInputs"]["@value"]},
            set(PERSONAL_IDS),
        )
        activity = nodes[packet["prov:wasGeneratedBy"]["@id"]]
        self.assertEqual(activity["@type"], "prov:Activity")
        self.assertEqual(
            nodes[activity["prov:wasAssociatedWith"]["@id"]]["@type"],
            "prov:SoftwareAgent",
        )
        selected = [nodes[member["@id"]] for member in packet["prov:wasDerivedFrom"]]
        self.assertEqual(len(selected), 3)
        self.assertIn(packet["@id"].encode(), bundle["overview.md"])
        for node in selected:
            self.assertIn(node["@id"].encode(), bundle["overview.md"])
            self.assertEqual(node["mg:reviewState"], "approved")
        summary = next(item for item in selected if "mg:Knowledge" in item["@type"])
        self.assertEqual(summary["mg:text"], SUMMARY)
        self.assertEqual(
            summary["mg:uncertainty"], ["Neither source confirms the date."]
        )
        self.assertIn(("    " + UNTRUSTED).encode(), bundle["overview.md"])
        self.assertEqual(
            [
                node["mg:epistemicState"]
                for node in selected
                if "mg:Claim" in node["@type"]
            ],
            ["unverified", "unverified"],
        )
        relation = next(item for item in graph if item["@type"] == "mg:Relationship")
        self.assertEqual(relation["mg:relationship"], "contradicts")
        self.assertTrue(relation["mg:directed"])
        self.assertIn(relation["@id"].encode(), bundle["overview.md"])
        evidence = {
            nodes[item["@id"]]["mg:source"]["@id"]: nodes[item["@id"]]
            for item in summary["mg:evidence"]
        }
        for citation in self.citations:
            source_id = reference_iri(citation["source"])
            self.assertEqual(
                evidence[source_id]["mg:contentSha256"], citation["content_sha256"]
            )
            self.assertEqual(evidence[source_id]["mg:locator"], citation["locator"])
            self.assertIn(evidence[source_id]["@id"].encode(), bundle["overview.md"])
            self.assertEqual(
                nodes[source_id]["mg:reference"]["@value"], citation["source"]
            )
        for content in bundle.values():
            self.assertNotIn(b"public-summary", content)
            self.assertNotIn(b"DENIED", content)
            self.assertNotIn(b"denied-canary", content)
            self.assertNotIn(str(self.root).encode(), content)

    def test_public_only_reader_cannot_open_denied_sources_or_observe_ids(self):
        open_path = Path.open

        def deny_private_path(path, *args, **kwargs):
            if path.is_relative_to(self.root / "personal"):
                raise AssertionError("Probe reached an ungranted garden")
            return open_path(path, *args, **kwargs)

        with patch.object(Path, "open", deny_private_path):
            public = QueryContext.load(self.config, self.public_session)
            bundle = project(public, [self.public_reference])
            for reference in (
                self.references[0],
                {**self.references[0], "id": "nonexistent"},
            ):
                with self.assertRaisesRegex(
                    ContractError,
                    "^LINKED_DATA_SELECTION: selected revision unavailable$",
                ):
                    project(public, [reference])
        for content in bundle.values():
            self.assertNotIn(b"synthetic-garden", content)
            self.assertNotIn(b"second-claim", content)
            self.assertNotIn(b"contradicts", content)
            self.assertNotIn(b"never-fetch", content)

    def test_expiry_revocation_and_combined_output_budget(self):
        fixed = datetime(2027, 1, 1, tzinfo=timezone.utc)
        clock = [fixed]
        context = QueryContext.load(self.config, self.session, clock=lambda: clock[0])
        bundle = project(context, self.references)
        with self.assertRaisesRegex(ContractError, "^LINKED_DATA_BUDGET"):
            project(
                context, self.references, max_bytes=sum(map(len, bundle.values())) - 1
            )
        stale_reference = {**self.references[0], "revision": "sha256:" + "0" * 64}
        with self.assertRaisesRegex(ContractError, "^LINKED_DATA_SELECTION"):
            project(context, [stale_reference])
        clock[0] = datetime(2100, 1, 1, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ContractError, "^SESSION_EXPIRED"):
            project(context, self.references)
        clock[0] = fixed
        bindings = json.loads(self.config.read_text())
        bindings["revoked_sessions"].append(context.session["id"])
        write_json(self.config, bindings)
        with self.assertRaisesRegex(ContractError, "^SESSION_REVOKED"):
            project(context, self.references)

    def test_unknown_policy_and_denied_metadata_do_not_change_the_bundle(self):
        before = project(self.context, self.references)
        directory = self.root / "personal"
        hidden = add_knowledge(
            directory, "unknown-policy-canary", "DENIED-POLICY-CANARY"
        )
        hidden["scope"] = local_scope()
        hidden["scope"]["policy"]["revision"] = "sha256:" + "f" * 64
        hidden["content"]["path"] = "../must-not-probe.md"
        write_json(directory / ".garden/knowledge/unknown-policy-canary.json", hidden)
        self.assertEqual(before, project(self.context, self.references))
