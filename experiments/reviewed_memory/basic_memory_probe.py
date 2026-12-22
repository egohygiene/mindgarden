#!/usr/bin/env python3
"""Qualify a pinned Basic Memory CLI against a disposable synthetic projection."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time


REVISION = "1dfd148a4aca198cfb3e1c0808fe82ca7315bc29"


class ProbeError(Exception):
    """A sanitized error that makes an incomplete evaluation explicit."""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checkout_receipt(upstream):
    git = ["git", "-C", str(upstream)]
    revision = subprocess.run(
        [*git, "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    ).stdout.strip()
    if (
        revision != REVISION
        or subprocess.run([*git, "diff", "HEAD", "--quiet"], timeout=10).returncode
    ):
        raise ProbeError(
            "the upstream checkout must have the exact revision and unmodified tracked files"
        )
    if not (upstream / ".venv/bin/bm").is_file():
        raise ProbeError(
            "install the pinned upstream environment with uv sync --frozen --no-dev"
        )
    return {
        "revision": revision,
        "license": "AGPL-3.0-or-later",
        "lock_sha256": digest(upstream / "uv.lock"),
    }


def run_native(lab, upstream, executable, *arguments):
    # Build an allowlist instead of inheriting configured providers or credentials.
    config = lab / "config"
    trace = lab / "network.trace"
    trace.unlink(missing_ok=True)
    environment = {
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "TMPDIR": str(lab / "temp"),
        "XDG_CONFIG_HOME": str(config),
        "XDG_CACHE_HOME": str(lab / "cache"),
        "HF_HOME": str(lab / "cache"),
        "BASIC_MEMORY_CONFIG_DIR": str(config),
        "BASIC_MEMORY_HOME": str(lab / "empty-project"),
        "BASIC_MEMORY_FORCE_LOCAL": "true",
        "BASIC_MEMORY_NO_PROMOS": "1",
        "BASIC_MEMORY_LOGFIRE_ENABLED": "false",
        "BASIC_MEMORY_SEMANTIC_SEARCH_ENABLED": "false",
        "BASIC_MEMORY_READ_ONLY": "true",
        "BASIC_MEMORY_INDEX_CHANGES": "false",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    python_root = (upstream / ".venv/bin/python").resolve().parent.parent
    command = [
        "bwrap",
        "--unshare-user",
        "--uid",
        "0",
        "--gid",
        "0",
        "--unshare-net",
        "--unshare-pid",
        "--die-with-parent",
        "--ro-bind",
        "/usr",
        "/usr",
        "--ro-bind",
        "/bin",
        "/bin",
        "--ro-bind",
        "/lib",
        "/lib",
        "--ro-bind-try",
        "/lib64",
        "/lib64",
        "--ro-bind",
        str(python_root),
        str(python_root),
        "--dir",
        "/root",
        "--ro-bind",
        str(lab / "passwd"),
        "/etc/passwd",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--ro-bind",
        str(upstream),
        str(upstream),
        "--bind",
        str(lab),
        str(lab),
        "--chdir",
        str(lab),
        "strace",
        "--seccomp-bpf",
        "-f",
        "-qq",
        "-e",
        "trace=network",
        "-o",
        str(trace),
        str(upstream / ".venv/bin" / executable),
        *arguments,
    ]
    started = time.monotonic()
    with subprocess.Popen(
        command,
        cwd=lab,
        env=environment,
        start_new_session=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ) as child:
        try:
            stdout, _ = child.communicate(timeout=45)
        except subprocess.TimeoutExpired as error:
            # Bound strace and its traced child together.
            signal_process_group(child.pid)
            child.communicate()
            raise ProbeError(f"native {executable} {arguments[0]} timed out") from error
    if not trace.is_file():
        raise ProbeError(
            "Bubblewrap network/filesystem isolation and strace are required on this Linux host"
        )
    network_lines = trace.read_text().splitlines()
    network_calls = [
        line for line in network_lines if re.search(r"\bAF_INET6?\b", line)
    ]
    return {
        "output": stdout,
        "exit_code": child.returncode,
        "elapsed_ms": round((time.monotonic() - started) * 1000),
        "inet_calls": len(network_calls),
        "inet_connect_or_send_calls": sum(
            bool(re.search(r"\b(connect|sendto|sendmsg|sendmmsg)\(", line))
            for line in network_calls
        ),
    }


def signal_process_group(pid):
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def write_note(path, note, **extra):
    metadata = {
        "title": note["title"],
        "scope": note["scope"],
        "source_id": note["id"],
        "source_revision": note["revision"],
        "category": note["category"],
        **extra,
    }
    header = "\n".join(
        f"{key}: {json.dumps(value, ensure_ascii=False)}"
        for key, value in metadata.items()
    )
    links = "\n".join(f"- related_to [[{link}]]" for link in note["links"])
    content = f"---\n{header}\n---\n\n# {note['title']}\n\n{note['body']}\n"
    if links:
        content += f"\n## Relations\n\n{links}\n"
    path.write_text(content, encoding="utf-8")


def note_checksums(paths):
    return {key: digest(path) for key, path in paths.items() if path.is_file()}


def changed_notes(before, after):
    return sorted(
        key for key in before.keys() | after.keys() if before.get(key) != after.get(key)
    )


def evaluate(lab, upstream, fixture_path):
    fixture = json.loads(fixture_path.read_text())
    if fixture.get("schema") != "mindgarden.reviewed-memory-comparison/v1":
        raise ProbeError("a versioned synthetic comparison fixture is required")
    notes = {note["id"]: note for note in fixture["notes"]}
    queries = {query["id"]: query for query in fixture["queries"]}
    names = notes.keys() | {note["scope"] for note in notes.values()}
    if any(not re.fullmatch(r"[a-z][a-z0-9-]{0,60}", value) for value in names):
        raise ProbeError("fixture names must be simple synthetic identifiers")
    for folder in ("config", "temp", "cache", "empty-project", "projection"):
        (lab / folder).mkdir()
    (lab / "passwd").write_text("root:x:0:0:disposable:/root:/bin/false\n")
    projects = {
        name: {"path": str(lab / "projection" / name), "mode": "local"}
        for name in sorted({note["scope"] for note in notes.values()})
    }
    for project in projects.values():
        Path(project["path"]).mkdir()
    (lab / "config/config.json").write_text(json.dumps({"projects": projects}))
    paths = {
        name: lab / "projection" / note["scope"] / f"{name}.md"
        for name, note in notes.items()
    }
    initial_fixture_hash = digest(fixture_path)
    for name, note in notes.items():
        write_note(paths[name], note)
    before_index = note_checksums(paths)
    measured = []

    def native(executable, *arguments):
        result = run_native(lab, upstream, executable, *arguments)
        measured.append(result)
        if result["exit_code"]:
            raise ProbeError(
                f"native {executable} {arguments[0]} exited {result['exit_code']}"
            )
        return result

    def index(project=None):
        selection = ("--project", project) if project else ()
        return native("bm", "reindex", "--full", "--search", *selection)

    def search(query, expected=None, *, all_projects=False, extra=()):
        selection = (
            ("--all-projects",) if all_projects else ("--project", query["scope"])
        )
        result = native(
            "bm",
            "tool",
            "search",
            query["query"],
            "--local",
            "--json",
            "--mode",
            "text",
            "--items",
            "note",
            "--page-size",
            "20",
            *selection,
            *extra,
        )
        hits = json.loads(result["output"])["results"]
        citations = [
            {
                "id": Path(hit["file_path"]).stem,
                "locator": hit.get("permalink"),
                "reported_revision": hit.get("metadata", {}).get("source_revision"),
                "exact_original": False,
            }
            for hit in hits
        ]
        expected = query["expected"] if expected is None else expected
        actual = [citation["id"] for citation in citations]
        return {
            "id": query["id"],
            "expected": expected,
            "actual": actual[:1],
            "additional_results": actual[1:],
            "match": actual[:1] == expected,
            "elapsed_ms": result["elapsed_ms"],
            "citations": citations,
            "body_bytes": sum(len(hit.get("content", "").encode()) for hit in hits),
        }, hits

    def source_read(name):
        result = native(
            "bm",
            "tool",
            "read",
            f"{name}.md",
            "--local",
            "--json",
            "--project",
            notes[name]["scope"],
        )
        payload = json.loads(result["output"])
        return {
            "reported_revision": payload["frontmatter"].get("source_revision"),
            "reported_source_id": payload["frontmatter"].get("source_id"),
            "checksum_matches_projection": payload["checksum"] == digest(paths[name]),
            "checksum_matches_input": payload["checksum"] == before_index[name],
        }

    installed = native(
        "python",
        "-I",
        "-B",
        "-c",
        (
            "import importlib.metadata as m, json, platform; "
            "print(json.dumps({'version':m.version('basic-memory'),'python':platform.python_version(),"
            "'package_count':sum(1 for _ in m.distributions())}))"
        ),
    )
    package = json.loads(installed["output"])
    if REVISION[:7] not in package["version"]:
        raise ProbeError(
            "the installed Basic Memory build does not identify the pinned revision"
        )
    index()
    after_index = note_checksums(paths)
    results = [search(query)[0] for query in queries.values()]
    widened, _ = search(queries["denied"], all_projects=True)
    context = native(
        "bm",
        "tool",
        "context",
        "atlas-review.md",
        "--local",
        "--json",
        "--project",
        "atlas",
        "--all-time",
    )
    context_groups = json.loads(context["output"])["results"]
    related = [item for group in context_groups for item in group["related_results"]]
    initial_read = source_read("atlas-briefing")
    after_reads = note_checksums(paths)
    lifecycle = []
    before_removal_bytes = 0
    for scenario in fixture["scenarios"]:
        operation = scenario["operation"]
        query = queries[scenario["query"]]
        evidence = {"operation": operation}
        if operation == "correction":
            name = scenario["note"]
            previous_body = notes[name]["body"]
            notes[name].update(body=scenario["body"], revision=scenario["revision"])
            write_note(paths[name], notes[name])
            index(query["scope"])
            evidence["read"] = source_read(name)
        elif operation == "delete":
            paths[scenario["note"]].unlink()
            index(query["scope"])
        elif operation == "revoke":
            name = scenario["note"]
            write_note(paths[name], notes[name], revoked=True)
            index(query["scope"])
            evidence["source_preserved"] = paths[name].is_file()
        elif operation == "expire":
            name = scenario["note"]
            write_note(paths[name], notes[name], expires_at=scenario["expires_at"])
            index(query["scope"])
            evidence["source_preserved"] = paths[name].is_file()
            evidence["scenario_evaluation_time"] = scenario["expires_at"]
            evidence["native_clock_advanced"] = False
            # The historical expiry control proves whether ordinary native lookup
            # honors the authored marker without shifting the system clock.
            write_note(paths[name], notes[name], expires_at="2000-01-01T00:00:00Z")
            index(query["scope"])
            past_expiry, _ = search(query, scenario["expected"])
            evidence["historical_expiry_control_returned"] = bool(past_expiry["actual"])
            write_note(paths[name], notes[name], expires_at=scenario["expires_at"])
            index(query["scope"])
        elif operation == "rebuild":
            databases = list((lab / "config").glob("*.db*"))
            if not databases:
                raise ProbeError(
                    "could not locate a Basic Memory database to remove before rebuild"
                )
            evidence["removed_databases"] = len(databases)
            for database in databases:
                database.unlink()
            index()
        elif operation == "remove":
            removal_started = time.monotonic()
            before_removal_bytes = sum(
                path.stat().st_size
                for path in (lab / "config").rglob("*")
                if path.is_file()
            )
            for name in ("config", "projection", "temp", "cache"):
                shutil.rmtree(lab / name)
            evidence["owned_copies_and_index_removed"] = not any(
                (lab / name).exists()
                for name in ("config", "projection", "temp", "cache")
            )
            evidence["canonical_fixture_unchanged"] = (
                digest(fixture_path) == initial_fixture_hash
            )
            evidence.update(
                expected=scenario["expected"],
                actual=[] if evidence["owned_copies_and_index_removed"] else None,
                elapsed_ms=round((time.monotonic() - removal_started) * 1000),
                observed_via="filesystem-removal",
                match=evidence["owned_copies_and_index_removed"]
                and evidence["canonical_fixture_unchanged"],
            )
            lifecycle.append(evidence)
            continue
        elif operation != "restart":
            raise ProbeError("unknown fixture lifecycle operation")
        observed, hits = search(query, scenario["expected"])
        if operation == "correction":
            evidence["replacement_text_returned"] = any(
                scenario["body"] in hit.get("content", "") for hit in hits
            )
            evidence["old_text_returned"] = any(
                previous_body in hit.get("content", "") for hit in hits
            )
        lifecycle.append(evidence | observed)

    return package | {
        "corpus_sha256": initial_fixture_hash,
        "query_limit": {"scored_results": 1, "retrieved_results": 20},
        "queries": results,
        "lifecycle": lifecycle,
        "read_citation": initial_read,
        "scope": {
            "project_selected_denial": next(
                result["match"] for result in results if result["id"] == "denied"
            ),
            "all_projects_result_ids": widened["actual"]
            + widened["additional_results"],
            "authored_denied_target_in_primary_body": any(
                "[[board-note]]" in (group["primary_result"].get("content") or "")
                for group in context_groups
            ),
            "authored_denied_target_in_relation_metadata": any(
                item.get("to_entity") == "board-note"
                or item.get("to_name") == "board-note"
                for item in related
            ),
            "denied_note_resolved_in_context": any(
                item.get("file_path") == "board-note.md" for item in related
            ),
            "denied_title_in_context": notes["board-note"]["title"]
            in context["output"],
            "denied_body_in_context": "velvet compass" in context["output"],
        },
        "source_writes": {
            "explicit_index": changed_notes(before_index, after_index),
            "read_only_runtime": changed_notes(after_index, after_reads),
        },
        "network": {
            "isolation": "Bubblewrap user/network/PID namespaces, read-only tools and disposable filesystem; strace -f --seccomp-bpf trace=network",
            "traced_commands": len(measured),
            "inet_calls": sum(item["inet_calls"] for item in measured),
            "inet_connect_or_send_calls": sum(
                item["inet_connect_or_send_calls"] for item in measured
            ),
            "model_calls": 0,
            "service_cost_usd": 0,
        },
        "resources": {
            "owned_index_config_and_log_bytes_before_removal": before_removal_bytes
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--upstream",
        type=Path,
        required=True,
        help="pinned checkout with its frozen .venv",
    )
    parser.add_argument(
        "--corpus", type=Path, required=True, help="committed synthetic corpus.json"
    )
    parser.add_argument(
        "--scratch-directory",
        type=Path,
        required=True,
        help="existing directory for a disposable lab",
    )
    args = parser.parse_args()
    receipt = {"candidate": "basic-memory", "revision": REVISION}
    try:
        upstream = args.upstream.resolve()
        receipt.update(checkout_receipt(upstream))
        with tempfile.TemporaryDirectory(
            prefix="basic-memory-probe-", dir=args.scratch_directory.resolve()
        ) as directory:
            receipt.update(evaluate(Path(directory), upstream, args.corpus.resolve()))
    except (
        ProbeError,
        OSError,
        subprocess.SubprocessError,
        json.JSONDecodeError,
    ) as error:
        reason = str(error) if isinstance(error, ProbeError) else type(error).__name__
        receipt.update(status="stopped", reason=reason)
        print(json.dumps(receipt, indent=2, sort_keys=True))
        return 2
    receipt.update(
        status="evaluated",
        configuration="local SQLite, text only, no cloud/index watcher/telemetry",
    )
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
