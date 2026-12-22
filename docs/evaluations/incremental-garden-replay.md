# Incremental Garden update and replay experiment

This proposed protocol tests how two disconnected writers can submit changes
to the same fictional Garden revision. The experiment uses an in-memory journal
and exact synthetic evidence references. The engine's ordinary reviewed write
paths, canonical Garden records, and capture contracts stay authoritative.
[Issue #217](https://github.com/egohygiene/mindgarden/issues/217)

## Event, receipt, and cursor

| Record | Purpose |
| --- | --- |
| Immutable event | A stable content identity binds the original committed base revision, scoped writer identity, exact evidence references, short change summary, and proposed record edits. Redeliver the same event ID after an interruption. |
| Commit receipt | Record the event ID, original base, actual predecessor revision, resulting revision, and committed position. Publish the committed receipt together with the change and its sequence entry. Pending, rejected, and review-needed outcomes live outside the immutable event. |
| Reader cursor | Identify a previously represented committed position and revision for the selected scope. Track the cursor per consumer. A reader presents fresh authority each time, including on recovery or fallback. |
| Projection checkpoint | Store the replayed projection at a verified committed position and revision. Retain a prior checkpoint for rollback and the journal needed to check replay and resolve retries. |

Writer authority comes from the caller's authenticated context. Before accepting
or committing an event, confirm that it matches the granted writer, Garden,
and editable keys. Keep the event and its attribution together through retry.
The edition history follows committed positions. Arrival order, provider
timestamps, and local clocks convey no replay ordering.

## Choose the commit path by provider capability

With an atomic conditional commit, compare the exact expected predecessor and
make the event, receipt, and new revision visible as one operation. Two writers
can start from the same base. The stale writer reads intervening committed
changes before retrying against the newly selected predecessor. Retry only when
the touched keys are disjoint. An overlapping edit goes to review. The original
event ID continues to identify one operation across attempts. The committed
receipt records both the original base and the actual predecessor.

For a store that can stage separate inbox entries but cannot atomically compare
and commit the shared head, use one authorized committer. Writers independently
submit immutable entries. The committer processes entries whose bases are
available, rechecks the writer's scope, retries independent changes, and records
conflicts for review. Keep entries with an unknown base pending until the required
history arrives or the operator reconciles a missed base. The committer needs an
enforced single-writer boundary for its journal. A read followed by an
unconditional overwrite can lose another writer's update. Clients use a
previously committed base and reconcile divergent offline proposals against that
one authoritative journal.

A disconnect after commit and before acknowledgment is resolved by looking up
the receipt or resubmitting the original event under current authority. Duplicate
delivery returns the same receipt and position. A pre-commit interruption leaves
no committed update. Reopening a client and replaying committed positions
reconstructs the same state without applying unacknowledged changes twice.

## Roll up verified replay

Use an adjustable interval with a default of 16 committed events. Recompute
the candidate from the ordered journal and compare its state and revision with
one coherent sample of the committed head before activating it. A failed or stale
candidate leaves the active checkpoint intact. An append after the sample stays
in the suffix. Keep the previous checkpoint for projection rollback, which still
replays later committed events and preserves their receipts.

An authorized reader behind the active boundary resumes from the checkpoint
and then replays the committed suffix. Check the caller's current scope before
examining cursor details. An invalid cursor rejects the read, and the caller can
request a fresh authorized baseline. A reader only advances through committed
positions. The experiment keeps the full journal. Actual event retention and
deletion need an approved policy and recovery proof.

## Qualification

The [writer model](../../experiments/incremental_updates/model.py) and
[snapshot model](../../experiments/incremental_updates/compaction.py) are
fixtures for the protocol. Use Python's local test runner from the checkout.

```sh
PYTHONPATH=src python -B -m unittest --verbose experiments.incremental_updates.test_model \
  experiments.incremental_updates.test_compaction
```

| #217 criterion | Evidence |
| --- | --- |
| Immutable identity, original base, writer and evidence | Event identity and attribution, ordered committed receipts, and separate reader cursors. |
| Two writers with and without a conditional commit | Stale retry on independent edits, conflict review on overlapping edits, and isolated inbox staging. |
| Duplicate, interrupted and out-of-order delivery | Original event redelivery, interrupted acknowledgment, and catch-up from the retained committed order. |
| Configurable 15–20-event rollup | Equivalence checking at the default 16, retained prior checkpoint, a lagging reader, and denied or invalid cursor checks. |
| Scoped provider-neutral proof | Synthetic Garden, explicit writer/reader authorization, and provider capability limits described above. |

## Live handoff

The local model simulates the atomic boundary and receives fixture grants from
its caller. A live adapter must verify crash durability, provider preconditions,
the committed ordering, evidence bytes, authenticated sessions, and current
authority. The existing Drive connector retains its read-only capture role.
#216 owns the derived GitHub digest and consumes the
verified work-history export once Mindcap supplies it. Reuse the same cursor
and rebuild invariants for that handoff under the existing scope contract.
Consider the writer protocol for a selected provider only after its owner
qualifies atomic commit or an enforced single committer.
[Drive capture](../drive-capture.md) · [Mindcap #33](https://github.com/egohygiene/mindcap/issues/33) · [Live handoff #213](https://github.com/egohygiene/mindgarden/issues/213)
