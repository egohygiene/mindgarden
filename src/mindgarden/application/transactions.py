"""Single-writer multi-garden staging with a private, recoverable operation journal."""

from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path
import re
from secrets import token_hex
import shutil
import stat
import tempfile

from ..domain.contracts import canonical_json, digest_bytes, read_object, safe_path
from ..domain.validation import ContractError
from .bindings import LocalBindings, garden_fingerprint
from .changes import ChangePlan


@contextmanager
def routing_writer(path: Path):
    """Serialize local routing and recovery without removing the lease inode."""
    lease = safe_path(path.parent, ".mindgarden-routing-writer.lock")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(lease, flags, 0o600)
    try:
        mode = os.fstat(descriptor)
        if (not stat.S_ISREG(mode.st_mode) or mode.st_nlink != 1
                or os.name == "posix" and (mode.st_uid != os.getuid() or mode.st_mode & 0o077)):
            raise ContractError("RECOVERY_LOCK: routing writer lease must be an owned private regular file")
        if os.name == "posix":
            import fcntl

            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise ContractError("RECOVERY_BUSY: another local routing operation is active") from error
        elif os.name == "nt":
            import msvcrt

            try:
                msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
            except OSError as error:
                raise ContractError("RECOVERY_BUSY: another local routing operation is active") from error
        else:
            raise ContractError("RECOVERY_PLATFORM: no local routing writer lease on this platform")
        yield
    finally:
        os.close(descriptor)


def atomic_journal(path: Path, document: dict) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".mindgarden-journal-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(canonical_json(document))
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def journal_path(bindings: LocalBindings, digest: str) -> Path:
    if len(digest) != 64 or any(value not in "0123456789abcdef" for value in digest):
        raise ContractError("RECOVERY_DIGEST: supply the exact routing plan digest")
    return safe_path(bindings.path.parent, ".mindgarden-route-" + digest + ".json")


def recovery_directory(root: Path, name: str, prefix: str) -> Path:
    # The journal records a direct, operation-owned child, never a user path.
    if not re.fullmatch(re.escape(prefix) + r"[a-zA-Z0-9_-]+", name):
        raise ContractError("RECOVERY_PATH: journal contains an unowned temporary path")
    path = safe_path(root, name)
    if path.exists() and (
        not path.is_dir()
        or any(
            item.is_symlink() or not (item.is_dir() or item.is_file())
            for item in path.rglob("*")
        )
    ):
        raise ContractError("RECOVERY_PATH: temporary tree contains an unexpected filesystem entry")
    return path


def lock_document(digest: str, token: str | None) -> dict:
    if token is None:
        return {"schema": "mindgarden.routing-lock/v1", "plan_sha256": digest}
    return {"schema": "mindgarden.routing-lock/v2", "plan_sha256": digest, "token": token}


def lock_candidate(root: Path, token: str) -> Path:
    return safe_path(root, ".mindgarden-route-marker-" + token)


def publish_routing_lock(root: Path, digest: str, token: str) -> None:
    marker = lock_candidate(root, token)
    lock = safe_path(root, ".mindgarden-write.lock")
    descriptor = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as output:
        output.write(canonical_json(lock_document(digest, token)))
    try:
        os.link(marker, lock)
    except FileExistsError as error:
        raise ContractError("WRITE_LOCKED: another operation or recovery owns a target") from error
    marker.unlink()


def read_marker(path: Path, maximum: int) -> bytes | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > maximum:
        raise ContractError("RECOVERY_LOCK: unexpected routing marker requires inspection")
    return path.read_bytes()


def discard_staging(bindings: LocalBindings, path: Path, journal: dict, entries: list[dict]) -> dict:
    """Verify originals before removing only this staging operation's residue."""
    digest, token = journal["plan_sha256"], journal["token"]
    expected = canonical_json(lock_document(digest, token))
    checked = []
    for entry in entries:
        root = bindings.garden(entry["garden"])["root"]
        stage = recovery_directory(root, entry["stage"], ".mindgarden-route-stage-")
        backup = recovery_directory(root, entry["backup"], ".mindgarden-route-backup-")
        marker = lock_candidate(root, token)
        lock = safe_path(root, ".mindgarden-write.lock")
        # Another operation may already own this target. Leave its lock intact.
        owned = lock.is_file() and lock.stat().st_size == len(expected) and lock.read_bytes() == expected
        partial = read_marker(marker, len(expected))
        if partial is not None and not expected.startswith(partial):
            raise ContractError("RECOVERY_LOCK: unexpected routing marker requires inspection")
        if backup.exists() or stage.exists() and not owned:
            raise ContractError("RECOVERY_PATH: staging contains unexpected routing residue")
        if not (root / ".garden").is_dir() or garden_fingerprint(root) != entry["before"]:
            raise ContractError("RECOVERY_CHANGED: retain staging evidence; an original target changed")
        checked.append((stage, marker, lock if owned else None))
    for stage, marker, _lock in checked:
        if stage.exists():
            shutil.rmtree(stage)
        marker.unlink(missing_ok=True)
    for _stage, _marker, lock in checked:
        if lock is not None:
            lock.unlink(missing_ok=True)
    path.unlink()
    return {"schema": "mindgarden.routing-recovery/v1", "plan_sha256": digest,
            "state": "rolled-back", "gardens": len(entries)}


def recover_routing(bindings: LocalBindings, digest: str) -> dict:
    """Roll back an interrupted selection, or finalize an already committed journal."""
    path = journal_path(bindings, digest)
    with routing_writer(path):
        return _recover_routing(bindings, path, digest)


def _recover_routing(bindings: LocalBindings, path: Path, digest: str) -> dict:
    try:
        journal = read_object(path)
    except FileNotFoundError as error:
        raise ContractError("RECOVERY_UNAVAILABLE: no matching routing journal; preserve any orphaned files for inspection") from error
    state = journal.get("state")
    schema = journal.get("schema")
    token = journal.get("token")
    staging = state == "staging"
    committed = state == "committed"
    finished = state in ("committed", "rolled-back")
    cleanup_digest = journal.pop("cleanup_sha256", "")
    if (schema not in ("mindgarden.routing-journal/v1", "mindgarden.routing-journal/v2")
            or (schema == "mindgarden.routing-journal/v1"
                and (staging or "token" in journal))
            or (schema == "mindgarden.routing-journal/v2"
                and (not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{32}", token)))
            or journal.get("plan_sha256") != digest
            or journal.get("bindings_sha256") != digest_bytes(bindings.path.read_bytes())
            or state not in ("staging", "prepared", "selecting", "committed", "rolled-back")):
        raise ContractError("RECOVERY_INVALID: journal does not match the explicit bindings and operation")
    if cleanup_digest != "" and (not finished or cleanup_digest != digest_bytes(canonical_json(journal))):
        raise ContractError("RECOVERY_INVALID: cleanup checkpoint does not match the verified journal")
    entries = journal.get("entries", [])
    if (not isinstance(entries, list) or not entries or len(entries) > 100
            or any(not isinstance(item, dict) or set(item) != {"garden", "stage", "backup", "before", "after"}
                   or not all(isinstance(item[field], str) for field in ("garden", "stage", "backup", "before"))
                   or not re.fullmatch(r"sha256:[0-9a-f]{64}", item["before"])
                   or (item["after"] is not None if staging else
                       not isinstance(item["after"], str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", item["after"]))
                   or (token is not None and (item["stage"] != ".mindgarden-route-stage-" + token
                                              or item["backup"] != ".mindgarden-route-backup-" + token))
                   for item in entries)
            or len({item["garden"] for item in entries}) != len(entries)):
        raise ContractError("RECOVERY_INVALID: journal ownership entries are invalid")
    if staging:
        return discard_staging(bindings, path, journal, entries)
    checked = []
    for entry in entries:
        root = bindings.garden(entry["garden"])["root"]
        paths = {
            field: recovery_directory(root, entry[field], prefix)
            for field, prefix in (("stage", ".mindgarden-route-stage-"), ("backup", ".mindgarden-route-backup-"))
        }
        lock = safe_path(root, ".mindgarden-write.lock")
        expected_lock = lock_document(digest, token)
        if (lock.exists() and (not lock.is_file() or read_object(lock) != expected_lock)
                or not lock.exists() and (not finished or any(item.exists() for item in paths.values()))):
            raise ContractError("RECOVERY_LOCK: this operation does not own every target lock")
        canonical = safe_path(root, ".garden")
        current = garden_fingerprint(root) if canonical.exists() else None
        if current not in {None, entry["before"], entry["after"]}:
            raise ContractError("RECOVERY_CHANGED: retain the journal and backups; a target changed outside this operation")
        if finished and current != entry["after" if committed else "before"]:
            raise ContractError("RECOVERY_CHANGED: terminal output cannot be verified")
        if paths["backup"].exists() and not cleanup_digest:
            try:
                original = garden_fingerprint(root, garden_root=paths["backup"])
            except (OSError, KeyError, TypeError, ContractError):
                original = None
            if original != entry["before"]:
                raise ContractError("RECOVERY_CORRUPTED: retain the last original and restore a verified backup")
        if not finished and not paths["backup"].exists() and current != entry["before"]:
            raise ContractError("RECOVERY_MISSING: the original tree is unavailable; preserve all recovery evidence")
        checked.append((entry, root, paths, lock))
    if not finished:
        # Backups required for rollback stay exact and survive any failed restore.
        for _entry, root, paths, _lock in reversed(checked):
            if paths["backup"].exists():
                canonical = root / ".garden"
                if canonical.exists():
                    if paths["stage"].exists():
                        shutil.rmtree(paths["stage"])
                    os.replace(canonical, paths["stage"])
                os.replace(paths["backup"], canonical)
        for entry, root, _paths, _lock in checked:
            if garden_fingerprint(root) != entry["before"]:
                raise ContractError("RECOVERY_CHANGED: restored output cannot be verified")
    if not cleanup_digest:
        # Persist authorization before deleting any obsolete bytes. A retry can
        # then remove partial backup residue after rechecking all canonical trees.
        journal["state"] = "committed" if committed else "rolled-back"
        journal["cleanup_sha256"] = digest_bytes(canonical_json(journal))
        atomic_journal(path, journal)
    for _entry, _root, paths, _lock in checked:
        for temporary in paths.values():
            if temporary.exists():
                shutil.rmtree(temporary)
    for _entry, _root, _paths, lock in checked:
        lock.unlink(missing_ok=True)
    path.unlink()
    return {"schema": "mindgarden.routing-recovery/v1", "plan_sha256": digest,
            "state": "committed" if committed else "rolled-back", "gardens": len(checked)}


def apply_group(plans: dict[str, ChangePlan], reviewed_digest: str, *, expected_digest: str,
                bindings: LocalBindings, validate) -> bool:
    if reviewed_digest != expected_digest:
        raise ContractError("PLAN_STALE: routing digest differs from the reviewed operation")
    if not plans:
        return False
    journal_file = journal_path(bindings, expected_digest)
    with routing_writer(journal_file):
        return _apply_group(plans, expected_digest, bindings, validate, journal_file)


def _apply_group(plans, expected_digest, bindings, validate, journal_file) -> bool:
    if journal_file.exists():
        raise ContractError("RECOVERY_REQUIRED: recover the recorded routing operation before applying again")
    if len(plans) > 100:
        raise ContractError("ROUTE_BUDGET: a routing operation may modify at most 100 gardens")
    token = token_hex(16)
    stage_name, backup_name = ".mindgarden-route-stage-" + token, ".mindgarden-route-backup-" + token
    entries = []
    for garden, plan in sorted(plans.items()):
        root = plan.root
        if (safe_path(root, stage_name).exists() or safe_path(root, backup_name).exists()
                or lock_candidate(root, token).exists()):
            raise ContractError("RECOVERY_PATH: routing staging paths are already occupied")
        entries.append({"garden": garden, "stage": stage_name, "backup": backup_name,
                        "before": garden_fingerprint(root), "after": None})
    journal = {"schema": "mindgarden.routing-journal/v2", "plan_sha256": expected_digest,
               "bindings_sha256": digest_bytes(bindings.path.read_bytes()), "state": "staging",
               "token": token, "entries": entries}
    # The staging intent records ownership before the first target lock or copy.
    atomic_journal(journal_file, journal)
    try:
        for entry in entries:
            root = plans[entry["garden"]].root
            publish_routing_lock(root, expected_digest, token)
        completed = [plan.verify(plan.digest) for plan in plans.values()]
        if all(completed):
            validate({key: plan.root / ".garden" for key, plan in plans.items()})
            _recover_routing(bindings, journal_file, expected_digest)
            return False
        stages = {}
        for entry in entries:
            garden = entry["garden"]
            plan = plans[garden]
            stage = safe_path(plan.root, entry["stage"])
            stage.mkdir(mode=0o700)
            shutil.copytree(plan.root / ".garden", stage, dirs_exist_ok=True)
            for relative, content in sorted(plan.files.items()):
                destination = safe_path(stage, relative)
                destination.parent.mkdir(parents=True, exist_ok=True)
                if not destination.exists():
                    with destination.open("xb") as output:
                        output.write(content)
            stages[garden] = stage
            entry["after"] = garden_fingerprint(plan.root, garden_root=stage)
        validate(stages)
        for entry in entries:
            plan = plans[entry["garden"]]
            plan.verify(plan.digest)
            if garden_fingerprint(plan.root) != entry["before"]:
                raise ContractError("PLAN_STALE: canonical target changed during staging")
            if safe_path(plan.root, entry["backup"]).exists():
                raise ContractError("RECOVERY_PATH: unexpected backup path during staging")
        journal["state"] = "prepared"
        atomic_journal(journal_file, journal)
        journal["state"] = "selecting"
        atomic_journal(journal_file, journal)
        for entry in entries:
            root = plans[entry["garden"]].root
            os.replace(root / ".garden", root / entry["backup"])
            os.replace(root / entry["stage"], root / ".garden")
        journal["state"] = "committed"
        atomic_journal(journal_file, journal)
        _recover_routing(bindings, journal_file, expected_digest)
        return True
    except BaseException:
        if journal_file.exists():
            # If this fails, the journal and locks intentionally remain. Never
            # delete a last original merely to make a failed operation look clean.
            _recover_routing(bindings, journal_file, expected_digest)
        raise
