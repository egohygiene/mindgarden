"""Manage the bundled Codex skill in an explicitly selected workspace."""

from argparse import Namespace
from contextlib import ExitStack
import os
from pathlib import Path
from secrets import token_hex
import stat
import sys

from ..adapters.native_paths import require_canonical_path
from ..adapters.registry_acl import require_no_extended_acl
from ..domain.contracts import canonical_json, digest_bytes
from ..domain.validation import ContractError


SKILL_NAME = "mindgarden-onboarding"
SKILL_FILE = "SKILL.md"
WORKSPACE_SKILL = Path(".agents", "skills", SKILL_NAME, SKILL_FILE)
PROFILE_SKILL = Path("profiles", "agent", SKILL_NAME, SKILL_FILE)
MAX_SKILL_BYTES = 65536


def bundled_skill() -> bytes:
    for base in (
        Path(__file__).resolve().parents[3],
        Path(sys.prefix) / "share/mindgarden",
    ):
        try:
            with (base / PROFILE_SKILL).open("rb") as source:
                content = source.read(MAX_SKILL_BYTES + 1)
        except FileNotFoundError:
            continue
        if 0 < len(content) <= MAX_SKILL_BYTES:
            return content
        break
    raise ContractError(
        "SKILL_BUNDLE: install a complete Mindgarden package with the onboarding skill"
    )


def require_exclusive_access(descriptor: int) -> None:
    try:
        require_no_extended_acl(descriptor)
    except ContractError as error:
        raise ContractError(
            "SKILL_PERMISSIONS: extended workspace permissions need local review"
        ) from error


def owned_directory(
    stack: ExitStack, path: str | Path, *, parent: int | None = None
) -> int:
    descriptor = os.open(
        path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent
    )
    stack.callback(os.close, descriptor)
    info = os.fstat(descriptor)
    if info.st_uid != os.getuid() or info.st_mode & 0o022:
        raise ContractError(
            "SKILL_PERMISSIONS: select directories you own with no group or public write access"
        )
    require_exclusive_access(descriptor)
    return descriptor


def read_installed_skill(directory: int, path: Path) -> bytes | None:
    try:
        descriptor = os.open(
            SKILL_FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
    except FileNotFoundError:
        return None
    try:
        info = os.fstat(descriptor)
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.getuid()
            or info.st_mode & 0o022
        ):
            raise ContractError(
                "SKILL_PATH: check that the skill is an owned regular file"
            )
        require_canonical_path(descriptor, path, code="SKILL_PATH")
        require_exclusive_access(descriptor)
        with os.fdopen(descriptor, "rb", closefd=False) as source:
            content = source.read(MAX_SKILL_BYTES + 1)
        if len(content) > MAX_SKILL_BYTES:
            raise ContractError("SKILL_BUDGET: preserve the existing skill for review")
        return content
    finally:
        os.close(descriptor)


def install_skill(directory: int, content: bytes) -> None:
    staged = ".mindgarden-stage-" + token_hex(12)
    descriptor = os.open(
        staged,
        os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
        0o600,
        dir_fd=directory,
    )
    try:
        with os.fdopen(descriptor, "wb") as output:
            require_exclusive_access(output.fileno())
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        os.link(
            staged,
            SKILL_FILE,
            src_dir_fd=directory,
            dst_dir_fd=directory,
            follow_symlinks=False,
        )
    except FileExistsError as error:
        raise ContractError(
            "SKILL_CONFLICT: preserve the existing workspace skill and inspect it again"
        ) from error
    finally:
        os.unlink(staged, dir_fd=directory)
    os.fsync(directory)


def update_workspace_skill(
    workspace: Path, operation: str, approved: str | None
) -> dict:
    if sys.platform not in {"linux", "darwin"}:
        raise ContractError(
            "SKILL_PLATFORM: workspace skill management is supported on Linux and macOS"
        )
    import fcntl

    workspace = workspace.expanduser().absolute()
    content = bundled_skill()
    checksum = digest_bytes(content)
    if operation != "inspect" and approved != checksum:
        raise ContractError(
            "SKILL_APPROVAL: review and supply the exact bundled skill SHA-256"
        )
    try:
        if (
            workspace != workspace.resolve(strict=True)
            or workspace in {Path(workspace.anchor), Path.home().resolve()}
            or any(part in {".git", ".garden"} for part in workspace.parts)
        ):
            raise ContractError(
                "SKILL_PATH: select one physical project workspace outside global skill locations and garden records"
            )
        with ExitStack() as stack:
            directory = owned_directory(stack, workspace)
            require_canonical_path(directory, workspace, code="SKILL_PATH")
            try:
                fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise ContractError(
                    "SKILL_LOCKED: another skill operation owns this workspace"
                ) from error
            local = workspace
            for component in WORKSPACE_SKILL.parent.parts:
                try:
                    directory = owned_directory(stack, component, parent=directory)
                except FileNotFoundError:
                    if operation != "install":
                        return skill_report(checksum, "absent")
                    try:
                        os.mkdir(component, 0o700, dir_fd=directory)
                    except FileExistsError:
                        pass
                    directory = owned_directory(stack, component, parent=directory)
                local /= component
                require_canonical_path(directory, local, code="SKILL_PATH")
            existing = read_installed_skill(directory, local / SKILL_FILE)
            if existing is not None and existing != content:
                if operation == "inspect":
                    return skill_report(checksum, "different")
                raise ContractError(
                    "SKILL_CONFLICT: preserve the existing workspace skill; it differs from the reviewed bundle"
                )
            if operation == "install" and existing is None:
                install_skill(directory, content)
                return skill_report(checksum, "installed", changed=True)
            if operation == "remove" and existing is not None:
                os.unlink(SKILL_FILE, dir_fd=directory)
                os.fsync(directory)
                return skill_report(checksum, "absent", changed=True)
    except (OSError, RuntimeError) as error:
        raise ContractError(
            "SKILL_IO: verify the selected workspace and inspect the skill before retrying"
        ) from error
    return skill_report(checksum, "installed" if existing is not None else "absent")


def skill_report(checksum: str, status: str, *, changed: bool = False) -> dict:
    return {
        "skill": SKILL_NAME,
        "location": WORKSPACE_SKILL.as_posix(),
        "sha256": checksum,
        "status": status,
        "changed": changed,
    }


def run_workspace_skill(arguments: Namespace) -> int:
    report = update_workspace_skill(
        arguments.workspace, arguments.operation, arguments.skill_sha256
    )
    sys.stdout.write(canonical_json(report).decode())
    return 0
