"""In-memory snapshots and reader catch-up over the experimental journal."""

from dataclasses import dataclass
from threading import Lock

from .model import Event, Receipt, Store, apply_changes, event_identity, revision_for


@dataclass(frozen=True)
class Checkpoint:
    order: int
    revision: str
    state: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Cursor:
    scope: str
    order: int
    revision: str


@dataclass(frozen=True)
class ReadBatch:
    checkpoint: Checkpoint | None
    events: tuple[Event, ...]
    receipts: tuple[Receipt, ...]
    cursor: Cursor


class Rollups:
    """Hold one active projection and its predecessor over an intact journal."""

    def __init__(self, store: Store, *, interval: int = 16):
        if type(interval) is not int or interval < 1:
            raise ValueError("rollup interval must be a positive integer")
        self.store = store
        self.interval = interval
        self._lock = Lock()
        self._active = Checkpoint(0, store.initial_revision, ())
        self._previous: Checkpoint | None = None

    @property
    def active(self) -> Checkpoint:
        return self._active

    @property
    def previous(self) -> Checkpoint | None:
        return self._previous

    def propose(self) -> Checkpoint | None:
        with self._lock:
            events, _, state, revision = self.store.committed_snapshot()
            if len(events) - self._active.order < self.interval:
                return None
            return Checkpoint(len(events), revision, tuple(sorted(state.items())))

    def activate(self, candidate: Checkpoint) -> None:
        """Compare the head candidate with a replay from the initial revision."""
        with self._lock:
            events, receipts, state, head = self.store.committed_snapshot()
            if (
                type(candidate.order) is not int
                or candidate.order != len(events)
                or candidate.revision != head
                or candidate.order - self._active.order < self.interval
            ):
                raise ValueError("rollup requires a fresh, eligible checkpoint")

            if len(events) != len(receipts):
                raise ValueError("rollup cannot verify the committed journal")
            replayed: dict[str, str] = {}
            revision = self.store.initial_revision
            for order, (event, receipt) in enumerate(zip(events, receipts), start=1):
                next_revision = revision_for(revision, event.id)
                if (
                    event.scope != self.store.scope
                    or event.id != event_identity(event)
                    or receipt.order != order
                    or receipt.event_id != event.id
                    or receipt.writer != event.writer
                    or receipt.base_revision != event.base_revision
                    or receipt.previous_revision != revision
                    or receipt.revision != next_revision
                    or receipt.rebased is not (event.base_revision != revision)
                    or receipt.status != "committed"
                ):
                    raise ValueError("rollup cannot verify the committed journal")
                replayed = apply_changes(replayed, event.changes)
                revision = next_revision
            if (
                revision != candidate.revision
                or replayed != state
                or tuple(sorted(replayed.items())) != candidate.state
            ):
                raise ValueError("rollup differs from ordered replay")

            self._previous, self._active = self._active, candidate

    def rollback(self) -> Checkpoint:
        """Restore the previous projection while preserving commits and receipts."""
        with self._lock:
            if self._previous is None:
                raise ValueError("no prior rollup checkpoint is available")
            self._active, self._previous = self._previous, None
            return self._active

    def read(self, cursor: Cursor | None = None, *, scope: str) -> ReadBatch:
        """Supply catch-up using the caller's current authorized scope and cursor."""
        if scope != self.store.scope:
            raise PermissionError("reader scope is unavailable")
        if cursor is not None and (
            not isinstance(cursor, Cursor)
            or cursor.scope != scope
            or type(cursor.order) is not int
            or cursor.order < 0
        ):
            raise ValueError("reader cursor is invalid")

        with self._lock:
            events, receipts, _, head = self.store.committed_snapshot()
            order = 0 if cursor is None else cursor.order
            if cursor is not None:
                if order > len(receipts):
                    raise ValueError("reader cursor is invalid")
                revision = (
                    receipts[order - 1].revision
                    if order
                    else self.store.initial_revision
                )
                if cursor.revision != revision:
                    raise ValueError("reader cursor is invalid")
            checkpoint = self._active if order < self._active.order else None
            start = checkpoint.order if checkpoint is not None else order
            return ReadBatch(
                checkpoint,
                events[start:],
                receipts[start:],
                Cursor(scope, len(events), head),
            )
