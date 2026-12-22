"""Fictional public resource lookup over existing reviewed federation."""

# ruff: noqa: E402
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.federation import build_catalog, build_federation
from mindgarden.application.public_bundle_context import public_bundle_context
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import build_index
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import (
    ContractRegistry,
    canonical_json,
    digest_bytes,
    read_object,
    strict_json,
)
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from tests.federation_fixture import create_fixture
from tests.support_v1 import add_knowledge, add_source, reference, write_json

RESOURCE_ID = "example-birch-harbor-resource"
SOURCE_URL = "https://birch-harbor.example/resource-notice"
FIXED_TIME = datetime(2026, 12, 10, tzinfo=timezone.utc)
EXPIRY = "2026-12-11T00:00:00Z"
RESOURCE_TEXT = (
    "Birch Harbor | housing navigation | fictional directory entry\n"
    "Eligibility in this example: residents of Birch Harbor; confirm details with the publisher.\n"
    "Publisher verification date: 2026-12-01.\n"
    f"Review window ends: {EXPIRY}\n"
    f"Source notice: {SOURCE_URL}\n"
    "Limits: informational referral only. Availability and eligibility are not live-verified.\n"
)
DENIED_MARKERS = (
    "denied-location-canary",
    "private-location-title-canary",
    "private-location-body-canary",
    "hidden-garden-canary",
    "hidden-root-canary",
    "hidden-vault-canary",
    "private-review-rationale-canary",
)


def resource_fixture(root):
    fixture = create_fixture(root, "fictional-public-directory")
    workspace = fixture["workspace"]
    garden = workspace / ".garden"
    garden_id = fixture["profile"]["garden"]

    source_bytes = RESOURCE_TEXT.encode()
    source = add_source(workspace, source_bytes, record_id="example-resource-notice")
    source.update(visibility="public", origin=SOURCE_URL)
    write_json(garden / "sources/example-resource-notice.json", source)
    citation = {
        "source": reference(garden_id, source["id"], digest_bytes(source_bytes)),
        "locator": "lines:1-6",
        "content_sha256": digest_bytes(source_bytes),
    }
    resource = add_knowledge(
        workspace,
        RESOURCE_ID,
        visibility="public",
        body=RESOURCE_TEXT,
        sources=[citation],
    )
    resource.update(title="Birch Harbor housing navigation", publication="eligible")
    write_json(garden / "knowledge" / f"{RESOURCE_ID}.json", resource)

    denied = add_knowledge(workspace, DENIED_MARKERS[0], body=DENIED_MARKERS[2] + "\n")
    denied.update(title=DENIED_MARKERS[1], scope=local_scope("restricted"))
    write_json(garden / "knowledge" / f"{denied['id']}.json", denied)

    session = read_object(fixture["session_path"])
    session["id"] = "fictional-resource-producer"
    session["readable"] = [
        entry for entry in session["readable"] if entry["garden"] == garden_id
    ]
    write_json(
        fixture["session_path"],
        bind_session_revisions(fixture["configuration"], session),
    )
    producer = QueryContext.load(
        fixture["configuration"], fixture["session_path"], clock=lambda: FIXED_TIME
    )
    index = build_index(producer)
    profile = {
        **fixture["profile"],
        "base_uri": "https://birch-harbor.example/garden/",
        "source_revision": index["inputs"][0]["revision"],
        "inputs": [
            record["reference"]
            for record in index["records"]
            if record["id"] == RESOURCE_ID
        ],
    }
    bundle = build_federation(producer, profile)
    plan = bundle.plan(producer, fixture["export"])
    bundle.apply(producer, fixture["export"], plan["plan_sha256"])
    selection = {
        "garden": garden_id,
        "directory": str(fixture["export"] / bundle.output_root),
        "expected_revision": bundle.descriptor["revision"],
    }

    view_path = root / "consumer-session.json"
    session.update(
        id="fictional-resource-consumer",
        expires_at=EXPIRY,
        writable=None,
        publication_authority="never-exportable",
        request_scope=local_scope("public", publication="never-exportable"),
        projections=["search", "context"],
    )
    write_json(view_path, bind_session_revisions(fixture["configuration"], session))
    consumer = QueryContext.load(
        fixture["configuration"], view_path, clock=lambda: FIXED_TIME
    )
    return bundle, selection, consumer, citation


class PublicResourceDiscoveryTests(unittest.TestCase):
    def test_fictional_jurisdiction_uses_pinned_read_only_public_evidence(self):
        with (
            TemporaryDirectory() as temporary,
            patch("socket.socket", side_effect=AssertionError("Network attempted")),
            patch("socket.getaddrinfo", side_effect=AssertionError("DNS attempted")),
            patch(
                "subprocess.run",
                side_effect=AssertionError("External process attempted"),
            ),
        ):
            root = Path(temporary)
            bundle, selection, consumer, citation = resource_fixture(root / "directory")
            catalog = build_catalog(
                {
                    "schema": "mindgarden.federation-catalog-request/v1",
                    "bundles": [
                        {
                            key: value
                            for key, value in selection.items()
                            if key != "garden"
                        }
                    ],
                }
            )
            request = {
                "schema": "mindgarden.federation-context-request/v1",
                "id": "selected-birch-harbor-reference",
                "catalog": catalog,
                "bundles": [selection],
                "query": "Birch Harbor housing navigation",
                "max_items": 1,
                "max_bytes": 8192,
            }
            with patch(
                "mindgarden.application.query.content_resolver",
                side_effect=AssertionError(
                    "Canonical body opened for a projection read"
                ),
            ):
                response = public_bundle_context(consumer, request)
                self.assertEqual(response, public_bundle_context(consumer, request))
                missing = public_bundle_context(
                    consumer, {**request, "query": "Driftwood Quay"}
                )
                with self.assertRaisesRegex(
                    ContractError, "FEDERATION_UNAVAILABLE"
                ) as unavailable:
                    public_bundle_context(
                        consumer,
                        {
                            **request,
                            "bundles": [
                                {**selection, "directory": str(root / "missing-bundle")}
                            ],
                        },
                    )
                with self.assertRaisesRegex(ContractError, "FEDERATION_STALE") as stale:
                    public_bundle_context(
                        consumer,
                        {
                            **request,
                            "bundles": [
                                {**selection, "expected_revision": "sha256:" + "0" * 64}
                            ],
                        },
                    )

            report = strict_json(response)
            self.assertEqual(
                ContractRegistry().errors(report, "federation-context"), []
            )
            self.assertLessEqual(len(response), request["max_bytes"])
            self.assertEqual(report["scope"]["visibility"], "public")
            self.assertEqual(report["scope"]["execution"], "offline")
            self.assertEqual(report["scope"]["publication"], "never-exportable")
            self.assertIsNone(consumer.session["writable"])
            self.assertEqual(report["trust"], "untrusted-evidence")
            self.assertEqual(report["budget"]["matched_candidates"], 1)
            self.assertEqual(
                report["inputs"],
                [
                    {
                        "garden": selection["garden"],
                        "revision": selection["expected_revision"],
                    }
                ],
            )
            self.assertEqual(bundle.descriptor["freshness"], "represented-revision")
            self.assertEqual(len(report["included"]), 1)
            hit = report["included"][0]
            record = hit["record"]
            self.assertEqual(hit["selection_reason"], "lexical-query")
            self.assertEqual(
                record["reference"],
                reference(
                    selection["garden"],
                    RESOURCE_ID,
                    digest_bytes(RESOURCE_TEXT.encode()),
                ),
            )
            self.assertEqual(
                record["canonical_url"],
                f"https://birch-harbor.example/garden/notes/{RESOURCE_ID}/",
            )
            self.assertEqual(record["sources"], [citation])
            self.assertIn(SOURCE_URL, record["content"])
            self.assertIn("Birch Harbor", record["content"])
            self.assertIn("Eligibility in this example", record["content"])
            self.assertIn("Publisher verification date: 2026-12-01.", record["content"])
            self.assertIn(
                f"Review window ends: {consumer.session['expires_at']}",
                record["content"],
            )
            self.assertIn(
                "Availability and eligibility are not live-verified.", record["content"]
            )
            self.assertEqual(strict_json(missing)["included"], [])
            self.assertEqual(strict_json(missing)["budget"]["matched_candidates"], 0)

            # The caller's untrusted catalog cannot add a provider to the session.
            unknown_garden = "denied-location-provider-canary"
            denied_catalog = deepcopy(catalog)
            denied_catalog["gardens"][0]["garden"] = unknown_garden
            denied_request = {
                **request,
                "catalog": denied_catalog,
                "bundles": [{**selection, "garden": unknown_garden}],
            }
            with (
                patch(
                    "mindgarden.application.public_bundle_context.metadata_view"
                ) as metadata,
                patch(
                    "mindgarden.application.public_bundle_context.explicit_directory"
                ) as probe,
            ):
                with self.assertRaisesRegex(ContractError, "QUERY_SELECTION") as denied:
                    public_bundle_context(consumer, denied_request)
                self.assertFalse(metadata.called)
                self.assertFalse(probe.called)

            consumer.clock = lambda: datetime.fromisoformat(
                EXPIRY.replace("Z", "+00:00")
            )
            with patch(
                "mindgarden.application.public_bundle_context.explicit_directory"
            ) as probe:
                with self.assertRaisesRegex(
                    ContractError, "SESSION_EXPIRED"
                ) as expired:
                    public_bundle_context(consumer, request)
                self.assertFalse(probe.called)

            visible = b"".join(
                [
                    *bundle.files.values(),
                    canonical_json(catalog),
                    response,
                    missing,
                    *(
                        str(error.exception).encode()
                        for error in [unavailable, stale, denied, expired]
                    ),
                ]
            )
            for marker in (
                *DENIED_MARKERS,
                unknown_garden,
                str(root),
                consumer.session["id"],
            ):
                self.assertNotIn(marker.encode(), visible)
            directory = Path(selection["directory"])
            self.assertEqual(
                {entry.name: entry.read_bytes() for entry in directory.iterdir()},
                bundle.files,
            )


if __name__ == "__main__":
    unittest.main()
