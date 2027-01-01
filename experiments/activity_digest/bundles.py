"""Read selected, ingested Mindcap history through a live private Garden session."""

import re
import sys
from argparse import ArgumentParser
from datetime import UTC, datetime
from pathlib import Path

from experiments.incremental_updates.model import Evidence
from mindgarden.adapters.captured_source import CapturedSourceAdapter
from mindgarden.application.query import QueryContext
from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json
from mindgarden.domain.scope import local_scope
from mindgarden.domain.source_access import source_grants
from mindgarden.domain.sources import normalize_source
from mindgarden.domain.validation import ContractError

from .handoff import MAX_BYTES, consume, decode_cursor, load
from .model import Grant, Observation, read_activity

PROFILE = "github-work-history/v1"
MIME = "application/vnd.mindcap.captured-source+zip"
ERROR = "ACTIVITY_UNAVAILABLE: verify the selection, source grants and archive chain."


def require(condition):
    if not condition:
        raise ContractError(ERROR)


def instant(value):
    time = datetime.fromisoformat(value)
    require(time.tzinfo is not None)
    return time.astimezone(UTC)


def _units(bundle, repository, grants):
    """Project only repository, issue and PR units with exact source authority."""
    selected = {}
    for unit in bundle.units:
        data = strict_json(unit.content)
        require(
            isinstance(data, dict)
            and data.get("profile") == PROFILE
            and data.get("repository") == repository
        )
        kind, identity = data["kind"], data["id"]
        require(unit.identity == f"captured:{repository}:{kind}:{identity}")
        if kind in {"commit", "tag", "release"}:
            continue
        require(kind in {"repository", "issue", "pull-request"})
        digest = digest_bytes(unit.content)
        member = f"normalized/{kind}-{identity}.json"
        require(
            unit.media_type == "application/json"
            and unit.locators == ("artifact",)
            and unit.metadata["identity_basis"] == "observed"
            and unit.metadata["original_selector"]
            == {"member": member, "member_sha256": digest}
        )
        source = grants.get((unit.identity, digest))
        require(source is not None and (kind, identity) not in selected)
        selected[kind, identity] = (
            data,
            Evidence(source, "sha256:" + digest, "artifact", digest),
        )
    return selected


def _observations(bundle, repository, grants, latest):
    rows = _units(bundle, repository, grants)
    info, _ = rows["repository", repository]
    name, revision = info["name"], info["revision"]
    base = "https://github.com/" + name
    require(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", name)
        and name.split("/")[1] not in {".", ".."}
        and re.fullmatch("[a-f0-9]{40}", revision)
        and info["url"] == base
        and info["source"] == repository
        and info["visibility"] in {"public", "private", "internal"}
        and info["state"] == bundle.metadata["status"]
        and (info["state"] == "partial") == bool(bundle.metadata["warnings"])
    )
    result = []
    for (kind, identity), (data, evidence) in rows.items():
        if kind == "repository":
            require(identity == repository and "number" not in data)
            label, observed = name, bundle.metadata["captured_at"]
        else:
            number = data["number"]
            route = "pull" if kind == "pull-request" else "issues"
            require(
                type(number) is int
                and number > 0
                and re.fullmatch("[1-9][0-9]{0,18}", identity)
                and data["url"] == f"{base}/{route}/{number}"
            )
            label, observed = data["url"], data["updated_at"]
        row = Observation(
            repository,
            identity,
            kind,
            label,
            data["state"],
            "personal",
            instant(observed).strftime("%Y-%m-%dT%H:%M:%SZ"),
            revision,
            data.get("number"),
            evidence,
        )
        # The latest capture time is shown separately. Re-observing the same
        # member at a newer head does not create another change to that object.
        if latest.get(row.key) != evidence:
            result.append(row)
            latest[row.key] = evidence
    return tuple(result), info


def _history(context, garden, repositories, captures):
    context.require("source-evidence")
    context.require("assets")
    grants = source_grants(context.session)
    require(
        grants
        and repositories
        and all(re.fullmatch("github-[1-9][0-9]{0,18}", repo) for repo in repositories)
    )
    require(0 < len(captures) <= min(64, context.session["budgets"]["max_candidates"]))
    require(set(context.bindings.gardens) == {garden})
    snapshot = context.snapshots()[garden]
    authorized = {}
    scopes = []
    for (owner, source), revision in grants.items():
        if owner != garden:
            continue
        record = snapshot.records[source]
        digest = digest_bytes(snapshot.contents[source])
        require(revision == "sha256:" + digest)
        scopes.append(context.scope_for(garden, record))
        authorized[record["x-source-identity"], digest] = source
    heads, latest, observations = {}, {}, []
    for capture in captures:
        record = snapshot.records[capture]
        require(
            record["schema"] == "mindgarden.source/v1"
            and record["kind"] == "captured"
            and record["media_type"] == MIME
            and context.allowed(garden, record)
        )
        scopes.append(context.scope_for(garden, record))
        payload = snapshot.contents[capture]
        require(len(payload) <= 8 * 1024 * 1024)
        digest = digest_bytes(payload)
        bundle = normalize_source(CapturedSourceAdapter(), payload, {})
        meta = bundle.metadata
        repo = meta["source_id"]
        require(
            meta["source_type"] == "github"
            and repo in repositories
            and record["x-adapter"]["metadata"] == meta
        )
        previous = heads.get(repo)
        if previous and previous["sha256"] == digest:
            continue
        require(
            meta["previous_bundle_sha256"] == (previous["sha256"] if previous else None)
        )
        rows, info = _observations(bundle, repo, authorized, latest)
        if previous:
            require(
                instant(meta["captured_at"]) >= instant(previous["captured_at"])
                and previous["visibility"] == info["visibility"]
                and (previous["status"] != "partial" or meta["status"] == "partial")
            )
        observations.append(rows)
        heads[repo] = {
            "capture": capture,
            "sha256": digest,
            "captured_at": meta["captured_at"],
            "status": meta["status"],
            "visibility": info["visibility"],
            "revision": info["revision"],
        }
    require(
        heads.keys() == repositories
        and len(latest) <= context.session["budgets"]["max_results"]
        and context.output_scope(scopes) == local_scope(publication="never-exportable")
    )
    return tuple(observations), heads


def project(
    context: QueryContext,
    garden,
    repositories,
    captures,
    *,
    previous=None,
    response=None,
    prefer_smaller=False,
):
    """Emit or reopen a receipt stream under this session's current authority."""
    try:
        selected = frozenset(repositories)
        history, heads = _history(context, garden, selected, captures)
        reader = digest_bytes(context.session["id"].encode())[:32]
        grant = Grant(reader, selected, "personal", garden)
        cursor = None
        if previous is not None:
            try:
                cursor = decode_cursor(previous["digest"])
            except (TypeError, ValueError, KeyError):
                pass  # An unusable cursor gets the current authorized baseline.
        read = read_activity(history, grant, cursor)
        if prefer_smaller and read.batch.checkpoint is None:
            baseline = read_activity(history, grant)
            if len(canonical_json(baseline.document())) < len(
                canonical_json(read.document())
            ):
                read = baseline
        document = {
            "schema": "mindgarden.experimental-captured-activity/v1",
            "garden": garden,
            "heads": heads,
            "digest": read.document(),
        }
        if response is not None:
            # Never echo rows supplied by a reader without checking the live view.
            require(canonical_json(response) == canonical_json(document))
            replay = consume(
                grant,
                response["digest"],
                previous["digest"] if read.batch.checkpoint is None else None,
            )
            require(replay == read_activity(history, grant))
            document["digest"] = replay.document()
        content = canonical_json(document)
        require(
            len(content)
            <= min(MAX_BYTES, context.session["budgets"]["max_context_bytes"])
        )
        context.ensure_output(content)
        return document
    except (
        KeyError,
        TypeError,
        ValueError,
        AttributeError,
        OverflowError,
        PermissionError,
    ) as error:
        raise ContractError(ERROR) from error


def main(arguments=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--local-config", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--garden-id", required=True)
    parser.add_argument(
        "--repository", action="append", required=True, help="Stable github-<id>"
    )
    parser.add_argument(
        "--capture",
        action="append",
        required=True,
        help="Captured source ID, oldest first",
    )
    parser.add_argument(
        "--previous", type=Path, help="Reader's earlier private baseline"
    )
    parser.add_argument(
        "--response", type=Path, help="Verify and apply a returned change stream"
    )
    parser.add_argument(
        "--prefer-smaller",
        action="store_true",
        help="Return a baseline if it uses fewer bytes than the receipts",
    )
    args = parser.parse_args(arguments)
    try:
        context = QueryContext.load(
            args.local_config, args.scope, garden_ids={args.garden_id}
        )
        result = project(
            context,
            args.garden_id,
            args.repository,
            args.capture,
            previous=load(args.previous) if args.previous else None,
            response=load(args.response) if args.response else None,
            prefer_smaller=args.prefer_smaller,
        )
        content = canonical_json(result)
        context.ensure_output(content)
    except (ContractError, OSError, ValueError, TypeError, RecursionError):
        print(ERROR, file=sys.stderr)
        return 3
    sys.stdout.buffer.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
