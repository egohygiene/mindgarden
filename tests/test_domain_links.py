"""Read only previously reviewed cross-domain synapses in a fictional Garden."""

import shutil
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.bindings import garden_fingerprint
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import domain_links_payload
from mindgarden.domain.contracts import ContractRegistry, canonical_json, read_object
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from tests import test_local_vault
from tests.consultation_fixture import cli
from tests.support_v1 import (
    FIXTURES,
    add_knowledge,
    add_source,
    reference,
    write_json,
    write_session,
)


class DomainLinksTests(unittest.TestCase):
    def setUp(self):
        test_local_vault.LocalVaultTests.setUp(self)
        self.garden = self.workspace / ".garden"
        self.session = self.root / "session.json"
        source = add_source(
            self.workspace, b"Fictional lamp purchase for stage lighting.\n"
        )
        sha = source["artifact"]["sha256"]
        self.citation = {
            "source": reference(source["garden"], source["id"], sha),
            "locator": "artifact",
            "content_sha256": sha,
        }
        for identity, domain in (
            ("receipt", "documents"),
            ("expense", "finance"),
            ("lighting", "projects"),
        ):
            row = add_knowledge(
                self.workspace, identity, body=f"Fictional {identity}.\n"
            )
            row.update(domains=[domain], title=identity)
            write_json(self.garden / f"knowledge/{identity}.json", row)
        for target, origin in (("expense", "explicit"), ("lighting", "curated")):
            edge = read_object(FIXTURES / "synapse.json")
            edge.update(
                id="supports-" + target,
                garden="synthetic-garden",
                type="supports",
                directed=True,
                source=reference("synthetic-garden", "receipt"),
                target=reference("synthetic-garden", target),
                status="active",
                review=row["review"],
                evidence=[self.citation],
            )
            edge["x-relationship-origin"] = origin
            write_json(self.garden / f"synapses/{edge['id']}.json", edge)
        self.edge = self.garden / "synapses/supports-lighting.json"
        self.renew()

    def renew(self, **changes):
        session = write_session(self.session, self.configuration, writable=None)
        write_json(self.session, {**session, **changes})
        self.context = QueryContext.load(self.configuration, self.session)

    def query(self, left="documents", right="projects", **kwargs):
        return domain_links_payload(self.context, left, right, **kwargs)

    def test_cli_one_document_supports_two_contexts_and_preserves_direction(self):
        before = garden_fingerprint(self.workspace)
        result = cli(
            [
                "graph",
                "--local-config",
                str(self.configuration),
                "--scope",
                str(self.session),
                "--between-domains",
                "projects",
                "documents",
            ]
        )
        self.assertEqual(result, self.query())
        self.assertEqual(ContractRegistry().errors(result, "domain-links"), [])
        [project] = result["links"]
        [expense] = self.query(right="finance")["links"]
        self.assertEqual(project["source"], expense["source"])
        self.assertEqual(project["source"]["id"], "receipt")
        self.assertEqual(project["target"]["id"], "lighting")
        self.assertEqual(project["type"], "supports")
        self.assertTrue(project["directed"])
        self.assertEqual(project["origin"], "curated")
        self.assertEqual(expense["origin"], "explicit")
        self.assertEqual(project["evidence"], expense["evidence"])
        self.assertEqual(project["evidence"], [self.citation])
        self.assertEqual(project["review"]["state"], "approved")
        self.assertEqual(self.query("finance", "projects")["links"], [])
        self.assertEqual(before, garden_fingerprint(self.workspace))
        self.assertNotIn(b"Fictional lamp", canonical_json(result))
        bad = deepcopy(result)
        bad["links"][0]["evidence"][0]["source"]["revision"] = None
        self.assertTrue(ContractRegistry().errors(bad, "domain-links"))

    def test_review_preserves_inference_and_observation_time_and_rejects_invalid_metadata(
        self,
    ):
        edge = read_object(self.edge)
        self.assertIsNone(self.query()["links"][0]["observed_at"])
        edge["x-relationship-origin"] = "inferred"
        edge["x-relationship-observed-at"] = "2026-10-01T08:00:00Z"
        edge["x-unrelated"] = "private-extra-field"
        write_json(self.edge, edge)
        self.renew()
        [link] = self.query()["links"]
        self.assertEqual(link["origin"], "inferred")
        self.assertEqual(link["observed_at"], edge["x-relationship-observed-at"])
        self.assertNotEqual(link["observed_at"], link["review"]["reviewed_at"])
        self.assertNotIn(b"private-extra-field", canonical_json(link))
        self.renew(budgets={**self.context.session["budgets"], "max_output_bytes": 256})
        with self.assertRaisesRegex(ContractError, "QUERY_BUDGET"):
            self.query()
        for field in ("x-relationship-origin", "x-relationship-observed-at"):
            write_json(self.edge, {**edge, field: "invalid-private-field"})
            self.renew()
            with self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"):
                self.query()

    def test_shared_support_needs_distinct_authorized_targets_and_two_hops(self):
        result = self.query("finance", "projects", depth=2)
        self.assertEqual(ContractRegistry().errors(result, "domain-links"), [])
        self.assertEqual(result["links"], [])
        [pair] = result["shared_support"]
        self.assertEqual(pair["left"]["source"], pair["right"]["source"])
        self.assertEqual(pair["left"]["target"]["id"], "expense")
        self.assertEqual(pair["right"]["target"]["id"], "lighting")
        self.assertEqual(self.query("finance", "projects")["shared_support"], [])
        self.assertEqual(
            self.query("finance", "projects", depth=2, limit=1)["shared_support"], []
        )
        self.renew(budgets={**self.context.session["budgets"], "max_depth": 1})
        self.assertEqual(
            self.query("finance", "projects", depth=2)["shared_support"], []
        )
        self.edge.unlink()
        path = self.garden / "knowledge/expense.json"
        write_json(path, {**read_object(path), "domains": ["finance", "projects"]})
        self.renew()
        self.assertEqual(
            self.query("finance", "projects", depth=2)["shared_support"], []
        )

    def test_rebuild_relocation_and_filename_changes_retain_canonical_ids(self):
        before = self.query()
        copy = self.root / "recovered"
        shutil.copytree(self.garden, copy / ".garden")
        config = read_object(self.configuration)
        config["gardens"][0]["root"] = str(copy)
        write_json(self.configuration, config)
        original = copy / ".garden/synapses/supports-lighting.json"
        original.rename(original.with_name("renamed.json"))
        self.renew()
        self.assertEqual(self.query(), before)
        self.assertEqual(self.query(), before)

    def test_denied_evidence_or_endpoint_adds_no_metadata_or_counts(self):
        self.edge.unlink()
        self.renew()
        before = canonical_json(self.query())
        example = read_object(self.garden / "synapses/supports-expense.json")
        hidden = add_source(self.workspace, b"secret", record_id="hidden-source")
        hidden["scope"] = local_scope("restricted")
        write_json(self.garden / "sources/hidden-source.json", hidden)
        example.update(
            id="hidden-evidence",
            target=reference("synthetic-garden", "lighting"),
            evidence=[
                {
                    **self.citation,
                    "source": reference("synthetic-garden", "hidden-source"),
                }
            ],
        )
        write_json(self.edge, example)
        self.assertEqual(canonical_json(self.query()), before)
        denied = add_knowledge(self.workspace, "hidden-note", reviewed=False)
        denied["domains"] = ["projects"]
        write_json(self.garden / "knowledge/hidden-note.json", denied)
        example.update(
            id="hidden-target",
            target=reference("synthetic-garden", "hidden-note"),
            evidence=[self.citation],
        )
        write_json(self.edge, example)
        self.assertEqual(canonical_json(self.query()), before)

    def test_changed_evidence_fails_closed_and_rejected_or_unpinned_links_stay_out(
        self,
    ):
        (self.garden / "sources/synthetic-source.txt").write_bytes(b"Changed evidence")
        with self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"):
            self.query()
        (self.garden / "sources/synthetic-source.txt").write_bytes(
            b"Fictional lamp purchase for stage lighting.\n"
        )
        edge = read_object(self.edge)
        edge["x-relationship-origin"] = "inferred"
        edge["review"]["state"] = "rejected"
        edge["status"] = "proposed"
        write_json(self.edge, edge)
        with self.assertRaisesRegex(ContractError, "SESSION_REVISION"):
            self.query()
        self.renew()
        self.assertEqual(self.query()["links"], [])
        self.assertEqual(read_object(self.edge), edge)
        edge["review"]["state"] = "approved"
        edge["status"] = "active"
        edge["evidence"][0]["source"]["revision"] = None
        write_json(self.edge, edge)
        self.renew()
        self.assertEqual(self.query()["links"], [])

    def test_session_permissions_limits_and_revocation(self):
        for grant in ("graph", "evidence"):
            self.renew(projections=[grant])
            with self.assertRaisesRegex(ContractError, "PROJECTION_DENIED"):
                self.query()
        path = self.garden / "knowledge/expense.json"
        write_json(path, {**read_object(path), "domains": ["finance", "projects"]})
        self.renew()
        self.assertEqual(len(self.query()["links"]), 2)
        first = self.query(limit=1)
        self.assertEqual(first["links"][0]["target"]["id"], "expense")
        self.renew(budgets={**self.context.session["budgets"], "max_results": 1})
        self.assertEqual(self.query(limit=100)["links"], first["links"])
        with self.assertRaisesRegex(ContractError, "QUERY_SELECTION"):
            self.query("finance", "finance")
        with self.assertRaisesRegex(ContractError, "QUERY_BUDGET"):
            self.query(limit=0)
        write_json(
            self.configuration,
            {
                **read_object(self.configuration),
                "revoked_sessions": ["synthetic-session"],
            },
        )
        with self.assertRaisesRegex(ContractError, "SESSION_REVOKED"):
            self.query()
