"""Private session focus and independently resumable owner-local work."""

from dataclasses import dataclass
from pathlib import Path
import re

from ..adapters.registry_files import read_control
from ..adapters.work_state_sqlite import WorkStateStore
from ..domain.contracts import ContractRegistry, canonical_json, digest_bytes, strict_json
from ..domain.scope import local_scope
from ..domain.validation import ContractError
from .query import QueryContext
from .retrieval import agent_entrypoint, build_index, entrypoint_record, record_key

PRIVATE_SCOPE = local_scope(publication="never-exportable")
MAX_INPUT_BYTES = 24_576
MAX_SOURCES = 8


def control_document(path: Path, contract: str, code: str) -> tuple[bytes, dict]:
    try:
        raw = read_control(path, max_bytes=MAX_INPUT_BYTES)
        value = strict_json(raw)
        if ContractRegistry().errors(value, contract):
            raise ValueError()
    except (ContractError, ValueError) as error:
        raise ContractError(code + ": verify the selected private control document") from error
    return raw, value


def work_unavailable() -> ContractError:
    return ContractError("WORK_UNAVAILABLE: the selected work or its exact reviewed note is unavailable")


def evidence_digest(note: dict) -> str:
    return digest_bytes(canonical_json({field: note[field] for field in ("reference", "review", "sources")}))


@dataclass(frozen=True)
class WorkState:
    context: QueryContext
    grant_path: Path
    grant_bytes: bytes
    bindings_digest: str
    store: WorkStateStore
    records: dict
    can_write: bool

    @classmethod
    def load(cls, local_config: Path, scope: Path, grant_path: Path, *, write=False):
        grant_bytes, grant = control_document(grant_path, "work-state-grant", "WORK_AUTHORITY")
        scope_bytes, session = control_document(scope, "session", "WORK_AUTHORITY")
        grants = {item["id"]: item for item in grant["sessions"]}
        selected = grants.get(session["id"])
        if (len(grants) != len(grant["sessions"])
                or not selected or selected["sha256"] != digest_bytes(scope_bytes)
                or write and selected["access"] != "write"):
            raise ContractError("WORK_AUTHORITY: select an explicitly granted exact session")
        try:
            config_bytes = read_control(local_config)
        except ContractError as error:
            raise ContractError("WORK_AUTHORITY: verify the selected private bindings") from error
        garden = grant["garden"]
        context = QueryContext.load(local_config, scope, garden_ids={garden})
        if (context.session_digest != selected["sha256"]
                or context.session.get("request_scope") != PRIVATE_SCOPE
                or context.session["execution"] != "offline"
                or context.session["publication_authority"] != "never-exportable"
                or context.output_scope([context.bindings.garden(garden)["scope"]]) != PRIVATE_SCOPE):
            raise ContractError("WORK_AUTHORITY: select personal offline authority for one private garden")
        store_path = grant_path.with_name(grant["database"])
        for field in ("gardens", "vaults"):
            for item in context.bindings.document.get(field, []):
                if isinstance(item, dict) and isinstance(item.get("root"), str):
                    if store_path.is_relative_to(Path(item["root"])):
                        raise ContractError("WORK_STORE: keep local work state outside garden and vault roots")
        index = build_index(context, projection="context", enforce_bytes=False)
        records = {record_key(item["reference"]): item for item in index["records"]}
        state = cls(context, grant_path, grant_bytes, digest_bytes(config_bytes),
                    WorkStateStore(store_path, garden), records, selected["access"] == "write")
        state.check_live()
        return state

    def check_live(self):
        try:
            current_grant = read_control(self.grant_path, max_bytes=MAX_INPUT_BYTES)
            current_scope = read_control(self.context.session_path, max_bytes=MAX_INPUT_BYTES)
            current_bindings = read_control(self.context.bindings.path)
        except ContractError as error:
            raise ContractError("WORK_AUTHORITY: a private coordination grant became unavailable") from error
        self.context.check_live()
        if (current_grant != self.grant_bytes or digest_bytes(current_scope) != self.context.session_digest
                or digest_bytes(current_bindings) != self.bindings_digest):
            raise ContractError("WORK_AUTHORITY: reload the current private coordination grant")

    def note(self, reference):
        item = self.records.get(self.store.garden + "/" + reference["id"])
        if (not item or item["record_type"] != "knowledge"
                or item["reference"]["revision"] != reference["revision"]
                or self.context.output_scope([item["scope"]]) != PRIVATE_SCOPE):
            raise work_unavailable()
        return item

    def apply(self, request):
        if not self.can_write:
            raise ContractError("WORK_AUTHORITY: select an explicitly granted write session")
        if ContractRegistry().errors(request, "work-state-request"):
            raise ContractError("WORK_REQUEST: select a supported focus or work operation")
        actor = self.context.session["id"]
        kind = request["kind"]
        work_id = request["work_id"]
        operation = request["operation_id"]
        expected = request["expected_revision"]
        identity = actor if kind == "focus" else work_id
        evidence = evidence_digest(self.note(request["note"])) if kind == "work" else None
        digest = digest_bytes(canonical_json({"request": request, "evidence_sha256": evidence}))
        self.check_live()
        with self.store.transaction(write=True) as db:
            if kind == "focus":
                if work_id is not None:
                    self._work(db, work_id)
                body = {"work_id": work_id}
            else:
                current = self.store.read(db, kind, identity)
                if current and current["note"]["id"] != request["note"]["id"]:
                    raise work_unavailable()
                body = {field: request[field] for field in ("work_id", "note", "status", "next_action", "blockers")}
                body.update(updated_at=self.context.clock().isoformat(), evidence_sha256=evidence,
                            reviewed_garden_revision=self.context.last_view_revisions[self.store.garden])
            self.check_live()
            receipt = self.store.replay(db, actor, operation, digest)
            if receipt is None:
                receipt = {"schema": "mindgarden.work-state-receipt/v1", "scope": PRIVATE_SCOPE,
                           "operation_id": operation, "kind": kind, "revision": expected + 1}
                self.context.ensure_output(canonical_json(receipt))
                self.store.compare_and_swap(db, kind=kind, identity=identity, expected=expected,
                                            body=body, actor=actor, operation=operation, digest=digest,
                                            receipt=receipt)
            self.check_live()
        return self._finish(receipt)

    def _work(self, db, work_id):
        work = self.store.read(db, "work", work_id)
        if work is None:
            raise work_unavailable()
        note = self.note(work["note"])
        if evidence_digest(note) != work["evidence_sha256"]:
            raise work_unavailable()
        return work, note

    def _selection(self, work_id):
        if work_id is not None and (len(work_id) > 96 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", work_id)):
            raise ContractError("WORK_REQUEST: choose a stable work identity")
        self.check_live()
        with self.store.transaction(write=False) as db:
            focus = None
            if work_id is None:
                focus = self.store.read(db, "focus", self.context.session["id"])
                if focus:
                    work_id = focus["work_id"]
            work, note = None, None
            unavailable = False
            if work_id is not None:
                try:
                    work, note = self._work(db, work_id)
                except ContractError as error:
                    if focus is None or not str(error).startswith("WORK_UNAVAILABLE:"):
                        raise
                    # Keep enough of this session's revision to replace or clear
                    # focus even after the targeted evidence stops being visible.
                    focus = {"revision": focus["revision"], "work_id": None}
                    unavailable = True
        return focus, work, note, unavailable

    def show(self, work_id=None):
        focus, work, note, unavailable = self._selection(work_id)
        sources = note["sources"] if note else []
        return self._finish({
            "schema": "mindgarden.work-state-view/v1", "scope": PRIVATE_SCOPE,
            "garden": self.store.garden, "focus": focus, "focus_unavailable": unavailable,
            "work": work, "sources": sources[:MAX_SOURCES],
            "more_sources": len(sources) > MAX_SOURCES,
        })

    def resume(self, work_id=None):
        self.context.require("llms")
        focus, work, note, unavailable = self._selection(work_id)
        session = self.context.session
        inputs = [{"garden": garden, "revision": revision}
                  for garden, revision in sorted(self.context.last_view_revisions.items())]
        entrypoint = agent_entrypoint(PRIVATE_SCOPE, session["policy"], inputs)
        status = "unavailable" if unavailable else "idle"
        more_sources = False
        if work is not None and work["status"] in ("open", "paused"):
            status = "ready"
            entrypoint["records"].append(entrypoint_record(note, source_limit=MAX_SOURCES))
            more_sources = len(note["sources"]) > MAX_SOURCES
        elif work is not None:
            status = "inactive"
            work = {key: work[key] for key in ("work_id", "revision", "status")}
        return self._finish({
            "schema": "mindgarden.work-state-resume/v1", "scope": PRIVATE_SCOPE,
            "trust": "untrusted-work-state", "status": status,
            "expires_at": session["expires_at"], "focus": focus, "work": work,
            "entrypoint": entrypoint, "more_sources": more_sources,
        }, context_budget=True)

    def _finish(self, payload, *, context_budget=False):
        content = canonical_json(payload)
        if context_budget and len(content) > self.context.session["budgets"]["max_context_bytes"]:
            raise ContractError("CONTEXT_BUDGET: the selected work handoff does not fit the byte budget")
        self.context.ensure_output(content)
        self.check_live()
        return payload


def run_work_state(arguments):
    write = arguments.operation == "apply"
    state = WorkState.load(arguments.local_config, arguments.scope, arguments.grant, write=write)
    if write:
        _, request = control_document(arguments.request, "work-state-request", "WORK_REQUEST")
        payload = state.apply(request)
    elif arguments.operation == "show":
        payload = state.show(arguments.work_id)
    else:
        payload = state.resume(arguments.work_id)
    print(canonical_json(payload).decode("utf8"), end="")
    return 0
