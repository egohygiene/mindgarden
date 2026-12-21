"""Authored observations, exact dependencies, missed-event reconciliation and safe apply."""

from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from mindgarden.application.dependency_builds import plan_build, reconcile_build
from mindgarden.adapters.generated_files import (
    MARKER,
    apply_generated,
    verify_generated,
)
from mindgarden.adapters.registry_files import MAX_CONTROL_BYTES, read_control
from mindgarden.domain.contracts import canonical_json, read_object
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.cli import main
from tests import dependency_fixture as fixture
from tests.support_v1 import create_garden, write_json, write_session


class DependencyBuildTests(unittest.TestCase):
    def setUp(self):
        fixture.setup(self)

    def test_full_reconciliation_changes_only_declared_consumers_without_events(self):
        before = plan_build(self.context, self.request)
        original_objects = self.vault.audit()["objects"]
        fixture.update(self)
        after = plan_build(self.context, self.request)
        states = {
            r["id"]: r["state"]
            for r in reconcile_build(after, before.manifest)["outputs"]
        }
        self.assertEqual(
            states,
            {
                "professional-profile": "stale",
                "agent-context": "stale",
                "unrelated-view": "current",
            },
        )
        self.assertEqual(
            before.files["unrelated-view.json"], after.files["unrelated-view.json"]
        )
        self.assertTrue(
            all(item in self.vault.audit()["objects"] for item in original_objects)
        )
        self.assertFalse(after.manifest["canonical_evidence"])
        self.assertEqual(
            reconcile_build(after, after.manifest)["outputs"][0]["state"], "current"
        )

    def test_same_inputs_have_identical_manifests_and_renderer_is_replaceable(self):
        first = plan_build(self.context, self.request)
        self.assertEqual(
            first.document(), plan_build(self.context, self.request).document()
        )
        custom = plan_build(
            self.context,
            self.request,
            renderer=lambda records, contract: (
                (
                    json.dumps(
                        {
                            "schema": "mindgarden.reviewed-record-view/v1",
                            "trust": "source-data-only",
                            "records": records,
                        },
                        sort_keys=True,
                        separators=(",", ":"),
                    )
                    + "\n"
                ).encode(),
                "json",
            ),
        )
        self.assertNotEqual(
            first.files["agent-context.json"], custom.files["agent-context.json"]
        )
        self.assertEqual(
            first.manifest["projections"][0]["dependencies"],
            custom.manifest["projections"][0]["dependencies"],
        )

    def test_reconciliation_validates_prior_manifest_and_compares_exact_entries(self):
        current = plan_build(self.context, self.request)
        modified = deepcopy(current.manifest)
        entry = modified["projections"][0]
        entry["artifact"]["size_bytes"] += 1
        reconciled = reconcile_build(current, modified)["outputs"]
        self.assertEqual(reconciled[0]["id"], entry["id"])
        self.assertEqual(reconciled[0]["state"], "stale")
        self.assertTrue(all(item["state"] == "current" for item in reconciled[1:]))

        malformed = deepcopy(current.manifest)
        malformed["projections"][0]["artifact"] = {"path": "historical-canary.md"}
        duplicate = deepcopy(current.manifest)
        duplicate["projections"].append(deepcopy(duplicate["projections"][0]))
        for case, previous in (("malformed", malformed), ("duplicate", duplicate)):
            with self.subTest(case=case):
                with self.assertRaisesRegex(
                    ContractError, "BUILD_INCOMPATIBLE"
                ) as failure:
                    reconcile_build(current, previous)
                self.assertNotIn("historical-canary", str(failure.exception))

    def test_denied_selection_unknown_policy_and_lower_scope_fail_without_leaks(self):
        original = deepcopy(self.request)
        self.request["outputs"][0]["records"] = ["denied-garden/denied-canary"]
        with self.assertRaisesRegex(ContractError, "BUILD_INPUT") as diagnostic:
            plan_build(self.context, self.request)
        self.assertNotIn("denied-canary", str(diagnostic.exception))
        self.request = deepcopy(original)
        self.request["outputs"][0]["scope"] = local_scope(
            "public", publication="publishable"
        )
        with self.assertRaisesRegex(ContractError, "BUILD_SCOPE"):
            plan_build(self.context, self.request)
        self.request = deepcopy(original)
        self.request["outputs"][0]["scope"]["policy"]["id"] = "unknown"
        with self.assertRaises(ContractError):
            plan_build(self.context, self.request)

    def test_observation_review_evidence_and_staleness_are_not_inferred(self):
        original = deepcopy(self.request)
        for mutate in (
            lambda o: o.update(state="proposed"),
            lambda o: o["evidence"][0].update(content_sha256="0" * 64),
            lambda o: o.update(stale_after="2000-01-01T00:00:00Z"),
        ):
            self.request = deepcopy(original)
            mutate(self.request["outputs"][0]["observations"][0])
            with self.assertRaises(ContractError):
                plan_build(self.context, self.request)

    def test_cli_preview_apply_replay_and_source_change_invalidate_review(self):
        path = self.root / "request.json"
        path.write_bytes(canonical_json(self.request))
        output = self.root / "derived"
        args = [
            "build-projections",
            "--local-config",
            str(self.configuration),
            "--scope",
            str(self.session_path),
            "--input",
            str(path),
        ]
        with redirect_stdout(io.StringIO()) as preview:
            self.assertEqual(main(args), 0)
        digest = json.loads(preview.getvalue())["plan_sha256"]
        apply = args + [
            "--apply",
            "--output-directory",
            str(output),
            "--plan-digest",
            digest,
        ]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(apply), 0)
            self.assertEqual(main(apply), 0)
        fixture.update(self)
        path.write_bytes(canonical_json(self.request))
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(apply), 3)
        self.assertEqual(
            json.loads((output / "projection-dependencies.json").read_text())["schema"],
            "mindgarden.projection-dependencies/v1",
        )

    def test_unknown_existing_outputs_are_never_overwritten(self):
        plan = plan_build(self.context, self.request)
        output = self.root / "human"
        output.mkdir(mode=0o700)
        (output / "notes.txt").write_text("preserve")
        with self.assertRaisesRegex(ContractError, "GENERATED_CONFLICT"):
            apply_generated(
                output,
                plan.files,
                plan.document()["plan_sha256"],
                plan.document()["plan_sha256"],
                check_live=self.context.check_live,
                verify_inputs=lambda: None,
            )
        self.assertEqual((output / "notes.txt").read_text(), "preserve")

    def save_projection(self):
        request_path = self.root / "reviewed-build.json"
        write_json(request_path, self.request)
        args = [
            "build-projections",
            "--local-config",
            str(self.configuration),
            "--scope",
            str(self.session_path),
            "--input",
            str(request_path),
            "--select-output",
            "agent-context",
        ]
        target = self.root / "historical-projection"
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(args), 0)
        digest = json.loads(output.getvalue())["plan_sha256"]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(
                main(
                    args
                    + [
                        "--output-directory",
                        str(target),
                        "--apply",
                        "--plan-digest",
                        digest,
                    ]
                ),
                0,
            )
        return args, target, digest

    def check_failure(self, args, target, code):
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as error,
        ):
            self.assertEqual(
                main(args + ["--check", "--output-directory", str(target)]), 3
            )
        self.assertEqual(output.getvalue(), "")
        self.assertIn(code, error.getvalue())
        self.assertNotIn(str(target), error.getvalue())

    def test_check_accepts_relocated_bytes_with_renewed_read_authority(self):
        args, target, old_digest = self.save_projection()
        moved = target.rename(self.root / "moved-projection")
        before = {
            path.name: (path.read_bytes(), path.stat().st_mode, path.stat().st_mtime_ns)
            for path in moved.iterdir()
        }
        configuration = read_object(self.configuration)
        configuration["gardens"][0]["root"] = str(
            self.workspace.rename(self.root / "moved-garden")
        )
        configuration["vaults"][0]["root"] = str(
            self.vault.root.rename(self.root / "moved-vault")
        )
        write_json(self.configuration, configuration)
        renewed = write_session(self.session_path, self.configuration, writable=None)
        self.assertEqual(renewed["readable"], self.context.session["readable"])
        self.check_failure(args + ["--plan-digest", old_digest], moved, "BUILD_OPTIONS")

        with (
            patch(
                "mindgarden.application.dependency_builds.apply_generated",
                side_effect=AssertionError("Write attempted"),
            ),
            patch("socket.socket", side_effect=AssertionError("Network attempted")),
            redirect_stdout(io.StringIO()) as output,
        ):
            self.assertEqual(
                main(args + ["--check", "--output-directory", str(moved)]), 0
            )
        result = json.loads(output.getvalue())
        self.assertEqual(result["status"], "verified-no-op")
        self.assertNotEqual(result["plan_sha256"], old_digest)
        self.assertEqual(json.loads(before[MARKER][0])["plan_sha256"], old_digest)
        self.assertEqual(
            before,
            {
                path.name: (
                    path.read_bytes(),
                    path.stat().st_mode,
                    path.stat().st_mtime_ns,
                )
                for path in moved.iterdir()
            },
        )
        for path in (target, self.workspace, self.vault.root):
            self.assertFalse(path.exists())

    def test_check_refuses_missing_extra_and_corrupt_artifacts_without_repair(self):
        args, target, _digest = self.save_projection()
        absent = self.root / "absent-parent" / "absent-bundle"
        self.check_failure(args, absent, "REGISTRY_UNAVAILABLE")
        self.assertFalse(absent.parent.exists())

        marker = (target / MARKER).read_bytes()
        artifact = target / "agent-context.json"
        original = artifact.read_bytes()
        artifact.write_bytes(b"corrupt synthetic output\n")
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(
                main(
                    args
                    + [
                        "--previous-manifest",
                        str(target / "projection-dependencies.json"),
                    ]
                ),
                0,
            )
        self.assertEqual(
            json.loads(output.getvalue())["outputs"][0]["state"], "current"
        )
        self.check_failure(args, target, "GENERATED_CONFLICT")
        self.assertEqual(artifact.read_bytes(), b"corrupt synthetic output\n")
        artifact.unlink()
        self.check_failure(args, target, "GENERATED_CONFLICT")
        self.assertFalse(artifact.exists())

        artifact.write_bytes(original)
        artifact.chmod(0o600)
        extra = target / "unowned.txt"
        extra.write_bytes(b"retain synthetic extra file\n")
        self.check_failure(args, target, "GENERATED_CONFLICT")
        self.assertEqual(extra.read_bytes(), b"retain synthetic extra file\n")
        self.assertEqual((target / MARKER).read_bytes(), marker)

    def test_generated_check_bounds_large_artifact_reads_by_known_current_bytes(self):
        target = self.root / "large-projection"
        member = "synthetic-evidence.json"
        content = canonical_json({"fixture": "x" * MAX_CONTROL_BYTES})
        current = {member: content}
        digest = "1" * 64
        guards = {"check_live": self.context.check_live, "verify_inputs": lambda: None}
        self.assertTrue(apply_generated(target, current, digest, digest, **guards))
        with self.assertRaisesRegex(ContractError, "REGISTRY_BUDGET"):
            read_control(target / member)
        verify_generated(target, current, **guards)

        oversized = content + b"x"
        (target / member).write_bytes(oversized)
        with self.assertRaisesRegex(ContractError, "REGISTRY_BUDGET"):
            verify_generated(target, current, **guards)
        self.assertEqual((target / member).read_bytes(), oversized)

    def test_check_denies_narrowed_and_revoked_authority_before_prior_bundle_read(self):
        args, target, _digest = self.save_projection()
        target = target.rename(self.root / "private-output-path-canary")
        other = self.root / "unrelated-garden"
        create_garden(other, "unrelated-garden")
        configuration = read_object(self.configuration)
        configuration["gardens"].append(
            {"id": "unrelated-garden", "root": str(other), "scope": local_scope()}
        )
        write_json(self.configuration, configuration)
        narrowed = write_session(
            self.session_path,
            self.configuration,
            readable_ids=["unrelated-garden"],
            writable=None,
        )
        with patch(
            "mindgarden.adapters.generated_files.read_control",
            side_effect=AssertionError("Prior read attempted"),
        ):
            self.check_failure(args, target, "BUILD_INPUT")
            configuration["revoked_sessions"] = [narrowed["id"]]
            write_json(self.configuration, configuration)
            self.check_failure(args, target, "SESSION_REVOKED")

    def test_committed_authored_fixture_and_lost_event_golden_match(self):
        root = Path(__file__).parent / "fixtures/dependency-builds"
        self.assertEqual(
            self.request, json.loads((root / "authored-request.json").read_text())
        )
        before = plan_build(self.context, self.request)
        fixture.update(self)
        actual = reconcile_build(
            plan_build(self.context, self.request), before.manifest
        )
        self.assertEqual(
            actual, json.loads((root / "expected-reconciliation.json").read_text())
        )
