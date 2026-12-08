"""Single-writer multi-garden staging with a private, recoverable operation journal."""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import tempfile

from ..domain.contracts import canonical_json, digest_bytes, read_object, safe_path
from ..domain.validation import ContractError
from .bindings import LocalBindings, garden_fingerprint
from .changes import ChangePlan


def atomic_journal(path: Path, document: dict) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".mindgarden-journal-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            output.write(canonical_json(document)); output.flush(); os.fsync(output.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def journal_path(bindings: LocalBindings, digest: str) -> Path:
    if len(digest) != 64 or any(value not in "0123456789abcdef" for value in digest):
        raise ContractError("RECOVERY_DIGEST: supply the exact routing plan digest")
    return safe_path(bindings.path.parent, ".mindgarden-route-" + digest + ".json")


def recovery_directory(root: Path, name: str, prefix: str) -> Path:
    # The journal records a direct child created by mkdtemp, never a user path.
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


def recover_routing(bindings: LocalBindings, digest: str) -> dict:
    """Roll back an interrupted selection, or finalize an already committed journal."""
    path = journal_path(bindings, digest)
    journal = read_object(path)
    state = journal.get("state")
    committed = state == "committed"
    finished = state in ("committed", "rolled-back")
    cleanup_digest = journal.pop("cleanup_sha256", "")
    if (journal.get("schema") != "mindgarden.routing-journal/v1" or journal.get("plan_sha256") != digest
            or journal.get("bindings_sha256") != digest_bytes(bindings.path.read_bytes())
            or state not in ("prepared", "selecting", "committed", "rolled-back")):
        raise ContractError("RECOVERY_INVALID: journal does not match the explicit bindings and operation")
    if cleanup_digest != "" and (not finished or cleanup_digest != digest_bytes(canonical_json(journal))):
        raise ContractError("RECOVERY_INVALID: cleanup checkpoint does not match the verified journal")
    entries = journal.get("entries", [])
    if (not isinstance(entries, list) or not entries or len(entries) > 100
            or any(not isinstance(item, dict) or set(item) != {"garden", "stage", "backup", "before", "after"}
                   or not all(isinstance(item[field], str) for field in item)
                   or any(not re.fullmatch(r"sha256:[0-9a-f]{64}", item[field]) for field in ("before", "after"))
                   for item in entries)
            or len({item["garden"] for item in entries}) != len(entries)):
        raise ContractError("RECOVERY_INVALID: journal ownership entries are invalid")
    checked = []
    for entry in entries:
        root = bindings.garden(entry["garden"])["root"]
        paths = {
            field: recovery_directory(root, entry[field], prefix)
            for field, prefix in (("stage", ".mindgarden-route-stage-"), ("backup", ".mindgarden-route-backup-"))
        }
        lock = safe_path(root, ".mindgarden-write.lock")
        expected_lock = {"schema": "mindgarden.routing-lock/v1", "plan_sha256": digest}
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
    if journal_file.exists():
        raise ContractError("RECOVERY_REQUIRED: recover the recorded routing operation before applying again")
    locks: list[Path] = []
    temporaries: list[Path] = []
    journaled = False
    journal = {"schema": "mindgarden.routing-journal/v1", "plan_sha256": expected_digest,
               "bindings_sha256": digest_bytes(bindings.path.read_bytes()), "state": "prepared", "entries": []}
    try:
        for _garden, plan in sorted(plans.items()):
            lock = safe_path(plan.root, ".mindgarden-write.lock")
            try:
                descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError as error:
                raise ContractError("WRITE_LOCKED: another operation or recovery owns a target") from error
            # Exclusive creation gives this operation ownership even if writing
            # or closing the descriptor fails before a journal exists.
            locks.append(lock)
            with os.fdopen(descriptor, "wb") as output:
                output.write(canonical_json({"schema": "mindgarden.routing-lock/v1", "plan_sha256": expected_digest}))
        completed = [plan.verify(plan.digest) for plan in plans.values()]
        if all(completed):
            validate({key: plan.root / ".garden" for key, plan in plans.items()})
            return False
        stages = {}
        for garden, plan in sorted(plans.items()):
            stage = Path(tempfile.mkdtemp(prefix=".mindgarden-route-stage-", dir=plan.root))
            temporaries.append(stage)
            shutil.copytree(plan.root / ".garden", stage, dirs_exist_ok=True)
            for relative, content in sorted(plan.files.items()):
                destination = safe_path(stage, relative)
                destination.parent.mkdir(parents=True, exist_ok=True)
                if not destination.exists():
                    with destination.open("xb") as output:
                        output.write(content)
            stages[garden] = stage
            backup = Path(tempfile.mkdtemp(prefix=".mindgarden-route-backup-", dir=plan.root)); backup.rmdir()
            journal["entries"].append({"garden": garden, "stage": stage.name, "backup": backup.name,
                                       "before": garden_fingerprint(plan.root),
                                       "after": garden_fingerprint(plan.root, garden_root=stage)})
        validate(stages)
        for plan in plans.values():
            plan.verify(plan.digest)
        atomic_journal(journal_file, journal)
        journaled = True
        journal["state"] = "selecting"; atomic_journal(journal_file, journal)
        for entry in journal["entries"]:
            root = plans[entry["garden"]].root
            os.replace(root / ".garden", root / entry["backup"])
            os.replace(root / entry["stage"], root / ".garden")
        journal["state"] = "committed"; atomic_journal(journal_file, journal)
        recover_routing(bindings, expected_digest)
        return True
    except BaseException:
        if journal_file.exists():
            # If this fails, the journal and locks intentionally remain. Never
            # delete a last original merely to make a failed operation look clean.
            recover_routing(bindings, expected_digest)
        raise
    finally:
        if not journaled and not journal_file.exists():
            for path in temporaries:
                if path.exists():
                    shutil.rmtree(path)
            for lock in locks:
                lock.unlink(missing_ok=True)
