"""Private repeat-review checkpoints over authored captured bookmark bundles."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.scope import POLICY_REFERENCE
from mindgarden.interfaces.cli import ExitCode, main
from tests.bookmark_capture_fixture import bundle_members, package


MANIFEST = "CAPTURED-SOURCE.json"
FIXTURE = Path(__file__).parent / "fixtures/bookmarks"
PRIOR_TIME = "2026-11-06T00:00:00Z"
CURRENT_TIME = "2026-11-07T00:00:00Z"


class BookmarkChangesTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.prior = self.root / "prior.zip"
        self.current = self.root / "current.zip"
        self.catalog = self.root / "catalog.json"
        self.catalog.write_bytes((FIXTURE / "catalog.json").read_bytes())
        records = json.loads((FIXTURE / "normalized.json").read_bytes())[
            "bookmark_records"
        ]
        self.prior_records = [records[0], records[2], records[3]]
        moved = deepcopy(records[2])
        moved.update(
            title="Synthetic moved and renamed bookmark",
            url="https://example.test/repeat-review-new-url",
            folder_path=["Synthetic new private location"],
        )
        self.current_records = [moved, records[0], records[4]]
        self.prior_bytes = self.write_capture(
            self.prior, self.prior_records, prior=True
        )
        self.current_bytes = self.write_capture(self.current, self.current_records)

    def write_capture(self, path, records, *, prior=False, manifest_changes=None):
        members = bundle_members(
            records, captured_at=PRIOR_TIME if prior else CURRENT_TIME
        )
        manifest = json.loads(members[MANIFEST])
        if not prior:
            manifest["previous_bundle_sha256"] = digest_bytes(self.prior_bytes)
        if manifest_changes is not None:
            manifest_changes(manifest)
        members[MANIFEST] = canonical_json(manifest)
        payload = package(members)
        path.write_bytes(payload)
        return payload

    def args(self, source, destination):
        return [
            "bookmarks",
            "--classification",
            "personal",
            "--input-format",
            "captured-source-bundle",
            "--input",
            str(source),
            "--catalog",
            str(self.catalog),
            "--plan-file",
            str(destination),
        ]

    def invoke(self, arguments, *, expected=ExitCode.SUCCESS):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            patch("socket.socket", side_effect=AssertionError("Unexpected network")),
            patch(
                "subprocess.run", side_effect=AssertionError("Unexpected subprocess")
            ),
        ):
            self.assertEqual(main(arguments), expected, stderr.getvalue())
        diagnostics = stdout.getvalue() + stderr.getvalue()
        for private in (
            str(self.root),
            "synthetic-profile",
            "example.test",
            "Synthetic bookmark",
            "Synthetic new private location",
            "Synthetic moved and renamed bookmark",
        ):
            self.assertNotIn(private, diagnostics)
        return diagnostics

    def compare(
        self, filename="comparison.json", *, offset=None, limit=None, queue_digest=None
    ):
        destination = self.root / filename
        arguments = [
            *self.args(self.current, destination),
            "--inspect",
            "--compare-to",
            str(self.prior),
        ]
        if offset is not None:
            arguments.extend(["--change-offset", str(offset)])
        if limit is not None:
            arguments.extend(["--change-limit", str(limit)])
        if queue_digest is not None:
            arguments.extend(["--queue-digest", queue_digest])
        self.invoke(arguments)
        self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
        page = json.loads(destination.read_bytes())
        digest = page["page_sha256"]
        payload = {key: value for key, value in page.items() if key != "page_sha256"}
        self.assertEqual(digest, digest_bytes(canonical_json(payload)))
        return page

    def reject(self, *, source=None, extra=(), expected=ExitCode.CONTRACT):
        destination = self.root / "rejected.json"
        diagnostics = self.invoke(
            [
                *self.args(source or self.current, destination),
                "--inspect",
                "--compare-to",
                str(self.prior),
                *extra,
            ],
            expected=expected,
        )
        self.assertFalse(destination.exists())
        return diagnostics

    def test_mixed_changes_keep_exact_evidence_in_a_private_queue(self):
        page = self.compare()
        self.assertEqual(page["schema"], "mindgarden.bookmark-change-queue/v1")
        self.assertEqual(
            page["inputs"]["previous_sha256"], digest_bytes(self.prior_bytes)
        )
        self.assertEqual(
            page["inputs"]["current_sha256"], digest_bytes(self.current_bytes)
        )
        self.assertEqual(
            page["inputs"]["catalog_sha256"], digest_bytes(self.catalog.read_bytes())
        )
        self.assertEqual(page["inputs"]["policy"], POLICY_REFERENCE)
        self.assertEqual(
            page["totals"], {"added": 1, "changed": 1, "missing": 1, "unchanged": 1}
        )
        self.assertEqual(page["offset"], 0)
        self.assertEqual(page["limit"], 25)
        self.assertIsNone(page["next_offset"])
        self.assertEqual(len(page["items"]), 3)
        rows = {row["status"]: row for row in page["items"]}
        self.assertEqual(set(rows), {"added", "changed", "missing"})
        self.assertIsNone(rows["added"]["previous"])
        self.assertIsNone(rows["missing"]["current"])
        changed = rows["changed"]
        self.assertEqual(set(changed["changed_fields"]), {"title", "url", "folders"})
        self.assertEqual(changed["id"], changed["previous"]["id"])
        self.assertEqual(changed["id"], changed["current"]["id"])
        self.assertEqual(changed["previous"]["url"], "https://example.test/move")
        self.assertEqual(
            changed["current"]["url"], "https://example.test/repeat-review-new-url"
        )
        self.assertNotEqual(
            changed["previous"]["evidence"]["sha256"],
            changed["current"]["evidence"]["sha256"],
        )
        for record, source in (
            (changed["previous"], self.prior_bytes),
            (changed["current"], self.current_bytes),
        ):
            evidence = record["evidence"]
            with ZipFile(io.BytesIO(source)) as archive:
                original = evidence["original_selector"]["member"]
                self.assertEqual(
                    digest_bytes(archive.read(original)), evidence["sha256"]
                )
                self.assertEqual(
                    json.loads(archive.read(original))["url"], record["url"]
                )
        self.assertEqual(self.prior.read_bytes(), self.prior_bytes)
        self.assertEqual(self.current.read_bytes(), self.current_bytes)
        self.assertEqual(
            {path.name for path in self.root.iterdir()},
            {
                "catalog.json",
                "prior.zip",
                "current.zip",
                "comparison.json",
            },
        )

    def test_pages_reassemble_the_same_queue_and_replaying_one_is_idempotent(self):
        whole = self.compare()
        first = self.compare("first.json", limit=2)
        last = self.compare(
            "last.json",
            offset=first["next_offset"],
            limit=2,
            queue_digest=first["queue_sha256"],
        )
        self.assertEqual(first["next_offset"], 2)
        self.assertIsNone(last["next_offset"])
        self.assertEqual(first["items"] + last["items"], whole["items"])
        self.assertEqual(last["offset"], 2)
        for page in (first, last):
            self.assertEqual(page["totals"], whole["totals"])
            self.assertEqual(page["queue_sha256"], whole["queue_sha256"])
            self.assertNotEqual(page["page_sha256"], whole["page_sha256"])
        self.assertEqual(self.compare("first.json", limit=2), first)
        for bounds in (
            ("--change-limit", "0"),
            ("--change-limit", "51"),
            ("--change-offset", "-1"),
        ):
            with self.subTest(bounds=bounds):
                self.reject(extra=bounds)
        self.reject(extra=("--change-offset", "2"))
        self.reject(
            extra=("--change-offset", "3", "--queue-digest", first["queue_sha256"])
        )
        self.reject(extra=("--queue-digest", "a" * 64))
        first_file = self.root / "first.json"
        original = first_file.read_bytes()
        self.invoke(
            [
                *self.args(self.current, first_file),
                "--inspect",
                "--compare-to",
                str(self.prior),
                "--change-limit",
                "3",
            ],
            expected=ExitCode.CONTRACT,
        )
        self.assertEqual(first_file.read_bytes(), original)

    def test_changed_catalog_or_snapshot_invalidates_a_paging_digest(self):
        first = self.compare(limit=1)
        continuation = (
            "--change-offset",
            str(first["next_offset"]),
            "--queue-digest",
            first["queue_sha256"],
        )
        catalog = self.catalog.read_bytes()
        self.catalog.write_bytes(catalog + b"\n")
        self.reject(extra=continuation)
        self.catalog.write_bytes(catalog)
        updated = deepcopy(self.current_records)
        updated[0]["title"] = "Synthetic third captured title"
        self.write_capture(self.current, updated)
        self.reject(extra=continuation)

    def test_repacked_observation_with_unchanged_content_has_an_empty_review_queue(
        self,
    ):
        repacked = deepcopy(self.prior_records)
        for record in repacked:
            record["captured_at"] = CURRENT_TIME
        self.current_bytes = self.write_capture(self.current, repacked)
        self.assertNotEqual(self.prior_bytes, self.current_bytes)
        page = self.compare()
        self.assertEqual(
            page["totals"], {"added": 0, "changed": 0, "missing": 0, "unchanged": 3}
        )
        self.assertEqual(page["items"], [])
        self.assertIsNone(page["next_offset"])

    def test_wrong_lineage_incomplete_capture_and_snapshot_local_identity_fail_closed(
        self,
    ):
        def snapshot_local(manifest):
            manifest["units"][0]["identity_basis"] = "snapshot-local"

        def conflicting_observation(manifest):
            manifest["units"][0]["identity"] = "synthetic-conflicting-observed-identity"

        for variant, modify in (
            (
                "wrong predecessor",
                lambda manifest: manifest.update(previous_bundle_sha256="a" * 64),
            ),
            (
                "no predecessor",
                lambda manifest: manifest.update(previous_bundle_sha256=None),
            ),
            (
                "different source",
                lambda manifest: manifest.update(source_id="synthetic-other-bookmarks"),
            ),
            (
                "partial current",
                lambda manifest: manifest.update(
                    status="partial", warnings=["CAPTURE_WARNINGS_PRESENT"]
                ),
            ),
            ("snapshot-local current", snapshot_local),
            ("changed normalized identity", conflicting_observation),
        ):
            with self.subTest(variant=variant):
                self.write_capture(
                    self.current, self.current_records, manifest_changes=modify
                )
                self.reject()
        self.prior_bytes = self.write_capture(
            self.prior,
            self.prior_records,
            prior=True,
            manifest_changes=lambda manifest: manifest.update(
                status="partial", warnings=["CAPTURE_WARNINGS_PRESENT"]
            ),
        )
        self.write_capture(self.current, self.current_records)
        self.reject()

    def test_changed_profile_coverage_and_unverified_capture_fail_closed(self):
        profiles = deepcopy(self.current_records)
        profiles[0]["profile_id"] = "synthetic-another-profile"
        self.write_capture(self.current, profiles)
        self.reject()
        self.current.write_bytes(b"Synthetic private data in an unverified package.")
        self.reject()
        self.current.write_bytes(self.current_bytes)
        self.prior.write_bytes(b"Unverified predecessor.")
        self.reject()

    def test_comparison_requires_private_authority_and_inspect_before_opening_inputs(
        self,
    ):
        output = self.root / "unsupported.json"
        mode = [*self.args(self.current, output), "--compare-to", str(self.prior)]
        with patch.object(Path, "open", side_effect=AssertionError("Source accessed")):
            self.reject(extra=("--classification", "restricted"))
            self.invoke(mode, expected=ExitCode.CONTRACT)
        self.assertFalse(output.exists())

    def test_existing_inventory_does_not_compare_and_old_review_cannot_apply(self):
        inventory_file = self.root / "original-inventory.json"
        prior_args = self.args(self.prior, inventory_file)
        self.invoke([*prior_args, "--inspect"])
        inventory = json.loads(inventory_file.read_bytes())
        self.assertEqual(
            inventory["schema"], "mindgarden.bookmark-private-inventory/v1"
        )
        request = self.root / "request.json"
        request.write_bytes(
            canonical_json(
                {
                    "schema": "mindgarden.bookmark-review-request/v1",
                    "source_sha256": inventory["source_sha256"],
                    "catalog_sha256": inventory["catalog_sha256"],
                    "prior_receipt_sha256": None,
                    "policy": POLICY_REFERENCE,
                    "review": {
                        "state": "approved",
                        "reviewers": ["synthetic-reviewer"],
                        "reviewed_at": PRIOR_TIME,
                        "rationale": "Authored fictional private cleanup.",
                    },
                    "review_authority": {"kind": "human", "id": "synthetic-reviewer"},
                    "offset": 0,
                    "limit": 1,
                    "decisions": [
                        {
                            "id": inventory["records"][0]["id"],
                            "action": "keep",
                            "rationale": "Keep the fictional reference.",
                            "public_approval": False,
                            "new_title": None,
                            "new_folders": None,
                            "merge_into": None,
                        }
                    ],
                }
            )
        )
        plan_file = self.root / "original-plan.json"
        self.invoke([*self.args(self.prior, plan_file), "--request", str(request)])
        plan_digest = json.loads(plan_file.read_bytes())["plan_sha256"]
        self.compare()
        output = self.root / "unapproved-export"
        diagnostics = self.invoke(
            [
                *self.args(self.current, plan_file),
                "--request",
                str(request),
                "--apply",
                "--plan-digest",
                plan_digest,
                "--output-directory",
                str(output),
            ],
            expected=ExitCode.CONTRACT,
        )
        self.assertIn("BOOKMARK_STALE", diagnostics)
        self.assertFalse(output.exists())
