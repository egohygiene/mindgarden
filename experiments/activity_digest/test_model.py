"""Deterministic, scoped digest and continuation checks over authored fixtures."""

from dataclasses import replace
import unittest
from unittest.mock import patch

from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.garden import evidence_bytes

from .demo import HIDDEN, SELECTED, fixture, rehearsal
from .model import Grant, apply_read, read_activity


class ActivityDigestTest(unittest.TestCase):
    def setUp(self):
        self.initial, self.later, self.final = fixture()
        self.public = Grant("reader-a", frozenset({SELECTED, HIDDEN}), "public")

    def test_projection_determinism_scope_and_exact_evidence(self):
        captures = (self.initial, self.later, self.final)
        projection = read_activity(captures, self.public).document()
        shuffled = tuple(tuple(reversed(capture)) for capture in captures)
        self.assertEqual(
            canonical_json(read_activity(shuffled, self.public).document()),
            canonical_json(projection),
        )
        self.assertEqual(projection["scope"]["execution"], "offline")
        self.assertEqual(projection["scope"]["publication"], "never-exportable")
        self.assertEqual([row["id"] for row in projection["repositories"]], [SELECTED])
        row = next(row for row in projection["activity"] if row["id"] == "pull-stable")
        evidence = self.later[1].evidence()
        self.assertEqual(row["evidence"]["source"], evidence.source)
        self.assertEqual(row["evidence"]["revision"], evidence.revision)
        self.assertEqual(row["evidence"]["locator"], "artifact")
        self.assertEqual(
            row["evidence"]["sha256"],
            digest_bytes(
                evidence_bytes(self.later[1].source_bytes(), evidence.locator)
            ),
        )
        self.assertEqual(
            row["represented_revision"], self.later[1].represented_revision
        )
        self.assertNotIn(b"canary", canonical_json(projection))
        self.assertNotIn(HIDDEN.encode(), canonical_json(projection))
        self.assertLessEqual(len(projection["recent"]), 8)

    def test_repeated_observation_is_a_noop_and_private_changes_do_not_advance_cursor(
        self,
    ):
        captures = (self.initial,)
        initial = read_activity(captures, self.public)
        updated = read_activity(
            (*captures, self.initial, (self.later[2],)),
            self.public,
            initial.batch.cursor,
        )
        self.assertEqual(updated.document()["changes"], [])
        self.assertEqual(updated.batch.cursor, initial.batch.cursor)
        self.assertEqual(apply_read(initial, updated), initial)

    def test_excluded_bad_rows_do_not_change_the_visible_baseline_or_cursor(self):
        normal = read_activity((self.initial,), self.public)
        hidden_repository = self.initial[1]
        hidden_activity = self.initial[4]
        malformed = replace(hidden_repository, id="incompatible ID", kind="unknown")
        polluted = (*self.initial, hidden_repository, hidden_activity, malformed)
        read = read_activity((polluted,), self.public)
        self.assertEqual(
            canonical_json(read.document()), canonical_json(normal.document())
        )
        no_op = read_activity((polluted,), self.public, normal.batch.cursor)
        self.assertEqual(no_op.document()["changes"], [])
        self.assertEqual(no_op.batch.cursor, normal.batch.cursor)
        narrower = replace(self.public, repositories=frozenset({SELECTED}))
        self.assertEqual(
            read_activity((polluted,), narrower),
            read_activity((self.initial,), narrower),
        )
        with self.assertRaisesRegex(ValueError, "Invalid fictional capture identity"):
            read_activity((polluted,), replace(self.public, visibility="personal"))

    def test_partial_and_unavailable_coverage_preserve_older_evidence(self):
        partial = read_activity((self.initial, self.later), self.public).document()
        self.assertEqual(partial["repositories"][0]["label"], "Renamed example project")
        self.assertEqual(partial["repositories"][0]["state"], "partial")
        rows = {row["id"]: row for row in partial["activity"]}
        self.assertEqual(rows["issue-stable"]["state"], "open")
        self.assertEqual(
            rows["issue-stable"]["observed_at"], self.initial[2].observed_at
        )
        self.assertEqual(rows["pull-stable"]["state"], "merged")
        final = read_activity(
            (self.initial, self.later, self.final), self.public
        ).document()
        self.assertEqual(final["repositories"][0]["state"], "unavailable")
        self.assertEqual(len(final["activity"]), len(partial["activity"]))
        self.assertEqual(
            next(row for row in final["activity"] if row["id"] == "issue-stable")[
                "state"
            ],
            "closed",
        )

    def test_replay_matches_a_fresh_build_and_measures_transferred_bytes(self):
        with patch(
            "socket.socket",
            side_effect=AssertionError("Provider access is unavailable."),
        ):
            result = rehearsal()
        self.assertTrue(result["comparison"]["same_scope_replay_matches_rebuild"])
        self.assertTrue(result["comparison"]["second_reader_rebuilt_same_records"])
        self.assertLess(
            result["comparison"]["incremental_bytes"],
            result["comparison"]["full_bytes"],
        )
        self.assertTrue(
            all(
                item["receipt"]["status"] == "committed"
                for item in result["changes"]["changes"]
            )
        )

    def test_cursor_from_missing_or_wrong_history_receives_new_baseline(self):
        initial = read_activity((self.initial, self.later), self.public)
        missed = read_activity(
            (self.initial, self.final), self.public, initial.batch.cursor
        )
        self.assertIsNotNone(missed.batch.checkpoint)
        self.assertEqual(missed, read_activity((self.initial, self.final), self.public))
        other_client = replace(self.public, consumer="reader-b")
        independent = read_activity(
            (self.initial, self.later), other_client, initial.batch.cursor
        )
        self.assertIsNotNone(independent.batch.checkpoint)
        self.assertEqual(
            independent.document()["activity"], initial.document()["activity"]
        )
        self.assertNotEqual(independent.batch.cursor.scope, initial.batch.cursor.scope)

    def test_revoked_access_and_reclassified_evidence_need_fresh_authority(self):
        initial = read_activity((self.initial,), self.public)
        with self.assertRaisesRegex(
            PermissionError, "Current digest grant is unavailable"
        ):
            read_activity((self.initial,), None, initial.batch.cursor)
        personal = replace(self.public, visibility="personal")
        approved = read_activity((self.initial, self.later), personal)
        self.assertIn(b"Private change canary", canonical_json(approved.document()))
        downgraded = read_activity(
            (self.initial, self.later), self.public, approved.batch.cursor
        )
        self.assertIsNotNone(downgraded.batch.checkpoint)
        self.assertNotIn(b"canary", canonical_json(downgraded.document()))
        narrowed = replace(self.public, repositories=frozenset({HIDDEN}))
        result = read_activity((self.initial,), narrowed, initial.batch.cursor)
        self.assertEqual(result.document()["activity"], [])
        self.assertEqual(result.document()["repositories"], [])
        restricted = replace(self.initial[2], visibility="restricted")
        relabeled = read_activity(
            (self.initial, (restricted,)), self.public, initial.batch.cursor
        )
        self.assertIsNotNone(relabeled.batch.checkpoint)
        self.assertNotIn(b"issue-stable", canonical_json(relabeled.document()))

    def test_changed_or_incomplete_receipts_cannot_advance_the_local_checkpoint(self):
        initial = read_activity((self.initial,), self.public)
        update = read_activity(
            (self.initial, self.later, self.final), self.public, initial.batch.cursor
        )
        short = replace(
            update,
            batch=replace(
                update.batch,
                events=update.batch.events[:-1],
                receipts=update.batch.receipts[:-1],
            ),
        )
        with self.assertRaisesRegex(ValueError, "history is incomplete"):
            apply_read(initial, short)
        receipt = replace(update.batch.receipts[0], order=0)
        corrupted = replace(
            update,
            batch=replace(update.batch, receipts=(receipt, *update.batch.receipts[1:])),
        )
        with self.assertRaisesRegex(ValueError, "history differs"):
            apply_read(initial, corrupted)
        with self.assertRaisesRegex(
            ValueError, "differs from the current authorized state"
        ):
            apply_read(initial, replace(update, state_sha256="0" * 64))
        invalid_base = replace(
            initial,
            batch=replace(
                initial.batch,
                checkpoint=replace(initial.batch.checkpoint, state=()),
            ),
        )
        with self.assertRaisesRegex(ValueError, "does not match its checkpoint"):
            apply_read(invalid_base, update)
        replayed = apply_read(initial, update)
        with self.assertRaisesRegex(ValueError, "history differs"):
            apply_read(replayed, update)


if __name__ == "__main__":
    unittest.main()
