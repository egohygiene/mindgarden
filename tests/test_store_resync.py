"""Selected synthetic sources must agree across every local resync projection."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from mindgarden.domain.contracts import canonical_json
from tests.consultation_fixture import cli
from tests.store_resync_fixture import run_demo


class StoreResyncTests(unittest.TestCase):
    def test_selected_capture_refresh_and_clean_rebuild_agree(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary) / "synthetic proof"
            report = run_demo(root)
            self.assertEqual(report["capture"]["provider_reads"], 4)
            self.assertEqual(report["stores"]["reviewed_records"], 2)
            self.assertEqual(report["stores"]["typed_edges"], 1)
            self.assertEqual(report["private_pilot"], "not performed")
            self.assertEqual(report["parity"]["pre_refresh_projections"], "refused-under-renewed-authority")
            self.assertEqual(report["parity"]["refreshed_vs_clean_rebuild"], "byte-identical-JSON-and-logical-backup")
            self.assertTrue((root / "capture-1/capture.zip").is_file())
            self.assertTrue((root / "capture-2/capture.zip").is_file())
            # The link has its own citation, independent of the two endpoint sources.
            args = ["graph", "--between-domains", "financial-records", "business-records",
                    "--scope", str(root / "refreshed-session.json"), "--local-config"]
            restored = cli([*args, str(root / "clean-bindings.json")])
            self.assertEqual(restored, cli([*args, str(root / "bindings.json")]))
            [link] = restored["links"]
            self.assertEqual(link["relationship"]["id"], "authored-cross-domain-link")
            self.assertEqual(link["origin"], "unspecified")
            self.assertIsNone(link["observed_at"])
            self.assertTrue(link["evidence"][0]["content_sha256"])

    def test_report_is_portable_and_reproducible_across_workspace_locations(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = run_demo(root / "first")
            second = run_demo(root / "different place")
            self.assertEqual(canonical_json(first), canonical_json(second))
            self.assertNotIn(str(root).encode(), canonical_json(first))

    def test_nonempty_or_symlink_workspace_is_rejected_before_capture(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "existing"
            target.mkdir()
            marker = target / "retain.txt"
            marker.write_text("retain")
            with patch("tests.store_resync_fixture.create_capture_fixture", side_effect=AssertionError("Capture opened")):
                with self.assertRaisesRegex(ValueError, "new or empty"):
                    run_demo(target)
                alias = root / "alias"
                alias.symlink_to(target, target_is_directory=True)
                with self.assertRaisesRegex(ValueError, "non-symlink"):
                    run_demo(alias)
            self.assertEqual(marker.read_text(), "retain")
