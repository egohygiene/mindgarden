"""First-pass source access, private proof recovery and expiry without review promotion."""

from copy import deepcopy
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mindgarden.adapters.generated_files import (
    MARKER,
    apply_generated,
    complete_generated,
    verify_generated,
)
from mindgarden.application.bindings import garden_fingerprint
from mindgarden.application.compaction import preview_compaction
from mindgarden.application.compaction_bundles import (
    plan_compaction_bundle,
    run_compaction_bundle,
)
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import search_payload
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.application.source_evidence import resolve_source_evidence
from mindgarden.domain.contracts import ContractRegistry, canonical_json, digest_bytes
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.cli import main
from tests.compaction_fixture import FIXTURES, capture_fixture, create_fixture, cli
from tests.support_v1 import write_json, write_session


class SourceCompactionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.fixture = capture_fixture(self.root)
        self.plan = json.loads((FIXTURES / "source-only-plan.json").read_text())
        self.citation = self.plan["nodes"][0]["statements"][0]["evidence"][0]
        self.path = self.root / "session.json"
        self.session = write_session(self.path, self.fixture["configuration"])
        self.session.update(
            request_scope=local_scope(publication="never-exportable"),
            source_grants=[self.citation["source"]],
        )
        self.session["projections"].append("source-evidence")
        self.session["budgets"]["max_context_bytes"] = 32768
        self.refresh()
        self.before = garden_fingerprint(self.fixture["garden"])
        self.original = self.fixture["archive"].read_bytes()
        self.created = datetime.now(timezone.utc).replace(microsecond=0)
        self.created_at = self.created.isoformat().replace("+00:00", "Z")

    def refresh(self):
        self.session = bind_session_revisions(
            self.fixture["configuration"], self.session
        )
        write_json(self.path, self.session)
        self.context = QueryContext.load(self.fixture["configuration"], self.path)

    def preview(self):
        return preview_compaction(self.context, self.plan, source_only=True)

    def test_first_summary_needs_no_knowledge_anchor_and_grants_no_approval(self):
        self.assertEqual(
            list((self.fixture["garden"] / ".garden/knowledge").glob("*.json")), []
        )
        with self.assertRaisesRegex(ContractError, "EVIDENCE_UNAVAILABLE"):
            preview_compaction(self.context, self.plan)
        report = self.preview()
        self.assertEqual(report, self.preview())
        self.assertEqual(report["metrics"]["exact_citations_verified"], 1)
        self.assertEqual(report["evidence"][0]["authorization"], "session-source-grant")
        self.assertEqual(report["evidence"][0]["source_review"]["state"], "unreviewed")
        self.assertEqual(
            report["selected"][0]["statements"][0]["epistemic_state"], "proposed"
        )
        self.assertEqual(search_payload(self.context, "evidence")["results"], [])
        self.assertEqual(self.before, garden_fingerprint(self.fixture["garden"]))
        self.assertEqual(self.original, self.fixture["archive"].read_bytes())

    def test_ungranted_exact_revision_is_denied_before_source_bodies_are_opened(self):
        citation = deepcopy(self.citation)
        citation["source"]["id"] = "denied-canary-source"
        with patch.object(
            self.context, "snapshots", side_effect=AssertionError("Body opened")
        ):
            with self.assertRaisesRegex(ContractError, "SOURCE_GRANT") as error:
                resolve_source_evidence(self.context, **citation)
        self.assertNotIn("denied-canary", str(error.exception))
        citation = deepcopy(self.citation)
        citation["source"]["revision"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ContractError, "SOURCE_GRANT"):
            resolve_source_evidence(self.context, **citation)

    def test_cli_denies_mixed_grants_before_opening_any_source_body(self):
        denied = deepcopy(self.citation)
        denied["source"]["id"] = "zz-denied-canary-source"
        self.plan["nodes"][1]["statements"][0]["evidence"].append(denied)
        self.assertLess(canonical_json(self.citation), canonical_json(denied))
        authored = self.root / "mixed-grants-plan.json"
        write_json(authored, self.plan)

        with (
            patch.object(
                QueryContext, "snapshots", side_effect=AssertionError("Source bodies opened")
            ),
            redirect_stdout(StringIO()) as output,
            redirect_stderr(StringIO()) as errors,
        ):
            status = main(
                [
                    "compaction",
                    "preview",
                    "--source-only",
                    "--input",
                    str(authored),
                    "--local-config",
                    str(self.fixture["configuration"]),
                    "--scope",
                    str(self.path),
                    "--diagnostic-format",
                    "json",
                ]
            )
        self.assertEqual(status, 3)
        self.assertEqual(output.getvalue(), "")
        report = json.loads(errors.getvalue())
        self.assertEqual(report["diagnostics"][0]["code"], "SOURCE_GRANT")
        self.assertNotIn("denied-canary", errors.getvalue())
        self.assertNotIn(str(self.root), errors.getvalue())

    def test_source_only_preview_resolves_unique_citations_in_one_bounded_batch(self):
        other = next(
            citation
            for source in self.fixture["imported"]["inputs"]["normalized_sources"]
            for citation in source["evidence"]
            if citation["source"] != self.citation["source"]
        )
        self.session["source_grants"].append(other["source"])
        self.plan["nodes"][1]["statements"][0]["evidence"].insert(0, other)
        self.refresh()

        with patch.object(
            self.context, "snapshots", wraps=self.context.snapshots
        ) as snapshots:
            report = self.preview()
        snapshots.assert_called_once_with()
        self.assertEqual(report["metrics"]["exact_citations_verified"], 2)
        self.assertEqual(
            [{field: item[field] for field in self.citation} for item in report["evidence"]],
            sorted([self.citation, other], key=canonical_json),
        )
        self.assertEqual(self.preview(), report)

        # Keep both source grants within budget, then request a third exact span.
        entire_source = {
            "source": self.citation["source"],
            "locator": "artifact",
            "content_sha256": self.citation["source"]["revision"].removeprefix("sha256:"),
        }
        self.plan["nodes"][1]["statements"][0]["evidence"].append(entire_source)
        self.session["budgets"]["max_candidates"] = 2
        self.refresh()
        with (
            patch.object(
                self.context, "snapshots", side_effect=AssertionError("Source bodies opened")
            ),
            self.assertRaisesRegex(ContractError, "SOURCE_GRANT"),
        ):
            self.preview()
        self.assertEqual(self.before, garden_fingerprint(self.fixture["garden"]))
        self.assertEqual(self.original, self.fixture["archive"].read_bytes())

    def test_missing_capability_public_networked_and_stale_grants_fail_closed(self):
        original = deepcopy(self.session)
        for change in ("capability", "public", "networked", "stale", "duplicate"):
            self.session = deepcopy(original)
            if change == "capability":
                self.session["projections"].remove("source-evidence")
            if change == "public":
                self.session["request_scope"] = local_scope("public")
            if change == "networked":
                self.session["execution"] = "networked"
            if change == "stale":
                self.session["source_grants"][0]["revision"] = "sha256:" + "0" * 64
            if change == "duplicate":
                self.session["source_grants"].append(
                    deepcopy(self.session["source_grants"][0])
                )
            with self.subTest(change=change), self.assertRaises(ContractError):
                self.refresh()

    def test_source_only_hierarchy_cannot_promote_knowledge_or_publication(self):
        for layer in ("durable-knowledge", "context", "publication-candidate"):
            plan = deepcopy(self.plan)
            plan["nodes"][1]["layer"] = layer
            with (
                self.subTest(layer=layer),
                self.assertRaisesRegex(ContractError, "COMPACTION_SOURCE_REVIEW"),
            ):
                preview_compaction(self.context, plan, source_only=True)
        plan = deepcopy(self.plan)
        plan["curation_plan_sha256"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "COMPACTION_SOURCE_REVIEW"):
            preview_compaction(self.context, plan, source_only=True)
        plan = deepcopy(self.plan)
        plan["nodes"][1]["statements"][0]["epistemic_state"] = "decided"
        with self.assertRaisesRegex(ContractError, "COMPACTION_SOURCE_REVIEW"):
            preview_compaction(self.context, plan, source_only=True)

    def test_cli_scope_authors_only_explicit_private_source_grants(self):
        grants = self.root / "source-grants.json"
        write_json(grants, {"source_grants": self.session["source_grants"]})
        args = [
            "scope",
            "--local-config",
            str(self.fixture["configuration"]),
            "--session-id",
            "source-only-cli",
            "--readable-garden",
            "synthetic-garden",
            "--allowed-visibility",
            "personal",
            "--projection",
            "context",
            "--projection",
            "source-evidence",
            "--source-grants",
            str(grants),
            "--publication-authority",
            "never-exportable",
            "--expires-at",
            "2099-01-01T00:00:00Z",
        ]
        session = cli(args)
        self.assertEqual(session["source_grants"], self.session["source_grants"])
        self.assertEqual(session["allowed_review_states"], ["approved"])
        self.assertEqual(
            session["request_scope"], local_scope(publication="never-exportable")
        )

    def test_reviewed_hierarchy_can_be_preserved_without_applying_its_curation(self):
        fixture = create_fixture(self.root / "reviewed")
        before = garden_fingerprint(fixture["garden"])
        preview, files = plan_compaction_bundle(
            fixture["context"],
            fixture["plan"],
            self.created_at,
            curation=fixture["curation"],
        )
        self.assertEqual(preview["bundle"]["input_mode"], "reviewed-evidence")
        self.assertIn("curation.json", files)
        self.assertEqual(len(preview["report"]["manifest"]["nodes"]), 13)
        self.assertEqual(before, garden_fingerprint(fixture["garden"]))

    def test_corrupted_source_and_wrong_span_hash_invalidate_proof(self):
        citation = deepcopy(self.citation)
        citation["content_sha256"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"):
            resolve_source_evidence(self.context, **citation)
        digest = self.citation["source"]["revision"].removeprefix("sha256:")
        blob = self.root / "vault/objects/sha256" / digest[:2] / digest
        blob.chmod(0o600)
        blob.write_bytes(b"Synthetic corrupt normalized evidence")
        with self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"):
            self.preview()

    def test_bundle_destination_cannot_share_a_source_vault(self):
        destination = self.root / "vault/derived"
        with self.assertRaisesRegex(ContractError, "FEDERATION_OUTPUT"):
            run_compaction_bundle(
                Namespace(
                    local_config=self.fixture["configuration"],
                    scope=self.path,
                    output_directory=destination,
                )
            )
        self.assertFalse(destination.exists())

    def test_cli_create_repeat_check_stale_digest_and_conflict_preserve_originals(self):
        plan_path = self.root / "source-plan.json"
        write_json(plan_path, self.plan)
        output = self.root / "proof"
        args = [
            "compaction",
            "build",
            "--input",
            str(plan_path),
            "--local-config",
            str(self.fixture["configuration"]),
            "--scope",
            str(self.path),
            "--source-only",
            "--created-at",
            self.created_at,
            "--output-directory",
            str(output),
        ]
        preview = cli(args)
        self.assertFalse(output.exists())
        self.assertEqual(
            cli([*args, "--apply", "--plan-digest", preview["plan_sha256"]])["status"],
            "created",
        )
        self.assertEqual(
            cli([*args, "--apply", "--plan-digest", preview["plan_sha256"]])["status"],
            "verified-no-op",
        )
        self.assertEqual(cli([*args, "--check"])["status"], "verified-no-op")
        bundle = json.loads((output / "bundle.json").read_text())
        self.assertEqual(ContractRegistry().errors(bundle, "compaction-bundle"), [])
        self.assertEqual(bundle["input_mode"], "source-grant")
        self.assertEqual((output / "manifest.json").stat().st_mode & 0o777, 0o600)
        self.assertEqual(output.stat().st_mode & 0o777, 0o700)
        self.assertEqual(
            bundle["manifest_sha256"],
            digest_bytes((output / "manifest.json").read_bytes()),
        )
        bad = self.root / "stale"
        with self.assertRaisesRegex(ContractError, "GENERATED_PLAN_STALE"):
            p, files = plan_compaction_bundle(
                self.context, self.plan, self.created_at, source_only=True
            )
            apply_generated(
                bad,
                files,
                "0" * 64,
                p["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=lambda: None,
            )
        self.assertFalse(bad.exists())
        (output / "report.json").write_bytes(b"Synthetic occupied output")
        with self.assertRaisesRegex(ContractError, "GENERATED_CONFLICT"):
            apply_generated(
                output,
                files,
                p["plan_sha256"],
                p["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=lambda: None,
            )
        self.assertEqual(self.before, garden_fingerprint(self.fixture["garden"]))
        self.assertEqual(self.original, self.fixture["archive"].read_bytes())

    def saved_proof(self):
        plan_path = self.root / "source-plan.json"
        write_json(plan_path, self.plan)
        preview, files = plan_compaction_bundle(
            self.context, self.plan, self.created_at, source_only=True
        )
        output = self.root / "proof"
        digest = preview["plan_sha256"]
        apply_generated(
            output,
            files,
            digest,
            digest,
            check_live=self.context.check_live,
            verify_inputs=lambda: None,
        )
        return Namespace(
            local_config=self.fixture["configuration"],
            scope=self.path,
            input=plan_path,
            created_at=self.created_at,
            output_directory=output,
            curation_plan=None,
            source_only=True,
            apply=False,
            check=True,
        ), complete_generated(files, digest)

    def test_cli_check_never_recreates_a_removed_bundle(self):
        arguments, expected = self.saved_proof()
        destination = arguments.output_directory
        retained = self.root / "retained-proof"
        is_dir = Path.is_dir

        def move_after_probe(path):
            present = is_dir(path)
            if path == destination and present:
                path.rename(retained)
            return present

        # Isolate the check's existence probe after destination preflight. A
        # concurrent move preserves the original and must not authorize writes.
        with (
            patch(
                "mindgarden.application.compaction_bundles.export_destination",
                return_value=destination,
            ),
            patch.object(Path, "is_dir", move_after_probe),
            redirect_stdout(StringIO()) as output,
            self.assertRaisesRegex(ContractError, "REGISTRY_UNAVAILABLE"),
        ):
            run_compaction_bundle(arguments)
        self.assertFalse(destination.exists())
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(
            {path.name: path.read_bytes() for path in retained.iterdir()}, expected
        )

    def test_cli_check_requires_exact_reviewed_marker_digest(self):
        arguments, expected = self.saved_proof()
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(run_compaction_bundle(arguments), 0)
        self.assertEqual(json.loads(output.getvalue())["status"], "verified-no-op")

        marker = arguments.output_directory / MARKER
        original = json.loads(marker.read_bytes())
        modified = canonical_json({**original, "plan_sha256": "0" * 64})
        marker.write_bytes(modified)
        with self.assertRaisesRegex(ContractError, "GENERATED_CONFLICT"):
            run_compaction_bundle(arguments)
        self.assertEqual(
            {path.name: path.read_bytes() for path in arguments.output_directory.iterdir()},
            {**expected, MARKER: modified},
        )

    def test_preview_cannot_return_proof_after_final_validation_crosses_its_expiry(
        self,
    ):
        expires = self.created + timedelta(
            seconds=self.plan["retention"]["model_context"]["ttl_seconds"]
        )
        self.context.clock = lambda: expires - timedelta(seconds=1)
        ensure_output = self.context.ensure_output

        def expire_during_final_validation(content):
            ensure_output(content)
            if "bundle" in json.loads(content):
                self.context.clock = lambda: expires

        with (
            patch.object(
                self.context,
                "ensure_output",
                side_effect=expire_during_final_validation,
            ),
            self.assertRaisesRegex(ContractError, "COMPACTION_EXPIRED"),
        ):
            plan_compaction_bundle(
                self.context, self.plan, self.created_at, source_only=True
            )

    def test_cli_check_cannot_report_valid_when_proof_expires_after_saved_verification(
        self,
    ):
        arguments, expected = self.saved_proof()
        expires = self.created + timedelta(
            seconds=self.plan["retention"]["model_context"]["ttl_seconds"]
        )
        self.context.clock = lambda: expires - timedelta(seconds=1)
        destination = arguments.output_directory
        mtimes = {path.name: path.stat().st_mtime_ns for path in destination.iterdir()}

        def expire_after_verification(*args, **kwargs):
            verify_generated(*args, **kwargs)
            self.context.clock = lambda: expires

        with (
            patch.object(QueryContext, "load", return_value=self.context),
            patch(
                "mindgarden.application.compaction_bundles.verify_generated",
                side_effect=expire_after_verification,
            ),
            redirect_stdout(StringIO()) as output,
            self.assertRaisesRegex(ContractError, "COMPACTION_EXPIRED"),
        ):
            run_compaction_bundle(arguments)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(
            {path.name: path.read_bytes() for path in destination.iterdir()}, expected
        )
        self.assertEqual(
            {path.name: path.stat().st_mtime_ns for path in destination.iterdir()},
            mtimes,
        )
        self.assertEqual(self.before, garden_fingerprint(self.fixture["garden"]))
        self.assertEqual(self.original, self.fixture["archive"].read_bytes())

    def test_build_preview_accounting_includes_entire_report_and_inventory(self):
        preview, _ = plan_compaction_bundle(
            self.context, self.plan, self.created_at, source_only=True
        )
        preview_size = len(canonical_json(preview))
        report_size = len(canonical_json(preview["report"]))
        # The authored detail ceiling is itself printed in the report. Keep
        # room for its decimal width to change without reaching the boundary.
        ceiling = (preview_size + report_size) // 2
        for boundary in ("model-context", "detail-profile", "session-context"):
            with self.subTest(boundary=boundary):
                plan = deepcopy(self.plan)
                if boundary == "model-context":
                    plan["retention"]["model_context"]["max_bytes"] = ceiling
                elif boundary == "detail-profile":
                    plan["retention"]["detail_budgets"][plan["budget_profile"]]["max_bytes"] = ceiling
                else:
                    self.session["budgets"]["max_context_bytes"] = ceiling
                    self.refresh()
                with self.assertRaisesRegex(ContractError, "COMPACTION_BUDGET"):
                    plan_compaction_bundle(
                        self.context, plan, self.created_at, source_only=True
                    )

    def test_build_projection_accounts_for_complete_owned_bundle(self):
        preview, files = plan_compaction_bundle(
            self.context, self.plan, self.created_at, source_only=True
        )
        owned = complete_generated(files, preview["plan_sha256"])
        ceiling = sum(map(len, owned.values())) - 1
        self.assertLess(len(canonical_json(preview)), ceiling)
        self.assertLessEqual(sum(map(len, files.values())), ceiling)
        self.session["budgets"]["max_output_bytes"] = ceiling
        self.refresh()
        with self.assertRaisesRegex(ContractError, "QUERY_BUDGET"):
            plan_compaction_bundle(
                self.context, self.plan, self.created_at, source_only=True
            )

        self.session["budgets"]["max_output_bytes"] += 1
        self.refresh()
        plan_compaction_bundle(self.context, self.plan, self.created_at, source_only=True)

    def test_expiry_revocation_and_changed_inputs_reject_without_deleting_old_proof(
        self,
    ):
        preview, files = plan_compaction_bundle(
            self.context, self.plan, self.created_at, source_only=True
        )
        output = self.root / "proof"
        apply_generated(
            output,
            files,
            preview["plan_sha256"],
            preview["plan_sha256"],
            check_live=self.context.check_live,
            verify_inputs=lambda: None,
        )
        lifetime = self.plan["retention"]["model_context"]["ttl_seconds"]
        self.context.clock = lambda: self.created + timedelta(seconds=lifetime)
        with self.assertRaisesRegex(ContractError, "COMPACTION_EXPIRED"):
            plan_compaction_bundle(
                self.context, self.plan, self.created_at, source_only=True
            )
        self.context.clock = lambda: self.created + timedelta(seconds=1)
        changed = deepcopy(self.plan)
        changed["nodes"][1]["rationale"] = (
            "A changed authored interpretation needs a new review."
        )
        new, _ = plan_compaction_bundle(
            self.context, changed, self.created_at, source_only=True
        )
        self.assertNotEqual(new["plan_sha256"], preview["plan_sha256"])
        config = json.loads(self.fixture["configuration"].read_text())
        config["revoked_sessions"] = [self.session["id"]]
        write_json(self.fixture["configuration"], config)
        with self.assertRaisesRegex(ContractError, "SESSION_REVOKED"):
            plan_compaction_bundle(
                self.context, self.plan, self.created_at, source_only=True
            )
        self.assertEqual(
            (output / "manifest.json").read_bytes(), files["manifest.json"]
        )
        self.assertEqual(self.original, self.fixture["archive"].read_bytes())

    def test_interrupted_creation_retains_inspectable_partial_and_requires_new_destination(
        self,
    ):
        preview, files = plan_compaction_bundle(
            self.context, self.plan, self.created_at, source_only=True
        )
        output = self.root / "partial"
        calls = 0

        def interrupt():
            nonlocal calls
            calls += 1
            if calls == 3:
                raise ContractError("SYNTHETIC_INTERRUPTION: stop after one output")

        with self.assertRaisesRegex(ContractError, "SYNTHETIC_INTERRUPTION"):
            apply_generated(
                output,
                files,
                preview["plan_sha256"],
                preview["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=interrupt,
            )
        self.assertEqual(len(list(output.iterdir())), 1)
        with self.assertRaisesRegex(ContractError, "GENERATED_CONFLICT"):
            apply_generated(
                output,
                files,
                preview["plan_sha256"],
                preview["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=lambda: None,
            )
        recovered = self.root / "recovered"
        self.assertTrue(
            apply_generated(
                recovered,
                files,
                preview["plan_sha256"],
                preview["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=lambda: None,
            )
        )
        self.assertEqual(self.before, garden_fingerprint(self.fixture["garden"]))


if __name__ == "__main__":
    unittest.main()
