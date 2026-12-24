"""Scoped, fictional activity observations over the existing replay model."""

from dataclasses import asdict, dataclass
from datetime import datetime
import re

from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json
from mindgarden.domain.scope import inherit_scope, local_scope

from experiments.incremental_updates.compaction import (
    Checkpoint,
    Cursor,
    ReadBatch,
    Rollups,
)
from experiments.incremental_updates.model import (
    Change,
    Event,
    Evidence,
    Store,
    Writer,
    apply_changes,
    event_identity,
    revision_for,
)


LOCAL_VISIBILITIES = frozenset({"public", "organization", "personal"})
STATES = {
    "repository": frozenset({"complete", "partial", "unavailable"}),
    "issue": frozenset({"open", "closed"}),
    "pull-request": frozenset({"open", "closed", "merged"}),
}


@dataclass(frozen=True)
class Observation:
    repository: str
    id: str
    kind: str
    label: str
    state: str
    visibility: str
    observed_at: str
    represented_revision: str
    number: int | None = None

    @property
    def key(self) -> str:
        return f"{self.repository}/{self.kind}/{self.id}"

    def source_bytes(self) -> bytes:
        return canonical_json(asdict(self))

    def evidence(self) -> Evidence:
        digest = digest_bytes(self.source_bytes())
        return Evidence(
            f"fictional-work-history:{self.key}", f"sha256:{digest}", "artifact", digest
        )


@dataclass(frozen=True)
class Grant:
    consumer: str
    repositories: frozenset[str]
    visibility: str

    def binding(self) -> str:
        if (
            not _id(self.consumer)
            or not isinstance(self.repositories, frozenset)
            or not self.repositories
            or any(not _id(repository) for repository in self.repositories)
            or self.visibility not in LOCAL_VISIBILITIES
        ):
            raise PermissionError("Current digest grant is unavailable.")
        return digest_bytes(
            canonical_json(
                {
                    "consumer": self.consumer,
                    "repositories": sorted(self.repositories),
                    "scope": _output_scope(self.visibility),
                }
            )
        )


@dataclass(frozen=True)
class DigestRead:
    scope: str
    batch: ReadBatch
    state_sha256: str

    def document(self) -> dict:
        result = {
            "schema": "mindgarden.experimental-activity-digest/v1",
            "scope": _output_scope(self.scope),
            "cursor": asdict(self.batch.cursor),
            "state_sha256": self.state_sha256,
        }
        if self.batch.checkpoint is not None:
            rows = [strict_json(value) for _, value in self.batch.checkpoint.state]
            result["repositories"] = [
                row for row in rows if row["kind"] == "repository"
            ]
            result["activity"] = [row for row in rows if row["kind"] != "repository"]
            recent = sorted(
                result["activity"],
                key=lambda row: (row["observed_at"], row["id"]),
                reverse=True,
            )[:8]
            result["recent"] = [_summary(row) for row in recent]
        else:
            result["changes"] = [
                {"event": asdict(event), "receipt": asdict(receipt)}
                for event, receipt in zip(
                    self.batch.events, self.batch.receipts, strict=True
                )
            ]
            result["recent"] = [event.summary for event in self.batch.events[-8:]]
        return result


def _output_scope(visibility: str) -> dict:
    return local_scope(visibility, publication="never-exportable")


def _id(value: object) -> bool:
    return (
        isinstance(value, str)
        and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", value) is not None
    )


def _state_digest(state: dict[str, str]) -> str:
    return digest_bytes(canonical_json(state))


def _summary(row: dict) -> str:
    if row["kind"] == "repository":
        return f"Repository {row['repository']} coverage is {row['state']}."
    return f"{row['kind'].capitalize()} #{row['number']} is {row['state']} in {row['repository']}."


def _record(observation: Observation) -> dict:
    if (
        observation.state not in STATES[observation.kind]
        or not isinstance(observation.label, str)
        or not 1 <= len(observation.label.encode("utf-8")) <= 256
        or not re.fullmatch(r"[0-9a-f]{40}", observation.represented_revision)
        or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
            observation.observed_at,
        )
        or (observation.kind == "repository" and observation.number is not None)
        or (
            observation.kind != "repository"
            and (type(observation.number) is not int or observation.number < 1)
        )
    ):
        raise ValueError("Invalid fictional activity observation.")
    datetime.fromisoformat(observation.observed_at)
    row = asdict(observation)
    row["evidence"] = asdict(observation.evidence())
    return row


def _selected_rows(captures: tuple[tuple[Observation, ...], ...], grant: Grant):
    requirements = {}
    for capture in captures:
        seen = set()
        for row in capture:
            if (
                not isinstance(row, Observation)
                or not _id(row.repository)
                or not _id(row.id)
                or row.kind not in STATES
                or (row.kind == "repository" and row.repository != row.id)
                or row.key in seen
            ):
                raise ValueError("Invalid fictional capture identity.")
            seen.add(row.key)
            if row.repository in grant.repositories:
                requirements.setdefault(row.key, set()).add(
                    row.visibility
                    if row.visibility in LOCAL_VISIBILITIES
                    else "restricted"
                )
    permitted = {}
    for key, labels in requirements.items():
        repository = key.split("/", 1)[0]
        repository_labels = requirements.get(
            f"{repository}/repository/{repository}", {"restricted"}
        )
        policy = inherit_scope(
            [_output_scope(label) for label in sorted(labels | repository_labels)]
        )
        if policy["visibility"] in {"public", grant.visibility}:
            permitted[key] = policy["visibility"]
    return permitted


def read_activity(
    captures: tuple[tuple[Observation, ...], ...],
    grant: Grant | None,
    cursor: Cursor | None = None,
) -> DigestRead:
    """Build the current scoped journal and discard invalid cursor state."""
    if not isinstance(grant, Grant):
        raise PermissionError("Current digest grant is unavailable.")
    scope = grant.binding()
    permitted = _selected_rows(captures, grant)
    writer = Writer("fictional-activity-projection", scope, frozenset(permitted))
    store = Store(scope, (writer,))
    latest = {}
    for capture in captures:
        for observation in sorted(capture, key=lambda row: row.key):
            if observation.key not in permitted:
                continue
            row = _record(observation)
            row["visibility"] = permitted[observation.key]
            value = canonical_json(row).decode("utf-8")
            if latest.get(observation.key) != value:
                store.commit(
                    Event.create(
                        store.revision,
                        writer,
                        (observation.evidence(),),
                        _summary(row),
                        (Change(observation.key, value),),
                    ),
                    writer=writer.id,
                )
                latest[observation.key] = value
    rollups = Rollups(store)
    events, _, state, revision = store.committed_snapshot()
    state_sha256 = _state_digest(state)
    if cursor is not None:
        try:
            return DigestRead(
                grant.visibility, rollups.read(cursor, scope=scope), state_sha256
            )
        except ValueError:
            # A former cursor cannot supply authority or state for its fallback.
            pass
    checkpoint = Checkpoint(len(events), revision, tuple(sorted(state.items())))
    return DigestRead(
        grant.visibility,
        ReadBatch(checkpoint, (), (), Cursor(scope, len(events), revision)),
        state_sha256,
    )


def apply_read(previous: DigestRead, update: DigestRead) -> DigestRead:
    """Replay committed events from one exact previous checkpoint."""
    start, end = previous.batch.cursor, update.batch.cursor
    if (
        start.scope != end.scope
        or previous.scope != update.scope
        or update.batch.checkpoint is not None
    ):
        raise ValueError(
            "A live authorized baseline must replace the local checkpoint."
        )
    base = previous.batch.checkpoint
    if base is None:
        raise ValueError("Replay requires a previous checkpoint.")
    order, revision = start.order, start.revision
    state = dict(base.state)
    if (base.order, base.revision) != (order, revision) or _state_digest(
        state
    ) != previous.state_sha256:
        raise ValueError("Stored digest does not match its checkpoint.")
    for event, receipt in zip(update.batch.events, update.batch.receipts, strict=True):
        next_revision = revision_for(revision, event.id)
        order += 1
        if (
            event.scope != start.scope
            or event_identity(event) != event.id
            or event.base_revision != revision
            or receipt.event_id != event.id
            or receipt.writer != event.writer
            or receipt.order != order
            or receipt.base_revision != revision
            or receipt.previous_revision != revision
            or receipt.revision != next_revision
            or receipt.status != "committed"
            or receipt.rebased
        ):
            raise ValueError(
                "Committed digest history differs from the supplied checkpoint."
            )
        state = apply_changes(state, event.changes)
        revision = next_revision
    if end.order != order or end.revision != revision:
        raise ValueError("Committed digest history is incomplete.")
    if _state_digest(state) != update.state_sha256:
        raise ValueError("Replayed digest differs from the current authorized state.")
    checkpoint = Checkpoint(order, revision, tuple(sorted(state.items())))
    return DigestRead(
        update.scope, ReadBatch(checkpoint, (), (), end), update.state_sha256
    )
