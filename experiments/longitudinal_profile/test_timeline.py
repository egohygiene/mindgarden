"""Synthetic longitudinal views preserve approved evidence and uncertainty."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.adapters.filesystem import FilesystemVault
from mindgarden.application.query import QueryContext
from mindgarden.domain.contracts import canonical_json
from mindgarden.domain.validation import ContractError

from .fixture import DENIED_CANARY, create_fixture, knowledge_reference
from .timeline import TimelineEntry, build_timeline


class TimelineTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.fixture = create_fixture(Path(directory.name).resolve())

    def context(self, group):
        return QueryContext.load(
            self.fixture["configuration"], self.fixture["session_paths"][group]
        )

    def entry(self, record_id, **overrides):
        record = self.fixture["timeline_facts"][record_id]
        topic = "coverage" if record_id.startswith("personal") else "clinic-check-in"
        return TimelineEntry(**{"topic": topic, **record, **overrides})

    def test_capture_and_verification_do_not_advance_effective_history(self):
        original = self.entry("personal-coverage-original")
        correction = self.entry(
            "personal-coverage-digest",
            published_on="2026-02-17",
            retrieved_on="2026-02-18",
        )
        context = self.context("personal")
        february = build_timeline(context, [correction, original], as_of="2026-02-21")
        self.assertEqual(february["states"][0]["current"], original.reference)
        self.assertEqual(
            [row["state"] for row in february["entries"]], ["effective", "future"]
        )
        march = build_timeline(context, [correction, original], as_of="2026-03-01")
        self.assertEqual(march["states"][0]["current"], correction.reference)
        self.assertEqual(
            [row["state"] for row in march["entries"]], ["superseded", "effective"]
        )
        self.assertEqual(march["entries"][1]["supersedes"], [original.reference])
        self.assertIsNone(march["entries"][0]["published_on"])
        self.assertEqual(march["entries"][1]["published_on"], "2026-02-17")
        self.assertEqual(march["entries"][1]["retrieved_on"], "2026-02-18")
        self.assertEqual(
            march["entries"][0]["sources"],
            [self.fixture["citations"]["personal-original"]],
        )
        self.assertEqual(
            canonical_json(march),
            canonical_json(
                build_timeline(context, [original, correction], as_of="2026-03-01")
            ),
        )
        april = build_timeline(context, [correction, original], as_of="2026-04-01")
        self.assertEqual(april["states"][0]["status"], "stale")
        self.assertIsNone(april["states"][0]["current"])
        self.assertEqual(
            [row["state"] for row in april["entries"]], ["superseded", "stale"]
        )

    def test_two_independent_claims_remain_ambiguous_despite_capture_order(self):
        first = self.entry(
            "companion-checkin-digest",
            effective_end="2026-03-11",
            fresh_through="2026-03-10",
        )
        second = self.entry(
            "companion-checkin-printed",
            effective_end="2026-03-11",
            fresh_through="2026-03-10",
        )
        first = replace(
            first,
            reference=self.fixture["records"]["companion-checkin-digest"]["claims"][0],
        )
        second = replace(
            second,
            reference=self.fixture["records"]["companion-checkin-printed"]["claims"][0],
        )
        context = self.context("companion")
        result = build_timeline(context, [second, first], as_of="2026-03-10")
        state = result["states"][0]
        self.assertEqual(state["status"], "ambiguous")
        self.assertIsNone(state["current"])
        self.assertEqual(state["candidates"], [first.reference, second.reference])
        self.assertTrue(all(row["sources"] for row in result["entries"]))
        next_day = build_timeline(context, [first, second], as_of="2026-03-11")
        self.assertEqual(next_day["states"][0]["status"], "unknown")
        self.assertEqual(
            [row["state"] for row in next_day["entries"]], ["historical", "historical"]
        )

    def test_unknown_dates_or_synthesis_do_not_create_a_current_assertion(self):
        original = self.entry("personal-coverage-original")
        context = self.context("personal")
        for entry in (
            replace(original, effective_start=None),
            replace(original, classification="synthesis"),
            replace(original, verified_on=None, fresh_through=None),
            replace(original, fresh_through=None),
        ):
            with self.subTest(entry=entry):
                result = build_timeline(context, [entry], as_of="2026-02-01")
                self.assertEqual(result["states"][0]["status"], "unknown")
                self.assertIsNone(result["states"][0]["current"])

    def test_denied_members_unreviewed_rows_and_missing_exact_pins_are_silent(self):
        allowed = self.entry("personal-coverage-original")
        other_member = self.entry(
            "companion-checkin-digest",
            effective_end="denied-date",
            supersedes=({"garden": "denied-relation"},),
        )
        unreviewed = TimelineEntry(
            "hidden-topic",
            knowledge_reference(self.fixture["records"]["denied-draft"]),
            "reported-observation",
            "denied-capture",
        )
        wrong_revision = replace(
            allowed,
            topic="unavailable-pin",
            reference={**allowed.reference, "revision": "sha256:" + "0" * 64},
        )
        filtered_links = replace(
            allowed,
            supersedes=(
                {
                    "garden": "profile-companion",
                    "id": "unavailable-pin",
                    "revision": "denied-revision",
                },
                unreviewed.reference,
            ),
        )
        context = self.context("personal")
        result = build_timeline(
            context,
            [filtered_links, other_member, unreviewed, wrong_revision],
            as_of="2026-03-10",
        )
        self.assertEqual(result, build_timeline(context, [allowed], as_of="2026-03-10"))
        for value in (
            DENIED_CANARY,
            "profile-companion",
            "hidden-topic",
            "unavailable-pin",
        ):
            self.assertNotIn(value.encode(), canonical_json(result))
        with patch.object(
            context, "snapshots", side_effect=AssertionError("Unauthorized body read")
        ):
            empty = build_timeline(
                context, [other_member, unreviewed, wrong_revision], as_of="2026-03-10"
            )
        self.assertEqual(empty["entries"], [])
        self.assertEqual(empty["states"], [])

    def test_malformed_interval_and_forged_supersession_are_rejected(self):
        original = self.entry("personal-coverage-original")
        correction = self.entry("personal-coverage-digest")
        context = self.context("personal")
        with self.assertRaisesRegex(ContractError, "TIMELINE_DATE"):
            build_timeline(
                context,
                [replace(original, effective_end="2025-12-31")],
                as_of="2026-03-11",
            )
        backwards = replace(original, supersedes=(correction.reference,))
        with self.assertRaisesRegex(ContractError, "TIMELINE_SUPERSESSION"):
            build_timeline(context, [correction, backwards], as_of="2026-03-11")

    def test_changed_source_bytes_cannot_support_a_current_entry(self):
        original = self.entry("personal-coverage-original")
        context = self.context("personal")
        with (
            patch.object(
                FilesystemVault, "get", return_value=b"altered synthetic evidence\n"
            ),
            self.assertRaisesRegex(ContractError, "QUERY_INTEGRITY"),
        ):
            build_timeline(context, [original], as_of="2026-02-01")


if __name__ == "__main__":
    unittest.main()
