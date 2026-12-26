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

    def inspect_capture(self, source, filename):
        destination = self.root / filename
        self.invoke([*self.args(source, destination), "--inspect"])
        inventory = json.loads(destination.read_bytes())
        self.assertEqual(
            inventory["schema"], "mindgarden.bookmark-private-inventory/v1"
        )
        return inventory

    def decision(self, record_id, action="keep", **details):
        return {
            "id": record_id,
            "action": action,
            "rationale": "Authored fictional disposition.",
            "public_approval": False,
            "new_title": None,
            "new_folders": None,
            "merge_into": None,
            **details,
        }

    def write_request(self, filename, inventory, decisions, *, reviewed_at):
        path = self.root / filename
        path.write_bytes(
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
                        "reviewed_at": reviewed_at,
                        "rationale": "Authored fictional private cleanup.",
                    },
                    "review_authority": {"kind": "human", "id": "synthetic-reviewer"},
                    "offset": 0,
                    "limit": len(decisions),
                    "decisions": decisions,
                }
            )
        )
        return path

    def preview(self, source, request, filename):
        destination = self.root / filename
        arguments = [*self.args(source, destination), "--request", str(request)]
        self.invoke(arguments)
        return arguments, json.loads(destination.read_bytes())["plan_sha256"]

    def apply_review(self, source, request, filename):
        arguments, digest = self.preview(source, request, filename + "-plan.json")
        output = self.root / filename
        self.invoke(
            [
                *arguments,
                "--apply",
                "--plan-digest",
                digest,
                "--output-directory",
                str(output),
            ]
        )
        return output

    def apply_prior_review(self, *, limit=None, revise=None):
        inventory = self.inspect_capture(self.prior, "original-inventory.json")
        decisions = [self.decision(record["id"]) for record in inventory["records"]]
        if revise is not None:
            revise(decisions)
        request = self.write_request(
            "original-request.json",
            inventory,
            decisions[:limit],
            reviewed_at=PRIOR_TIME,
        )
        output = self.apply_review(self.prior, request, "original-export")
        return inventory, output / "review-receipt.json"

    def prefill_args(self, destination, receipt, *, receipt_digest=None):
        if receipt_digest is None:
            receipt_digest = digest_bytes(receipt.read_bytes())
        return [
            *self.args(self.current, destination),
            "--inspect",
            "--compare-to",
            str(self.prior),
            "--prefill-unchanged",
            "--previous-receipt",
            str(receipt),
            "--prior-receipt-digest",
            receipt_digest,
        ]

    def prefill(self, receipt, filename="prefill.json", *, extra=()):
        destination = self.root / filename
        self.invoke([*self.prefill_args(destination, receipt), *extra])
        self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
        suggestions = json.loads(destination.read_bytes())
        page_digest = suggestions.pop("page_sha256")
        self.assertEqual(digest_bytes(canonical_json(suggestions)), page_digest)
        return {**suggestions, "page_sha256": page_digest}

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
        inventory = self.inspect_capture(self.prior, "original-inventory.json")
        request = self.write_request(
            "request.json",
            inventory,
            [self.decision(inventory["records"][0]["id"])],
            reviewed_at=PRIOR_TIME,
        )
        plan_file = self.root / "original-plan.json"
        _, plan_digest = self.preview(self.prior, request, plan_file.name)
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

    def test_prefill_suggests_only_unchanged_private_keeps_and_requires_new_review(
        self,
    ):
        prior, receipt = self.apply_prior_review()
        current = self.inspect_capture(self.current, "current-inventory.json")
        receipt_bytes = receipt.read_bytes()
        page = self.prefill(receipt)
        self.assertEqual(page["schema"], "mindgarden.bookmark-keep-suggestions/v1")
        self.assertEqual(
            page["inputs"],
            {
                "previous_sha256": prior["source_sha256"],
                "current_sha256": current["source_sha256"],
                "catalog_sha256": current["catalog_sha256"],
                "policy": POLICY_REFERENCE,
                "prior_receipt_sha256": digest_bytes(receipt_bytes),
            },
        )
        self.assertEqual(
            page["review"],
            {
                "state": "unreviewed",
                "reviewers": [],
                "reviewed_at": None,
                "rationale": None,
            },
        )
        self.assertNotIn("review_authority", page)
        self.assertEqual(page["publication"], "never-exportable")
        stable = prior["records"][0]["id"]
        moved, unchanged, added = [record["id"] for record in current["records"]]
        self.assertEqual(unchanged, stable)
        self.assertEqual(page["needs_decision"], [moved, added])
        [suggestion] = page["suggested_decisions"]
        self.assertEqual(suggestion["id"], stable)
        self.assertEqual(suggestion["action"], "keep")
        self.assertFalse(suggestion["public_approval"])
        self.assertIsNone(page["next_offset"])

        raw_plan = self.root / "unreviewed-plan.json"
        self.invoke(
            [
                *self.args(self.current, raw_plan),
                "--request",
                str(self.root / "prefill.json"),
            ],
            expected=ExitCode.CONTRACT,
        )
        self.assertFalse(raw_plan.exists())
        changed = self.decision(
            moved, "rename", new_title="Synthetic newly reviewed title"
        )
        new = self.decision(added, "quarantine")
        assisted_request = self.write_request(
            "assisted-request.json",
            current,
            [changed, suggestion, new],
            reviewed_at=CURRENT_TIME,
        )
        authored_request = self.write_request(
            "authored-request.json",
            current,
            [changed, self.decision(stable), new],
            reviewed_at=CURRENT_TIME,
        )
        assisted = self.apply_review(self.current, assisted_request, "assisted-export")
        authored = self.apply_review(self.current, authored_request, "authored-export")
        for filename in (
            "cleaned-bookmarks.json",
            "cleaned-bookmarks.html",
            "quarantine.json",
        ):
            self.assertEqual(
                (assisted / filename).read_bytes(), (authored / filename).read_bytes()
            )
        self.assertTrue(
            json.loads((assisted / "cleaned-bookmarks.json").read_bytes())[
                "complete_review"
            ]
        )
        self.assertEqual(
            (assisted / "captured-source.zip").read_bytes(), self.current_bytes
        )
        self.assertEqual(
            (receipt.parent / "captured-source.zip").read_bytes(), self.prior_bytes
        )
        self.assertEqual(self.prior.read_bytes(), self.prior_bytes)
        self.assertEqual(self.current.read_bytes(), self.current_bytes)
        self.assertEqual(receipt.read_bytes(), receipt_bytes)

    def test_prefill_paging_is_bound_to_exact_receipt_catalog_and_order(self):
        _, receipt = self.apply_prior_review()
        whole = self.prefill(receipt)
        first = self.prefill(
            receipt, "first-prefill.json", extra=("--change-limit", "1")
        )
        self.assertEqual(first["next_offset"], 1)
        continuation = ("--change-offset", "1", "--queue-digest", first["queue_sha256"])
        rest = self.prefill(receipt, "rest-prefill.json", extra=continuation)
        self.assertEqual(first["queue_sha256"], whole["queue_sha256"])
        self.assertEqual(rest["queue_sha256"], whole["queue_sha256"])
        self.assertIsNone(rest["next_offset"])
        for field in ("suggested_decisions", "needs_decision"):
            self.assertEqual(first[field] + rest[field], whole[field])

        destination = self.root / "stale-prefill.json"
        args = self.prefill_args(destination, receipt)
        receipt_bytes = receipt.read_bytes()
        receipt.write_bytes(receipt_bytes + b"\n")
        diagnostics = self.invoke([*args, *continuation], expected=ExitCode.CONTRACT)
        self.assertIn("BOOKMARK_PREFILL_STALE", diagnostics)
        self.assertFalse(destination.exists())
        receipt.write_bytes(receipt_bytes)
        self.catalog.write_bytes(self.catalog.read_bytes() + b"\n")
        self.invoke([*args, *continuation], expected=ExitCode.CONTRACT)
        self.assertFalse(destination.exists())

    def test_prefill_rejects_an_incomplete_or_unpaired_review_receipt(self):
        _, receipt = self.apply_prior_review(limit=1)
        destination = self.root / "unavailable-prefill.json"
        diagnostics = self.invoke(
            self.prefill_args(destination, receipt), expected=ExitCode.CONTRACT
        )
        self.assertIn("BOOKMARK_PREFILL_RECEIPT", diagnostics)
        self.assertFalse(destination.exists())
        other = self.root / "unrelated-export"
        other.mkdir(mode=0o700)
        detached = other / receipt.name
        detached.write_bytes(receipt.read_bytes())
        detached.chmod(0o600)
        self.invoke(
            self.prefill_args(destination, detached), expected=ExitCode.CONTRACT
        )
        self.assertFalse(destination.exists())

    def test_prefill_leaves_prior_public_approval_in_the_manual_queue(
        self,
    ):
        def public_flag(decisions):
            decisions[0]["public_approval"] = True

        _, receipt = self.apply_prior_review(revise=public_flag)
        page = self.prefill(receipt)
        self.assertEqual(page["suggested_decisions"], [])
        self.assertEqual(len(page["needs_decision"]), len(self.current_records))

    def test_new_exact_duplicate_requires_a_fresh_disposition_for_the_old_bookmark(
        self,
    ):
        _, receipt = self.apply_prior_review()
        current = deepcopy(self.current_records)
        current[-1]["url"] = current[1]["url"]
        self.write_capture(self.current, current)
        page = self.prefill(receipt)
        self.assertEqual(page["suggested_decisions"], [])
        self.assertEqual(len(page["needs_decision"]), len(current))
