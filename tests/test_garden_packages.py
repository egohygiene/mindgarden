"""Offline public package selection and scope regressions for two projects."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import shutil
import stat
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.application.federation import build_catalog
from mindgarden.domain.contracts import ContractRegistry, digest_bytes
from mindgarden.domain.site import SITE_MARKER
from mindgarden.interfaces.cli import main
from tests.portal_fixture import create_portal_fixture
from tests.support_v1 import write_json


class GardenPackageTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        fixture = create_portal_fixture(self.root)
        self.source = fixture["source"]
        descriptor = json.loads(fixture["files"]["garden.json"])
        self.garden = descriptor["garden"]
        self.revision = descriptor["revision"]
        self.original_files = fixture["files"]
        self.pin = digest_bytes(fixture["files"][SITE_MARKER])
        self.lock = self.root / "private" / "project-a.json"
        self.other_lock = self.root / "private" / "project-b.json"
        self.bindings = self.root / "source" / "bindings.json"
        self.scope = self.root / "source" / "session.json"
        self.request_path = self.root / "query.json"

    def invoke(self, args, *, expect_success=True):
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as errors,
        ):
            status = main(args)
        if expect_success:
            self.assertEqual(status, 0, errors.getvalue())
            return json.loads(output.getvalue())
        self.assertNotEqual(status, 0)
        self.assertEqual(output.getvalue(), "")
        self.assertNotIn(str(self.root), errors.getvalue())
        return errors.getvalue()

    def package_args(self, directory=None, pin=None):
        return [
            "--directory",
            str(directory or self.source),
            "--revision",
            self.revision,
            "--manifest-sha256",
            pin or self.pin,
        ]

    def lock_args(self, operation, *, other=False):
        return [
            "garden-package",
            operation,
            "--lock",
            str(self.other_lock if other else self.lock),
            "--project",
            "project-b" if other else "project-a",
        ]

    def apply(self, args):
        preview = self.invoke(args)
        return self.invoke(args + ["--apply", "--plan-digest", preview["plan_sha256"]])

    def changed_rendering(self):
        edition = self.root / "package-second-edition"
        shutil.copytree(self.source, edition)
        marker = edition / SITE_MARKER
        manifest = json.loads(marker.read_bytes())
        manifest["renderer"]["title"] = "Second synthetic rendering"
        write_json(marker, manifest)
        return edition, digest_bytes(marker.read_bytes())

    def query_args(self, directory=None, pin=None, *, other=False):
        directory = directory or self.source
        catalog = build_catalog(
            {
                "schema": "mindgarden.federation-catalog-request/v1",
                "bundles": [
                    {
                        "directory": str(directory),
                        "format": "rendered-site",
                        "expected_revision": self.revision,
                        "expected_manifest_sha256": pin or self.pin,
                    }
                ],
            }
        )
        self.assertEqual(catalog["status"], "complete")
        write_json(
            self.request_path,
            {
                "schema": "mindgarden.federation-context-request/v1",
                "id": "synthetic-package-context",
                "catalog": catalog,
                "bundles": [
                    {
                        "garden": self.garden,
                        "directory": str(directory),
                        "expected_revision": self.revision,
                    }
                ],
                "query": "evidence",
                "max_items": 2,
                "max_bytes": 8192,
            },
        )
        return [
            "federation",
            "query",
            "--local-config",
            str(self.bindings),
            "--scope",
            str(self.scope),
            "--input",
            str(self.request_path),
            "--package-lock",
            str(self.other_lock if other else self.lock),
            "--project",
            "project-b" if other else "project-a",
            "--diagnostic-format",
            "json",
        ]

    def test_two_independent_projects_can_select_update_rollback_remove_and_relocate(
        self,
    ):
        args = self.lock_args("select") + self.package_args()
        edition, second_pin = self.changed_rendering()
        args_second = self.lock_args("select") + self.package_args(edition, second_pin)
        with (
            patch("socket.socket", side_effect=AssertionError("Network attempted")),
            patch("subprocess.run", side_effect=AssertionError("Execution attempted")),
        ):
            package = self.invoke(["garden-package", "inspect", *self.package_args()])
            self.assertEqual(ContractRegistry().errors(package, "garden-package"), [])
            self.assertEqual(package["execution"], "data-only")
            preview = self.invoke(args)
            self.assertEqual(preview, self.invoke(args))
            self.assertFalse(self.lock.parent.exists())
            self.assertTrue(
                self.invoke(
                    args + ["--apply", "--plan-digest", preview["plan_sha256"]]
                )["applied"]
            )
            self.assertEqual(stat.S_IMODE(self.lock.stat().st_mode), 0o600)
            original = self.lock.read_bytes()
            self.assertEqual(self.apply(args)["state"], "unchanged")
            self.assertEqual(self.lock.read_bytes(), original)
            self.apply(self.lock_args("select", other=True) + self.package_args())
            self.assertEqual(self.apply(args_second)["state"], "updated")
            self.assertIn(b"never-exportable", self.lock.read_bytes())
            self.assertNotIn(str(self.root).encode(), self.lock.read_bytes())
            self.assertEqual(
                self.invoke(self.lock_args("list", other=True))["packages"], [package]
            )
            self.assertEqual(
                self.invoke(self.lock_args("list"))["packages"][0]["rendering"][
                    "manifest_sha256"
                ],
                second_pin,
            )
            self.assertEqual(self.apply(args)["state"], "updated")
            self.assertEqual(self.lock.read_bytes(), original)

            relocated = self.root / "relocated-package"
            shutil.copytree(self.source, relocated)
            self.assertEqual(
                self.invoke(
                    ["garden-package", "inspect", *self.package_args(relocated)]
                ),
                package,
            )
            result = self.invoke(self.query_args(relocated))
            self.assertEqual(result["inputs"][0]["package"], package)
            self.assertTrue(result["included"])
            self.assertTrue(
                all(item["record"]["sources"] for item in result["included"])
            )
            self.assertNotIn(str(self.root), json.dumps(result))
            remove = self.lock_args("remove") + ["--garden-id", self.garden]
            self.assertEqual(self.apply(remove)["state"], "removed")
            self.assertEqual(self.apply(remove)["state"], "unchanged")
            self.assertEqual(self.invoke(self.lock_args("list"))["packages"], [])
            self.assertTrue(self.invoke(self.query_args(other=True))["included"])
        self.assertEqual(
            {name: (self.source / name).read_bytes() for name in self.original_files},
            self.original_files,
        )

    def test_changed_package_or_lock_invalidates_preview_and_preserves_source(self):
        args = self.lock_args("select") + self.package_args()
        preview = self.invoke(args)
        edition, second_pin = self.changed_rendering()
        self.apply(self.lock_args("select") + self.package_args(edition, second_pin))
        current = self.lock.read_bytes()
        self.assertIn(
            "PACKAGE_PLAN_STALE",
            self.invoke(
                args + ["--apply", "--plan-digest", preview["plan_sha256"]],
                expect_success=False,
            ),
        )
        self.assertEqual(self.lock.read_bytes(), current)
        wrong_project = self.lock_args("list")[:-1] + ["project-b"]
        self.assertIn("PACKAGE_LOCK", self.invoke(wrong_project, expect_success=False))
        preview = self.invoke(args)
        marker = self.source / SITE_MARKER
        marker.write_bytes(marker.read_bytes() + b"\n")
        with patch(
            "mindgarden.adapters.rendered_federation.read_site",
            side_effect=AssertionError("Bodies opened before checking the marker pin"),
        ):
            self.assertIn(
                "FEDERATION_STALE",
                self.invoke(
                    args + ["--apply", "--plan-digest", preview["plan_sha256"]],
                    expect_success=False,
                ),
            )
        self.assertEqual(self.lock.read_bytes(), current)

    def test_wrong_project_removed_pin_and_revoked_authority_fail_before_package_read(
        self,
    ):
        self.apply(self.lock_args("select") + self.package_args())
        allowed = self.query_args()
        wrong_project = self.query_args(other=True)
        with patch(
            "mindgarden.application.public_bundle_context.read_rendered_bundle",
            side_effect=AssertionError("Unauthorized package opened"),
        ):
            self.assertIn(
                "QUERY_SELECTION", self.invoke(wrong_project, expect_success=False)
            )
            self.apply(self.lock_args("remove") + ["--garden-id", self.garden])
            self.assertIn("QUERY_SELECTION", self.invoke(allowed, expect_success=False))
            self.apply(self.lock_args("select") + self.package_args())
            bindings = json.loads(self.bindings.read_bytes())
            bindings["revoked_sessions"].append(
                json.loads(self.scope.read_bytes())["id"]
            )
            write_json(self.bindings, bindings)
            self.assertIn("SESSION_REVOKED", self.invoke(allowed, expect_success=False))

    def test_query_fails_closed_if_project_selection_changes_after_open(self):
        from mindgarden.adapters.rendered_federation import read_rendered_bundle

        self.apply(self.lock_args("select") + self.package_args())
        arguments = self.query_args()

        def remove_during_read(*args):
            result = read_rendered_bundle(*args)
            self.apply(self.lock_args("remove") + ["--garden-id", self.garden])
            return result

        with patch(
            "mindgarden.application.public_bundle_context.read_rendered_bundle",
            side_effect=remove_during_read,
        ):
            self.assertIn(
                "QUERY_SELECTION", self.invoke(arguments, expect_success=False)
            )


if __name__ == "__main__":
    unittest.main()
