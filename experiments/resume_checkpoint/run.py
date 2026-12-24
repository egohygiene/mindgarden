"""Try an offline pause, switch, and return plan in fictional local Gardens."""

from argparse import ArgumentParser
from datetime import datetime, timedelta
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from mindgarden.adapters.registry_files import (
    control_path,
    create_control,
    read_control,
    registry_writer,
)
from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import build_index
from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json
from mindgarden.domain.validation import ContractError

from .fixture import NOTE_ID, TASKS, setup

CHECKPOINT_SCHEMA = "mindgarden.experiment.resume-checkpoint/v1"
MAX_ACTION = 180
MAX_BYTES = 2048
TTL = timedelta(hours=1)


def authorized_context(workspace, garden, scope_path, clock):
    if read_control(workspace / "fixture.json", max_bytes=MAX_BYTES) != canonical_json(
        {"fixture": "resume-checkpoint/v1"}
    ):
        raise ContractError("CHECKPOINT_WORKSPACE: isolated fictional fixture required")
    context = QueryContext.load(
        workspace / "bindings.json",
        scope_path or (workspace / f"{garden}.session.json"),
        garden_ids={garden},
        clock=clock,
    )
    context.require("evidence")
    if (
        context.session["execution"] != "offline"
        or context.session["publication_authority"] != "never-exportable"
        or context.bindings.garden(garden)["scope"]["visibility"] != "personal"
    ):
        raise ContractError("CHECKPOINT_SCOPE: owner-only offline scope required")
    return context


def authorized_link(context, garden):
    index = build_index(context, projection="evidence")
    note = next(
        (
            item
            for item in index["records"]
            if item["reference"]["garden"] == garden
            and item["reference"]["id"] == NOTE_ID
        ),
        None,
    )
    if not note or len(note["sources"]) != 1:
        raise ContractError("CHECKPOINT_LINK: exact reviewed selection unavailable")
    citation = note["sources"][0]
    evidence = resolve_evidence(context, **citation)
    fingerprint = digest_bytes(
        canonical_json({"reference": note["reference"], "citation": citation})
    )
    return fingerprint, {
        "citation": citation,
        "excerpt": evidence["text"],
        "trust": evidence["trust"],
    }


def validate_action(text):
    if (
        not isinstance(text, str)
        or not 1 <= len(text) <= MAX_ACTION
        or not text.isprintable()
        or not text.strip()
    ):
        raise ValueError("Use one nonempty action line up to 180 characters.")
    return text.strip()


def session_identity(context):
    return digest_bytes(context.session["id"].encode("utf-8"))


def read_checkpoint(path, context):
    raw = read_control(path, missing_ok=True, max_bytes=MAX_BYTES)
    if raw is None:
        return None
    state = strict_json(raw)
    if (
        not isinstance(state, dict)
        or set(state)
        != {"schema", "expires_at", "session_sha256", "selection_sha256", "next_action"}
        or state["schema"] != CHECKPOINT_SCHEMA
        or not all(isinstance(value, str) for value in state.values())
        or state["session_sha256"] != session_identity(context)
        or not re.fullmatch(r"[0-9a-f]{64}", state["selection_sha256"])
        or datetime.fromisoformat(state["expires_at"]).utcoffset() is None
    ):
        raise ContractError("CHECKPOINT_INVALID: local checkpoint is unavailable")
    validate_action(state["next_action"])
    return state


def save_checkpoint(context, path, fingerprint, action):
    expiry = min(
        context.clock() + TTL, datetime.fromisoformat(context.session["expires_at"])
    )
    state = {
        "schema": CHECKPOINT_SCHEMA,
        "session_sha256": session_identity(context),
        "selection_sha256": fingerprint,
        "expires_at": expiry.isoformat(timespec="seconds"),
        "next_action": validate_action(action),
    }
    with registry_writer(path):
        previous = read_checkpoint(path, context)
        if state != previous:
            with TemporaryDirectory(
                prefix=".resume-stage-", dir=path.parent
            ) as staging:
                staged = Path(staging) / "checkpoint.json"
                create_control(staged, canonical_json(state))
                context.check_live()
                os.replace(staged, path)
    return context.finalize({"status": "paused"})


def checkpoint(
    workspace, garden, command, *, scope_path=None, action=None, skip=False, clock=None
):
    if command == "pause" and skip:
        return {"status": "skipped"}
    try:
        context = authorized_context(workspace, garden, scope_path, clock)
        path = control_path(workspace / "checkpoints" / f"{garden}.json")
        if command == "discard":
            with registry_writer(path):
                if read_checkpoint(path, context) is not None:
                    context.check_live()
                    path.unlink(missing_ok=True)
            return context.finalize({"status": "discarded"})
        fingerprint, link = authorized_link(context, garden)
        if command == "pause":
            if action is None:
                return context.finalize(
                    {"status": "suggestion", "next_action": TASKS[garden][1]}
                )
            return save_checkpoint(context, path, fingerprint, action)
        state = read_checkpoint(path, context)
        if state is None or context.clock() >= datetime.fromisoformat(
            state["expires_at"]
        ):
            return context.finalize({"status": "unavailable"})
        if fingerprint != state["selection_sha256"]:
            return context.finalize({"status": "needs-review"})
        if command == "open":
            return context.finalize({"status": "opened", **link})
        return context.finalize(
            {"status": "ready", "next_action": state["next_action"]}
        )
    except (ContractError, OSError, ValueError, TypeError):
        return {"status": "unavailable"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=("setup", "pause", "show", "open", "discard")
    )
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--garden", choices=tuple(TASKS), default="copy-proof")
    parser.add_argument(
        "--scope", type=Path, help="Supply an explicit alternate fixture session."
    )
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument(
        "--next-action", help="Explicitly save this one-line action when pausing."
    )
    choice.add_argument(
        "--skip",
        action="store_true",
        help="Leave immediately without storing a new checkpoint.",
    )
    args = parser.parse_args()
    if args.command != "pause" and (args.next_action is not None or args.skip):
        parser.error("--next-action and --skip apply only to pause")
    if args.next_action is not None:
        try:
            validate_action(args.next_action)
        except ValueError as error:
            parser.error(str(error))
    workspace = args.workspace.absolute()
    if args.command == "setup":
        setup(workspace)
        result = {"status": "prepared"}
    else:
        result = checkpoint(
            workspace,
            args.garden,
            args.command,
            scope_path=args.scope,
            action=args.next_action,
            skip=args.skip,
        )
    print(canonical_json(result).decode(), end="")
    return int(result["status"] in {"unavailable", "needs-review"})


if __name__ == "__main__":
    raise SystemExit(main())
