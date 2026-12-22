"""Fictional writer, inbox, and interrupted-delivery protocol tests."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
from threading import Barrier
import unittest
from unittest.mock import patch

from experiments.incremental_updates.model import (
    CASUnavailable,
    Change,
    Event,
    Evidence,
    StaleRevision,
    Store,
    UpdateError,
    WriteConflict,
    Writer,
)


GARDEN = "synthetic-garden"
COMMITTER = "synthetic-committer"
ALICE = Writer("agent-alice", GARDEN, frozenset({"title", "left", "extra"}))
BOB = Writer("agent-bob", GARDEN, frozenset({"title", "right"}))
EVIDENCE = Evidence("synthetic-source", "sha256:" + "a" * 64, "lines:1-1", "b" * 64)


def make_store(*, conditional=True):
    return Store(
        GARDEN,
        (ALICE, BOB),
        supports_cas=conditional,
        committer=None if conditional else COMMITTER,
    )


def update(base, writer, key, value):
    return Event.create(
        base, writer, (EVIDENCE,), "Reviewed fictional change.", (Change(key, value),)
    )


class WriterProtocolTests(unittest.TestCase):
    def test_event_identity_binds_immutable_writer_base_change_and_evidence(self):
        store = make_store()
        event = update(store.revision, ALICE, "title", "New title")
        self.assertEqual(
            event.id, update(store.revision, ALICE, "title", "New title").id
        )
        updated_evidence = replace(EVIDENCE, locator="lines:2-2")
        changed = Event.create(
            store.revision,
            ALICE,
            (updated_evidence,),
            "Reviewed fictional change.",
            (Change("title", "New title"),),
        )
        self.assertNotEqual(changed.id, event.id)
        self.assertNotEqual(
            event.id, update(store.revision, BOB, "title", "New title").id
        )
        self.assertNotEqual(
            event.id, update(store.revision, ALICE, "title", "Different").id
        )
        with self.assertRaises(FrozenInstanceError):
            event.summary = "Rewritten after submission"
        store.commit(event, writer=ALICE.id)
        self.assertNotEqual(
            event.id, update(store.revision, ALICE, "title", "New title").id
        )

    def test_cas_rejects_stale_base_then_retry_only_applies_independent_change(self):
        store = make_store()
        base = store.revision
        left = update(base, ALICE, "left", "One")
        right = update(base, BOB, "right", "Two")
        accepted = store.commit(left, writer=ALICE.id)
        with self.assertRaises(StaleRevision):
            store.commit(right, writer=BOB.id)
        self.assertEqual(store.state, {"left": "One"})
        self.assertIsNone(store.receipt(right.id, writer=BOB.id))

        observed = store.committed_snapshot()
        self.assertEqual(observed[0], (left,))
        self.assertEqual(observed[1], (accepted,))
        extra = update(observed[3], ALICE, "extra", "Another writer moved the head")
        extra_receipt = store.commit(extra, writer=ALICE.id)
        with self.assertRaises(StaleRevision):
            store.retry(right, writer=BOB.id, expected_revision=observed[3])
        self.assertIsNone(store.receipt(right.id, writer=BOB.id))
        receive = store.retry(right, writer=BOB.id, expected_revision=store.revision)
        self.assertEqual(
            store.state,
            {"left": "One", "right": "Two", "extra": "Another writer moved the head"},
        )
        self.assertEqual(store.events, (left, extra, right))
        self.assertTrue(receive.rebased)
        self.assertEqual(receive.base_revision, base)
        self.assertEqual(receive.previous_revision, extra_receipt.revision)
        self.assertEqual(receive.event_id, right.id)
        self.assertEqual(receive.revision, store.revision)
        self.assertLess(extra_receipt.order, receive.order)
        self.assertEqual(store.commit(right, writer=BOB.id), receive)
        self.assertEqual(store.events, (left, extra, right))

    def test_same_key_remains_in_conflict_even_when_the_new_value_matches(self):
        store = make_store()
        base = store.revision
        first = update(base, ALICE, "title", "Reviewed title")
        store.commit(first, writer=ALICE.id)
        for value in ("Reviewed title", "Other title", None):
            with self.subTest(value=value):
                second = update(base, BOB, "title", value)
                with self.assertRaises(StaleRevision):
                    store.commit(second, writer=BOB.id)
                with self.assertRaises(WriteConflict):
                    store.retry(second, writer=BOB.id, expected_revision=store.revision)
                self.assertIsNone(store.receipt(second.id, writer=BOB.id))
        self.assertEqual(store.state, {"title": "Reviewed title"})
        self.assertEqual(store.events, (first,))

    def test_two_parallel_conditional_writers_cannot_both_commit_at_one_base(self):
        store = make_store()
        first = update(store.revision, ALICE, "left", "Left")
        second = update(store.revision, BOB, "right", "Right")
        ready = Barrier(2)

        def submit(event, actor):
            ready.wait(timeout=10)
            try:
                return store.commit(event, writer=actor)
            except StaleRevision:
                return None

        with ThreadPoolExecutor(max_workers=2) as writers:
            alice = writers.submit(submit, first, ALICE.id)
            bob = writers.submit(submit, second, BOB.id)
            attempts = (alice.result(), bob.result())
        receipts = [receipt for receipt in attempts if receipt is not None]
        self.assertEqual(len(receipts), 1)
        self.assertEqual(len(store.events), 1)
        self.assertEqual(receipts[0].event_id, store.events[0].id)
        self.assertEqual(receipts[0].revision, store.revision)
        self.assertEqual(len(store.state), 1)
        lost_event, actor = (
            (first, ALICE.id) if attempts[0] is None else (second, BOB.id)
        )
        retried = store.retry(
            lost_event, writer=actor, expected_revision=store.revision
        )
        self.assertEqual(retried.event_id, lost_event.id)
        self.assertEqual(retried.previous_revision, receipts[0].revision)
        self.assertTrue(retried.rebased)
        self.assertEqual(store.state, {"left": "Left", "right": "Right"})

    def test_no_cas_writers_use_distinct_inboxes_and_one_committer(self):
        store = make_store(conditional=False)
        base = store.revision
        title = update(base, ALICE, "title", "Approved title")
        incompatible = update(base, BOB, "title", "Different title")
        independent = update(base, BOB, "right", "Separate finding")
        with self.assertRaises(CASUnavailable):
            store.commit(title, writer=ALICE.id)
        with self.assertRaises(CASUnavailable):
            store.retry(title, writer=ALICE.id, expected_revision=base)
        pending = store.submit(title, writer=ALICE.id)
        self.assertEqual(store.submit(title, writer=ALICE.id), pending)
        self.assertEqual(pending.event_id, title.id)
        self.assertEqual(pending.status, "pending")
        self.assertIsNone(store.receipt(title.id, writer=ALICE.id))
        store.submit(incompatible, writer=BOB.id)
        store.submit(independent, writer=BOB.id)
        self.assertEqual(store.events, ())
        self.assertEqual(store.revision, base)
        with self.assertRaises(UpdateError):
            store.drain(ALICE.id)
        self.assertEqual(store.state, {})
        committed = store.drain(COMMITTER)
        self.assertEqual(store.events, (title, independent))
        self.assertEqual(
            [item.event_id for item in committed], [title.id, independent.id]
        )
        self.assertEqual(committed[1].previous_revision, committed[0].revision)
        self.assertTrue(committed[1].rebased)
        self.assertEqual(
            store.state, {"title": "Approved title", "right": "Separate finding"}
        )
        self.assertEqual(
            [(item.event_id, item.status) for item in store.pending],
            [(incompatible.id, "conflict")],
        )
        self.assertIsNone(store.receipt(incompatible.id, writer=BOB.id))
        self.assertEqual(store.drain(COMMITTER), ())
        self.assertEqual(store.submit(title, writer=ALICE.id), committed[0])

    def test_out_of_order_inbox_delivery_waits_for_missed_intermediate_events(self):
        source = make_store()
        first = update(source.revision, ALICE, "left", "First")
        source.commit(first, writer=ALICE.id)
        second = update(source.revision, BOB, "right", "Second")
        source.commit(second, writer=BOB.id)
        third = update(source.revision, ALICE, "left", "Third")
        source.commit(third, writer=ALICE.id)

        receiver = make_store(conditional=False)
        receiver.submit(third, writer=ALICE.id)
        self.assertEqual(receiver.drain(COMMITTER), ())
        self.assertEqual(receiver.state, {})
        receiver.submit(first, writer=ALICE.id)
        receiver.drain(COMMITTER)
        self.assertEqual(receiver.events, (first,))
        self.assertIsNone(receiver.receipt(third.id, writer=ALICE.id))
        receiver.submit(second, writer=BOB.id)
        receiver.drain(COMMITTER)
        receiver.drain(COMMITTER)
        self.assertEqual(receiver.committed_snapshot(), source.committed_snapshot())
        self.assertEqual(receiver.state, {"left": "Third", "right": "Second"})
        self.assertEqual(receiver.pending, ())

    def test_commit_before_lost_ack_replay_returns_the_original_receipt(self):
        for conditional in (True, False):
            with self.subTest(conditional=conditional):
                store = make_store(conditional=conditional)
                original = update(store.revision, ALICE, "left", "First")

                def deliver_without_ack():
                    if conditional:
                        store.commit(original, writer=ALICE.id)
                    else:
                        store.submit(original, writer=ALICE.id)
                        store.drain(COMMITTER)
                    # A disconnect after commit discards the response, not the store.
                    raise ConnectionError("Fictional ack lost")

                with self.assertRaises(ConnectionError):
                    deliver_without_ack()
                receipt = store.receipt(original.id, writer=ALICE.id)
                self.assertIsNotNone(receipt)
                later = update(store.revision, BOB, "right", "Later")
                if conditional:
                    store.commit(later, writer=BOB.id)
                    redelivered = store.commit(original, writer=ALICE.id)
                else:
                    store.submit(later, writer=BOB.id)
                    store.drain(COMMITTER)
                    redelivered = store.submit(original, writer=ALICE.id)
                self.assertEqual(redelivered, receipt)
                self.assertEqual(store.events, (original, later))
                self.assertEqual(store.state, {"left": "First", "right": "Later"})

    def test_inbox_recovery_cleans_pending_entry_after_a_committed_interruption(self):
        store = make_store(conditional=False)
        event = update(store.revision, ALICE, "left", "Already committed")
        pending = store.submit(event, writer=ALICE.id)
        with patch.object(
            store, "_accept", side_effect=ConnectionError("Before commit")
        ):
            with self.assertRaisesRegex(ConnectionError, "Before commit"):
                store.drain(COMMITTER)
        self.assertEqual(store.events, ())
        self.assertEqual(store.state, {})
        self.assertEqual(store.pending, (pending,))
        self.assertIsNone(store.receipt(event.id, writer=ALICE.id))
        accept = store._accept

        def stop_before_inbox_cleanup(accepted_event):
            accept(accepted_event)
            raise ConnectionError("Fictional interruption before inbox cleanup")

        with patch.object(store, "_accept", side_effect=stop_before_inbox_cleanup):
            with self.assertRaisesRegex(ConnectionError, "before inbox cleanup"):
                store.drain(COMMITTER)
        receipt = store.receipt(event.id, writer=ALICE.id)
        self.assertIsNotNone(receipt)
        self.assertEqual(store.pending, (pending,))
        self.assertEqual(store.submit(event, writer=ALICE.id), receipt)
        self.assertEqual(store.drain(COMMITTER), ())
        self.assertEqual(store.pending, ())
        self.assertEqual(store.receipt(event.id, writer=ALICE.id), receipt)
        self.assertEqual(store.events, (event,))
        self.assertEqual(store.state, {"left": "Already committed"})

    def test_writer_identity_scope_key_grants_and_integrity_before_receipt(self):
        for conditional in (True, False):
            with self.subTest(conditional=conditional):
                store = make_store(conditional=conditional)
                put = store.commit if conditional else store.submit
                event = update(store.revision, ALICE, "left", "Authorized")
                mismatched_scope = replace(ALICE, scope="other-garden")
                out_of_scope = update(store.revision, mismatched_scope, "left", "Bad")
                forged_keys = replace(ALICE, keys=frozenset({"right"}))
                out_of_keys = update(store.revision, forged_keys, "right", "Bad")
                for request, actor in (
                    (event, "unknown-writer"),
                    (event, BOB.id),
                    (out_of_scope, ALICE.id),
                    (out_of_keys, ALICE.id),
                ):
                    with self.subTest(request=request.id, actor=actor):
                        with self.assertRaises(UpdateError):
                            put(request, writer=actor)
                self.assertEqual(store.events, ())
                self.assertEqual(store.pending, ())
                put(event, writer=ALICE.id)
                if not conditional:
                    store.drain(COMMITTER)
                self.assertIsNone(store.receipt(event.id, writer=BOB.id))
                self.assertIsNotNone(store.receipt(event.id, writer=ALICE.id))
                with self.assertRaises(UpdateError):
                    put(event, writer=BOB.id)
                forged = replace(event, changes=(Change("left", "Forged"),))
                with self.assertRaises(UpdateError):
                    put(forged, writer=ALICE.id)
                self.assertEqual(store.state, {"left": "Authorized"})
                self.assertEqual(store.events, (event,))
