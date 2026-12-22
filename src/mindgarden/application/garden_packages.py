"""Explicit local selection of verified data-only garden packages."""

from pathlib import Path
import re

from ..adapters.federation_files import explicit_directory
from ..adapters.registry_files import (
    control_path,
    read_control,
    registry_writer,
    replace_registry,
)
from ..adapters.rendered_federation import read_rendered_bundle
from ..domain.contracts import (
    ContractRegistry,
    canonical_json,
    digest_bytes,
    strict_json,
)
from ..domain.validation import ContractError


def inspect_package(directory: Path, revision: str, manifest_sha256: str) -> dict:
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", revision) or not re.fullmatch(
        r"[0-9a-f]{64}", manifest_sha256
    ):
        raise ContractError(
            "PACKAGE_PIN: supply the exact descriptor revision and rendered manifest SHA-256"
        )
    if not directory.is_absolute() or ".." in directory.parts:
        raise ContractError(
            "PACKAGE_PATH: use an absolute supplied package directory without traversal"
        )
    _bundle, package = read_rendered_bundle(directory, manifest_sha256, revision)
    return package


def load_package_lock(path: Path, project: str) -> tuple[dict, str | None]:
    registry = ContractRegistry()
    empty = {
        "schema": "mindgarden.project-package-lock/v1",
        "classification": "machine-local-control",
        "publication": "never-exportable",
        "project": project,
        "packages": [],
    }
    if registry.errors(empty, "project-package-lock"):
        raise ContractError(
            "PACKAGE_PROJECT: supply a valid explicit project identifier"
        )
    raw = read_control(path, missing_ok=True)
    if raw is None:
        return empty, None
    lock = strict_json(raw)
    if registry.errors(lock, "project-package-lock") or lock["project"] != project:
        raise ContractError(
            "PACKAGE_LOCK: lock is invalid or belongs to a different project"
        )
    gardens = [package["publisher"]["garden"] for package in lock["packages"]]
    publishers = {package["publisher"]["canonical_uri"] for package in lock["packages"]}
    if gardens != sorted(set(gardens)) or len(publishers) != len(gardens):
        raise ContractError(
            "PACKAGE_LOCK: package publisher identities must be unique and ordered"
        )
    return lock, digest_bytes(raw)


def change_package_selection(
    lock_path: Path,
    project: str,
    *,
    remove: str | None = None,
    directory: Path | None = None,
    revision: str | None = None,
    manifest_sha256: str | None = None,
    reviewed_digest: str | None = None,
) -> dict:
    path = control_path(lock_path)
    current, previous_sha256 = load_package_lock(path, project)
    packages = {
        package["publisher"]["garden"]: package for package in current["packages"]
    }
    if remove is not None:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", remove):
            raise ContractError(
                "PACKAGE_PIN: supply the selected garden identifier to remove"
            )
        action = "remove"
        garden = remove
        state = "removed" if packages.pop(garden, None) is not None else "unchanged"
    else:
        action = "select"
        if directory is None or revision is None or manifest_sha256 is None:
            raise ContractError(
                "PACKAGE_PIN: supply the package directory and both exact pins"
            )
        if not directory.is_absolute() or ".." in directory.parts:
            raise ContractError(
                "PACKAGE_PATH: use an absolute supplied package directory without traversal"
            )
        directory = explicit_directory(directory)
        if path == directory or directory in path.parents:
            raise ContractError(
                "PACKAGE_PATH: keep project control files outside the supplied package"
            )
        package = inspect_package(directory, revision, manifest_sha256)
        publisher = package["publisher"]
        garden = publisher["garden"]
        previous = packages.get(garden)
        if (previous is not None and previous["publisher"] != publisher) or any(
            other != garden
            and existing["publisher"]["canonical_uri"] == publisher["canonical_uri"]
            for other, existing in packages.items()
        ):
            raise ContractError(
                "PACKAGE_CONFLICT: the supplied publisher conflicts with another selected identity"
            )
        state = (
            "unchanged" if previous == package else "updated" if previous else "added"
        )
        packages[garden] = package

    result = {**current, "packages": [packages[key] for key in sorted(packages)]}
    if ContractRegistry().errors(result, "project-package-lock"):
        raise ContractError(
            "PACKAGE_BUDGET: a project lock supports up to 16 selected packages"
        )
    plan = {
        "schema": "mindgarden.project-package-plan/v1",
        "classification": current["classification"],
        "publication": current["publication"],
        "action": action,
        "garden": garden,
        "state": state,
        "current_sha256": previous_sha256,
        "destination_sha256": digest_bytes(str(path).encode("utf8")),
        "result": result,
    }
    if action == "select":
        plan["input_location_sha256"] = digest_bytes(str(directory).encode("utf8"))
    plan_digest = digest_bytes(canonical_json(plan))
    if reviewed_digest is not None and plan_digest != reviewed_digest:
        raise ContractError(
            "PACKAGE_PLAN_STALE: re-preview with the current project lock and exact package"
        )
    applied = reviewed_digest is not None and state != "unchanged"
    if applied:

        def verify_inputs():
            if (
                action == "select"
                and inspect_package(directory, revision, manifest_sha256) != package
            ):
                raise ContractError(
                    "PACKAGE_PLAN_STALE: supplied package changed after preview"
                )

        with registry_writer(path):
            replace_registry(
                path,
                canonical_json(result),
                expected_sha256=previous_sha256,
                verify_inputs=verify_inputs,
            )
    return {**plan, "plan_sha256": plan_digest, "applied": applied}


def run_garden_package(arguments) -> int:
    if arguments.operation == "inspect":
        result = inspect_package(
            arguments.directory, arguments.revision, arguments.manifest_sha256
        )
    elif arguments.operation == "list":
        result, _digest = load_package_lock(arguments.lock, arguments.project)
    else:
        if arguments.apply != (arguments.plan_digest is not None):
            raise ContractError(
                "PACKAGE_PLAN_DIGEST: use --apply together with the exact --plan-digest"
            )
        selection = (
            {"remove": arguments.garden_id}
            if arguments.operation == "remove"
            else {
                "directory": arguments.directory,
                "revision": arguments.revision,
                "manifest_sha256": arguments.manifest_sha256,
            }
        )
        result = change_package_selection(
            arguments.lock,
            arguments.project,
            reviewed_digest=arguments.plan_digest,
            **selection,
        )
    print(canonical_json(result).decode(), end="")
    return 0
