"""Synthetic rollup and reader proofs with an intact committed journal."""

from dataclasses import replace
import unittest
from unittest.mock import patch

from .compaction import Checkpoint, Cursor, Rollups
from .model import Change, Event, Evidence, Store, Writer, apply_changes


class RollupTests(unittest.TestCase):
    def setUp(self):
        self.scope = "synthetic-scope"
        self.writer = Writer(
            "synthetic-writer", self.scope, frozenset({"memo", "note"})
        )
        self.store = Store(self.scope, (self.writer,))
        self.evidence = Evidence(
            "synthetic-source", "sha256:" + "a" * 64, "lines:1-2", "b" * 64
        )

    def append(self, key, value):
        event = Event.create(
            self.store.revision,
            self.writer,
            (self.evidence,),
            "Reviewed synthetic edit",
            (Change(key, value),),
        )
        self.store.commit(event, writer=self.writer.id)
        return event

    def test_default_rollup_catches_up_behind_boundary_without_losing_events(self):
        rollups = Rollups(self.store)
        first = self.append("memo", "Version one")
        behind = rollups.read(scope=self.scope).cursor
        for version in range(2, 16):
            self.append("memo", f"Version {version}")
        self.assertIsNone(rollups.propose())

        self.append("note", "At the boundary")
        boundary = rollups.read(scope=self.scope).cursor
        candidate = rollups.propose()
        self.assertEqual(
            candidate,
            Checkpoint(
                16,
                boundary.revision,
                (("memo", "Version 15"), ("note", "At the boundary")),
            ),
        )
        rollups.activate(candidate)
        following = self.append("note", None)
        latest = self.append("memo", "After the boundary")

        received = rollups.read(behind, scope=self.scope)
        self.assertEqual(received.checkpoint, candidate)
        self.assertEqual(received.events, (following, latest))
        self.assertEqual([receipt.order for receipt in received.receipts], [17, 18])
        state = dict(received.checkpoint.state)
        for event in received.events:
            state = apply_changes(state, event.changes)
        self.assertEqual(state, {"memo": "After the boundary"})
        self.assertEqual(state, self.store.state)
        self.assertEqual(received.cursor, Cursor(self.scope, 18, self.store.revision))

        at_boundary = rollups.read(boundary, scope=self.scope)
        self.assertIsNone(at_boundary.checkpoint)
        self.assertEqual(at_boundary.events, (following, latest))
        after = rollups.read(
            Cursor(self.scope, 17, received.receipts[0].revision), scope=self.scope
        )
        self.assertIsNone(after.checkpoint)
        self.assertEqual(after.events, (latest,))
        self.assertEqual(rollups.read(received.cursor, scope=self.scope).events, ())
        self.assertEqual(self.store.events[0], first)
        self.assertEqual(self.store.receipt(first.id, writer=self.writer.id).order, 1)

    def test_equivalence_gate_and_rollback_preserve_previous_checkpoint(self):
        rollups = Rollups(self.store, interval=2)
        initial_cursor = rollups.read(scope=self.scope).cursor
        for value in ("Version one", "Version two"):
            self.append("memo", value)
        checkpoint_one = rollups.propose()
        rollups.activate(checkpoint_one)
        genesis = rollups.previous
        for value in ("Version three", "Version four"):
            self.append("memo", value)
        stale = rollups.propose()
        self.append("note", "Another reviewed note")
        with self.assertRaisesRegex(ValueError, "fresh, eligible checkpoint"):
            rollups.activate(stale)
        self.assertEqual(rollups.previous, genesis)

        candidate = rollups.propose()
        tampered = replace(candidate, state=(("memo", "Uncommitted value"),))
        with self.assertRaisesRegex(ValueError, "differs from ordered replay"):
            rollups.activate(tampered)
        events, receipts, state, revision = self.store.committed_snapshot()
        with patch.object(
            self.store,
            "committed_snapshot",
            return_value=(events, receipts, dict(tampered.state), revision),
        ):
            with self.assertRaisesRegex(ValueError, "differs from ordered replay"):
                rollups.activate(tampered)
        with patch.object(
            self.store,
            "committed_snapshot",
            return_value=(events, receipts[::-1], state, revision),
        ):
            with self.assertRaisesRegex(
                ValueError, "cannot verify the committed journal"
            ):
                rollups.activate(candidate)
        new_value = "Altered event body"
        altered_event = replace(events[-1], changes=(Change("note", new_value),))
        altered_state = {**state, "note": new_value}
        altered_candidate = replace(
            candidate, state=tuple(sorted(altered_state.items()))
        )
        with patch.object(
            self.store,
            "committed_snapshot",
            return_value=(
                (*events[:-1], altered_event),
                receipts,
                altered_state,
                revision,
            ),
        ):
            with self.assertRaisesRegex(
                ValueError, "cannot verify the committed journal"
            ):
                rollups.activate(altered_candidate)
        self.assertEqual(rollups.active, checkpoint_one)
        self.assertEqual(rollups.previous, genesis)

        rollups.activate(candidate)
        self.assertEqual(rollups.active, candidate)
        self.assertEqual(rollups.previous, checkpoint_one)
        self.assertEqual(rollups.rollback(), checkpoint_one)
        recovered = rollups.read(initial_cursor, scope=self.scope)
        self.assertEqual(recovered.checkpoint, checkpoint_one)
        self.assertEqual(recovered.events, events[2:])
        self.assertEqual(recovered.receipts, receipts[2:])
        self.assertEqual(self.store.events, events)
        self.assertEqual(self.store.revision, revision)
        self.assertEqual(
            self.store.receipt(events[0].id, writer=self.writer.id), receipts[0]
        )
        with self.assertRaisesRegex(ValueError, "no prior rollup checkpoint"):
            rollups.rollback()

    def test_reader_checks_current_authority_and_exact_cursor(self):
        rollups = Rollups(self.store, interval=1)
        self.append("note", "Synthetic scope canary")
        rollups.activate(rollups.propose())
        held_cursor = rollups.read(scope=self.scope).cursor
        alternate = Store(self.scope, (self.writer,))
        alternative_event = Event.create(
            alternate.revision,
            self.writer,
            (self.evidence,),
            "An equivalent value from a different committed event",
            (Change("note", "Synthetic scope canary"),),
        )
        alternate.commit(alternative_event, writer=self.writer.id)
        self.assertEqual(alternate.state, self.store.state)
        self.assertNotEqual(alternate.revision, self.store.revision)
        alternate_cursor = Rollups(alternate).read(scope=self.scope).cursor
        with patch.object(
            self.store, "committed_snapshot", side_effect=AssertionError("Journal read")
        ):
            with self.assertRaisesRegex(
                PermissionError, "^reader scope is unavailable$"
            ):
                rollups.read(held_cursor, scope="revoked-scope")
            with self.assertRaisesRegex(ValueError, "^reader cursor is invalid$"):
                rollups.read(
                    replace(held_cursor, scope="other-scope"), scope=self.scope
                )

        for denied in (
            Cursor(self.scope, -1, self.store.initial_revision),
            Cursor(self.scope, True, held_cursor.revision),
            Cursor(self.scope, 2, held_cursor.revision),
            Cursor(self.scope, 1, self.store.initial_revision),
            Cursor(self.scope, 0, held_cursor.revision),
            alternate_cursor,
        ):
            with self.subTest(order=denied.order):
                with self.assertRaisesRegex(ValueError, "^reader cursor is invalid$"):
                    rollups.read(denied, scope=self.scope)
        for invalid in (0, -1, True):
            with self.subTest(interval=invalid):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    Rollups(self.store, interval=invalid)

    def test_commit_after_sampling_remains_available_as_the_reader_suffix(self):
        rollups = Rollups(self.store, interval=1)
        self.append("memo", "First version")
        candidate = rollups.propose()
        observe = self.store.committed_snapshot

        def observe_before_next_commit():
            sample = observe()
            self.append("memo", "Second version")
            return sample

        with patch.object(
            self.store, "committed_snapshot", side_effect=observe_before_next_commit
        ):
            rollups.activate(candidate)

        received = rollups.read(scope=self.scope)
        self.assertEqual(received.checkpoint, candidate)
        self.assertEqual(received.events, self.store.events[1:])
        self.assertEqual(received.receipts[0].previous_revision, candidate.revision)
        self.assertEqual(received.cursor.revision, self.store.revision)
        self.assertEqual(self.store.state, {"memo": "Second version"})
