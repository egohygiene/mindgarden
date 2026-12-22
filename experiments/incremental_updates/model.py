"""Synthetic reference model for conditional commits and a single-committer inbox."""

from dataclasses import dataclass
import re
from threading import Lock

from mindgarden.domain.contracts import canonical_json, digest_bytes


class UpdateError(ValueError):
    """A rejected experimental update."""


class StaleRevision(UpdateError):
    """The supplied conditional write target differs from the current head."""


class WriteConflict(UpdateError):
    """An intervening commit touched the same key and needs review."""


class CASUnavailable(UpdateError):
    """The simulated provider requires an inbox and a single committer."""


@dataclass(frozen=True)
class Evidence:
    source: str
    revision: str
    locator: str
    sha256: str


@dataclass(frozen=True)
class Change:
    key: str
    value: str | None


@dataclass(frozen=True)
class Writer:
    id: str
    scope: str
    keys: frozenset[str]


@dataclass(frozen=True)
class Event:
    id: str
    base_revision: str
    writer: str
    scope: str
    evidence: tuple[Evidence, ...]
    summary: str
    changes: tuple[Change, ...]

    @classmethod
    def create(cls, base_revision, writer, evidence, summary, changes):
        changes = tuple(changes)
        if any(
            not isinstance(change, Change) or not isinstance(change.key, str)
            for change in changes
        ):
            raise UpdateError("EVENT_INVALID: supply explicit key changes")
        changes = tuple(sorted(changes, key=lambda change: change.key))
        draft = cls(
            "", base_revision, writer.id, writer.scope, evidence, summary, changes
        )
        return cls(
            event_identity(draft),
            base_revision,
            writer.id,
            writer.scope,
            evidence,
            summary,
            changes,
        )


@dataclass(frozen=True)
class Receipt:
    event_id: str
    writer: str
    base_revision: str
    previous_revision: str
    revision: str
    order: int
    rebased: bool
    status: str = "committed"


@dataclass(frozen=True)
class PendingReceipt:
    event_id: str
    status: str = "pending"


def _text(value, limit, *, empty=False):
    if not isinstance(value, str) or not (empty or value.strip()):
        return False
    try:
        return len(value.encode("utf8")) <= limit
    except UnicodeError:
        return False


def _revision(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"sha256:[a-f0-9]{64}", value) is not None
    )


def event_identity(event: Event) -> str:
    """Recompute the identity from the validated immutable envelope."""
    if (
        not isinstance(event, Event)
        or not _revision(event.base_revision)
        or not _text(event.writer, 100)
        or not _text(event.scope, 100)
        or not _text(event.summary, 240)
        or not isinstance(event.evidence, tuple)
        or not 1 <= len(event.evidence) <= 8
        or not isinstance(event.changes, tuple)
        or not 1 <= len(event.changes) <= 16
    ):
        raise UpdateError(
            "EVENT_INVALID: supply a base revision, bounded summary and exact evidence"
        )
    for evidence in event.evidence:
        if (
            not isinstance(evidence, Evidence)
            or not _text(evidence.source, 512)
            or not _revision(evidence.revision)
            or not _text(evidence.locator, 256)
            or not isinstance(evidence.sha256, str)
            or not re.fullmatch(r"[a-f0-9]{64}", evidence.sha256)
        ):
            raise UpdateError(
                "EVENT_INVALID: evidence requires a source, revision, locator and checksum"
            )
    if len(set(event.evidence)) != len(event.evidence):
        raise UpdateError("EVENT_INVALID: supply each evidence reference once")
    for change in event.changes:
        if (
            not isinstance(change, Change)
            or not _text(change.key, 128)
            or change.value is not None
            and not _text(change.value, 4096, empty=True)
        ):
            raise UpdateError(
                "EVENT_INVALID: changes must set bounded text or remove a single key"
            )
    keys = [change.key for change in event.changes]
    if keys != sorted(set(keys)):
        raise UpdateError(
            "EVENT_INVALID: supply each change key once in canonical order"
        )
    return "sha256:" + digest_bytes(
        canonical_json(
            {
                "schema": "mindgarden.experimental-incremental-event/v1",
                "base_revision": event.base_revision,
                "writer": event.writer,
                "scope": event.scope,
                "evidence": [
                    {
                        "source": item.source,
                        "revision": item.revision,
                        "locator": item.locator,
                        "sha256": item.sha256,
                    }
                    for item in event.evidence
                ],
                "summary": event.summary,
                "changes": [
                    {"key": change.key, "value": change.value}
                    for change in event.changes
                ],
            }
        )
    )


def revision_for(previous_revision: str, event_id: str) -> str:
    return "sha256:" + digest_bytes(
        canonical_json({"previous": previous_revision, "event": event_id})
    )


def apply_changes(state: dict[str, str], changes: tuple[Change, ...]) -> dict[str, str]:
    result = state.copy()
    for change in changes:
        if change.value is None:
            result.pop(change.key, None)
        else:
            result[change.key] = change.value
    return result


@dataclass(frozen=True)
class _Committed:
    revision: str
    state: dict[str, str]
    records: tuple[tuple[Event, Receipt], ...] = ()


class Store:
    """Process-local proof only. Inspection properties are trusted fixture views."""

    def __init__(self, scope, writers, *, supports_cas=True, committer=None):
        if not _text(scope, 100) or (not supports_cas and not _text(committer, 100)):
            raise UpdateError(
                "STORE_INVALID: supply a scope and a single committer when CAS is unavailable"
            )
        self.scope = scope
        self.initial_revision = "sha256:" + digest_bytes(
            canonical_json(
                {
                    "schema": "mindgarden.experimental-incremental-genesis/v1",
                    "scope": scope,
                }
            )
        )
        self._writers = {}
        for writer in writers:
            if (
                not isinstance(writer, Writer)
                or not _text(writer.id, 100)
                or not _text(writer.scope, 100)
                or writer.id in self._writers
                or any(not _text(key, 128) for key in writer.keys)
            ):
                raise UpdateError(
                    "STORE_INVALID: scope grants must identify each writer and allowed keys"
                )
            self._writers[writer.id] = Writer(
                writer.id, writer.scope, frozenset(writer.keys)
            )
        self._supports_cas = supports_cas
        self._committer = committer
        self._lock = Lock()
        self._committed = _Committed(self.initial_revision, {})
        self._inbox: dict[str, tuple[Event, PendingReceipt]] = {}

    @property
    def revision(self) -> str:
        with self._lock:
            return self._committed.revision

    @property
    def state(self) -> dict[str, str]:
        with self._lock:
            return self._committed.state.copy()

    @property
    def events(self) -> tuple[Event, ...]:
        with self._lock:
            return tuple(event for event, _receipt in self._committed.records)

    @property
    def pending(self) -> tuple[PendingReceipt, ...]:
        with self._lock:
            return tuple(receipt for _event, receipt in self._inbox.values())

    def committed_snapshot(
        self,
    ) -> tuple[tuple[Event, ...], tuple[Receipt, ...], dict[str, str], str]:
        with self._lock:
            committed = self._committed
            return (
                tuple(event for event, _receipt in committed.records),
                tuple(receipt for _event, receipt in committed.records),
                committed.state.copy(),
                committed.revision,
            )

    def _grant(self, writer: str) -> Writer:
        grant = self._writers.get(writer) if isinstance(writer, str) else None
        if grant is None or grant.scope != self.scope:
            raise UpdateError("WRITER_DENIED: no current grant for this scope")
        return grant

    def _authorize(self, event: Event, writer: str) -> None:
        grant = self._grant(writer)
        if (
            not isinstance(event, Event)
            or event.writer != writer
            or event.scope != grant.scope
        ):
            raise UpdateError(
                "WRITER_DENIED: event writer or scope does not match the authenticated actor"
            )
        if event.id != event_identity(event):
            raise UpdateError("EVENT_INTEGRITY: immutable event checksum differs")
        if any(change.key not in grant.keys for change in event.changes):
            raise UpdateError("WRITER_DENIED: event changes an ungranted key")

    def _existing(self, event_id: str, writer: str) -> Receipt | None:
        return next(
            (
                receipt
                for event, receipt in self._committed.records
                if event.id == event_id and event.writer == writer
            ),
            None,
        )

    def receipt(self, event_id: str, *, writer: str) -> Receipt | None:
        with self._lock:
            self._grant(writer)
            return self._existing(event_id, writer)

    def commit(self, event: Event, *, writer: str) -> Receipt:
        if not self._supports_cas:
            raise CASUnavailable("CAS_UNAVAILABLE: submit to the separate inbox")
        with self._lock:
            self._authorize(event, writer)
            existing = self._existing(event.id, writer)
            if existing is not None:
                return existing
            if event.base_revision != self._committed.revision:
                raise StaleRevision(
                    "STALE_REVISION: read the current head before retrying"
                )
            return self._accept(event)

    def retry(self, event: Event, *, writer: str, expected_revision: str) -> Receipt:
        if not self._supports_cas:
            raise CASUnavailable("CAS_UNAVAILABLE: submit to the separate inbox")
        with self._lock:
            self._authorize(event, writer)
            existing = self._existing(event.id, writer)
            if existing is not None:
                return existing
            if expected_revision != self._committed.revision:
                raise StaleRevision("STALE_REVISION: the explicit retry target changed")
            self._check_intervening(event)
            return self._accept(event)

    def _check_intervening(self, event: Event) -> None:
        if event.base_revision == self.initial_revision:
            base_order = 0
        else:
            base_order = next(
                (
                    receipt.order
                    for _event, receipt in self._committed.records
                    if receipt.revision == event.base_revision
                ),
                None,
            )
        if base_order is None:
            raise StaleRevision(
                "BASE_UNAVAILABLE: the submitted base is missing from committed order"
            )
        changed = {
            change.key
            for later, _receipt in self._committed.records[base_order:]
            for change in later.changes
        }
        if any(change.key in changed for change in event.changes):
            raise WriteConflict("WRITE_CONFLICT: overlapping edits require review")

    def _accept(self, event: Event) -> Receipt:
        committed = self._committed
        revision = revision_for(committed.revision, event.id)
        receipt = Receipt(
            event_id=event.id,
            writer=event.writer,
            base_revision=event.base_revision,
            previous_revision=committed.revision,
            revision=revision,
            order=len(committed.records) + 1,
            rebased=event.base_revision != committed.revision,
        )
        next_state = apply_changes(committed.state, event.changes)
        # Publish state, order, and idempotency receipt as one in-process transition.
        self._committed = _Committed(
            revision, next_state, (*committed.records, (event, receipt))
        )
        return receipt

    def submit(self, event: Event, *, writer: str) -> PendingReceipt | Receipt:
        if self._supports_cas:
            raise UpdateError("INBOX_DISABLED: use the conditional commit path")
        with self._lock:
            self._authorize(event, writer)
            committed = self._existing(event.id, writer)
            if committed is not None:
                return committed
            if event.id not in self._inbox:
                self._inbox[event.id] = (event, PendingReceipt(event.id))
            return self._inbox[event.id][1]

    def drain(self, committer: str) -> tuple[Receipt, ...]:
        if self._supports_cas or committer != self._committer:
            raise UpdateError(
                "COMMITTER_DENIED: this inbox requires the configured single committer"
            )
        result = []
        with self._lock:
            while True:
                previous_count = len(result)
                for event, pending in tuple(self._inbox.values()):
                    if pending.status == "conflict":
                        continue
                    self._authorize(event, event.writer)
                    if self._existing(event.id, event.writer) is not None:
                        del self._inbox[event.id]
                        continue
                    try:
                        self._check_intervening(event)
                    except StaleRevision:
                        continue  # A predecessor may arrive later.
                    except WriteConflict:
                        self._inbox[event.id] = (
                            event,
                            PendingReceipt(event.id, "conflict"),
                        )
                        continue
                    result.append(self._accept(event))
                    del self._inbox[event.id]
                if len(result) == previous_count:
                    return tuple(result)
