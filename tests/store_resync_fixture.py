"""A synthetic selected-source to JSON/SQLite resync and recovery checkpoint."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
from unittest.mock import patch

from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import rank
from mindgarden.application.storage import open_vault
from mindgarden.application.bindings import LocalBindings
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object, safe_path
from mindgarden.interfaces.cli import main
from tests.consultation_fixture import cli
from tests.drive_capture_fixture import create_capture_fixture
from tests.support_v1 import FIXTURES, TIME, add_knowledge, reference, write_json, write_session


def reviewed(arguments):
    preview = cli(arguments)
    return cli(arguments + ["--apply", "--plan-digest", preview["plan_sha256"]])


def refused(arguments, diagnostic):
    with redirect_stdout(io.StringIO()) as output, redirect_stderr(io.StringIO()) as errors:
        assert main(arguments) == 3
    assert output.getvalue() == ""
    assert diagnostic in errors.getvalue()


def set_text(provider, identity, content, version):
    provider.data[identity] = content
    provider.items[identity].update(
        mimeType="text/plain", size=str(len(content)), version=version,
        md5Checksum=hashlib.md5(content, usedforsecurity=False).hexdigest(),
    )


def capture_import(fixture, number):
    root = fixture["root"]
    destination = root / f"capture-{number}"
    arguments = ["capture", "drive", "--input", str(fixture["binding_path"]),
                 "--local-config", str(fixture["configuration"]),
                 "--vault-id", "synthetic-vault", "--output-directory", str(destination)]
    if number > 1:
        arguments += ["--previous-checkpoint", str(root / f"capture-{number - 1}.capture-checkpoint.json")]
    preview = cli(arguments)
    with patch("mindgarden.application.drive_capture.GoogleDriveProvider", return_value=fixture["provider"]):
        cli(arguments + ["--apply", "--allow-network", "--plan-digest", preview["plan_sha256"]])
    archive = destination / "capture.zip"
    arguments = ["ingest", "--repository-root", str(fixture["garden"]),
                 "--local-config", str(fixture["configuration"]), "--vault-id", "synthetic-vault",
                 "--input", str(archive), "--source-id", "synthetic-selected-memos",
                 "--title", "Synthetic selected memos", "--owner", "synthetic-owner",
                 "--rights", "Wholly synthetic fixture.", "--origin", "urn:synthetic:store-resync",
                 "--captured", fixture["binding"]["captured_at"],
                 "--media-type", "application/vnd.mindgarden.drive-capture+zip",
                 "--adapter", "drive-capture", "--manifest-version", "1.0.0",
                 "--source-scope", str(destination / "source-scope.json")]
    preview = cli(arguments)
    cli(arguments + ["--apply", "--plan-digest", preview["plan_sha256"]])
    return {item["metadata"]["provider_file_id"]: item["evidence"][0]
            for item in preview["inputs"]["normalized_sources"]}


def author_reviewed_knowledge(fixture, citations, number):
    """Author fixture knowledge explicitly; capture alone grants no review."""
    garden = fixture["garden"]
    first = add_knowledge(garden, "account-procedure",
                          body=f"Reviewed resync stage {number}: preserve source evidence.\n",
                          sources=[citations["file-a"]])
    first["domains"] = ["financial-records"]
    first["title"] = "Reviewed account source procedure"
    write_json(garden / ".garden/knowledge/account-procedure.json", first)
    if number == 1:
        second = add_knowledge(garden, "business-procedure",
                               body="Reviewed independent business source procedure.\n",
                               sources=[citations["file-b"]])
        second.update(domains=["business-records"], title="Reviewed business source procedure")
        write_json(garden / ".garden/knowledge/business-procedure.json", second)
        edge = read_object(FIXTURES / "synapse.json")
        edge.update(id="authored-cross-domain-link", garden="synthetic-garden", type="related",
                    directed=False, source=reference("synthetic-garden", first["id"]),
                    target=reference("synthetic-garden", second["id"]), visibility="private",
                    status="active", review=deepcopy(first["review"]),
                    evidence=[citations["file-overlap"]])
        write_json(garden / ".garden/synapses/authored-cross-domain-link.json", edge)


def snapshot(fixture, cache, stage, *, refresh=False):
    root, garden, config, session = (fixture[key] for key in ("root", "garden", "configuration", "session_path"))
    stage_root = root / stage
    stage_root.mkdir(mode=0o700)
    shared = ["--repository-root", str(garden), "--local-config", str(config), "--scope", str(session)]
    index = cli(["index", *shared, "--write"])
    cli(["index", *shared, "--check"])
    write_json(stage_root / "index.json", index)
    query = ["query-store", "--local-config", str(config), "--scope", str(session),
             "--cache-directory", str(cache)]
    planned = cli(query + ["--operation", "refresh-plan" if refresh else "plan"])
    applied = cli(query + ["--operation", "refresh" if refresh else "build",
                           "--plan-digest", planned["plan_sha256"]])
    assert applied["status"] in {"refreshed", "rebuilt"}
    assert cli(query + ["--operation", "audit"])["status"] == "verified"
    for word in ("resync", "business", ""):
        stored = cli(query + ["--operation", "search", "--query", word])["results"]
        assert stored == rank(index, word)
        reference_search = cli(["search", *shared, "--query", word])["results"]
        assert [row["reference"] for row in reference_search] == [row["record"]["reference"] for row in stored]
        assert [row["sources"] for row in reference_search] == [row["record"]["sources"] for row in stored]
    target = "synthetic-garden/account-procedure"
    graph = cli(["graph", *shared, "--start", target, "--max-depth", "2"])
    stored_graph = cli(query + ["--operation", "graph", "--target", target, "--depth", "2", "--limit", "100"])
    assert graph["edges"] == stored_graph["edges"]
    assert [node["reference"] for node in graph["nodes"]] == [node["reference"] for node in stored_graph["nodes"]]
    for node, stored_node in zip(graph["nodes"], stored_graph["nodes"], strict=True):
        assert node["sources"] == stored_node["sources"]
    backlinks = cli(["backlinks", *shared, "--artifact", "synthetic-garden/business-procedure"])
    stored_backlinks = cli(query + ["--operation", "backlinks", "--target", "synthetic-garden/business-procedure"])
    assert backlinks["links"] == stored_backlinks["links"]
    write_json(stage_root / "graph.json", graph)
    write_json(stage_root / "backlinks.json", backlinks)
    backup = stage_root / "logical-query-backup.json"
    cli(query + ["--operation", "backup", "--backup-file", str(backup)])
    logical = read_object(backup)
    assert logical["index"] == index
    return {"index": index, "graph": graph, "backlinks": backlinks,
            "logical_backup": logical, "scope": QueryContext.load(config, session).scope_digest()}


def workflow(workspace):
    workspace = Path(workspace).absolute()
    if any(path.is_symlink() for path in (workspace, *workspace.parents)):
        raise ValueError("Use a new or empty non-symlink synthetic workspace")
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError("Use a new or empty synthetic workspace")
    fixture = create_capture_fixture(workspace)
    fixture["binding"]["media_types"] = ["text/plain"]
    for identity, content in (("file-a", b"Version one: preserve the account archive.\n"),
                              ("file-b", b"Preserve the independent business archive.\n"),
                              ("file-overlap", b"Link the reviewed account and business procedures.\n")):
        set_text(fixture["provider"], identity, content, "1")
    write_json(fixture["binding_path"], fixture["binding"])
    citations = capture_import(fixture, 1)
    original_archive = (workspace / "capture-1/capture.zip").read_bytes()
    original_objects = {p.relative_to(workspace / "vault"): p.read_bytes()
                        for p in (workspace / "vault/objects").rglob("*") if p.is_file()}
    assert original_objects
    author_reviewed_knowledge(fixture, citations, 1)
    fixture["session_path"] = workspace / "initial-session.json"
    write_session(fixture["session_path"], fixture["configuration"])
    cache = workspace / "query-cache"
    first = snapshot(fixture, cache, "initial")
    business_before = next(r for r in first["index"]["records"] if r["id"] == "business-procedure")

    set_text(fixture["provider"], "file-a", b"Version two: retain revised account evidence.\n", "2")
    fixture["binding"]["captured_at"] = "2026-11-05T00:00:00Z"
    write_json(fixture["binding_path"], fixture["binding"])
    current_citations = capture_import(fixture, 2)
    assert current_citations["file-a"] != citations["file-a"]
    assert current_citations["file-b"] == citations["file-b"]
    assert current_citations["file-overlap"] == citations["file-overlap"]
    assert fixture["provider"].reads == ["file-a", "file-b", "file-overlap", "file-a"]
    author_reviewed_knowledge(fixture, current_citations, 2)
    fixture["session_path"] = workspace / "refreshed-session.json"
    write_session(fixture["session_path"], fixture["configuration"])
    refused(["index", "--repository-root", str(fixture["garden"]),
             "--local-config", str(fixture["configuration"]),
             "--scope", str(fixture["session_path"]), "--check"], "PROJECTION_STALE")
    refused(["query-store", "--local-config", str(fixture["configuration"]),
             "--scope", str(fixture["session_path"]), "--cache-directory", str(cache),
             "--operation", "audit"], "QUERY_STORE_STALE")
    current = snapshot(fixture, cache, "refreshed", refresh=True)
    business_after = next(r for r in current["index"]["records"] if r["id"] == "business-procedure")
    assert business_after == business_before
    assert first["index"] != current["index"]
    assert first["scope"] != current["scope"]
    assert original_archive == (workspace / "capture-1/capture.zip").read_bytes()
    assert all((workspace / "vault" / p).read_bytes() == raw for p, raw in original_objects.items())

    config = fixture["configuration"]
    export = workspace / "source-backup.zip"
    reviewed(["vault", "export", "--local-config", str(config), "--vault-id", "synthetic-vault", "--output", str(export)])
    restored = workspace / "restored-vault"
    reviewed(["vault", "restore", "--local-config", str(config), "--vault-id", "synthetic-vault",
              "--input", str(export), "--destination", str(restored)])
    clean_garden = workspace / "clean-garden"
    clean_garden.mkdir(mode=0o700)
    shutil.copytree(fixture["garden"] / ".garden", clean_garden / ".garden")
    for relative in read_object(clean_garden / ".garden/garden.json")["roots"]["generated"]:
        generated = safe_path(clean_garden / ".garden", relative)
        if generated.exists():
            shutil.rmtree(generated)
    bindings = read_object(config)
    bindings["gardens"][0]["root"] = str(clean_garden)
    bindings["vaults"][0]["root"] = str(restored)
    clean_config = workspace / "clean-bindings.json"
    write_json(clean_config, bindings)
    recovered = snapshot({**fixture, "garden": clean_garden, "configuration": clean_config},
                         workspace / "clean-query-cache", "recovered")
    assert recovered == current
    original_vault = open_vault(LocalBindings.load(config), "synthetic-vault")
    restored_vault = open_vault(LocalBindings.load(clean_config), "synthetic-vault")
    assert original_vault.export_bundle() == restored_vault.export_bundle()

    artifacts = {name: digest_bytes(canonical_json(current[name]))
                 for name in ("index", "graph", "backlinks", "logical_backup")}
    report = {
        "schema": "mindgarden.synthetic-store-resync-proof/v1",
        "status": "passed-bounded-synthetic-store-resync",
        "capture": {"snapshots": 2, "selected_files": 3, "provider_reads": 4,
                    "changed_files": 1, "unchanged_files_reused": 2,
                    "original_capture_retained": True},
        "stores": {"canonical": "portable-reviewed-JSON-and-Markdown",
                   "originals": "immutable-filesystem-source-vault",
                   "projections": ["JSON-index", "typed-graph-JSON", "backlinks-JSON", "optional-SQLite-FTS5"],
                   "reviewed_records": len(current["index"]["records"]),
                   "typed_edges": len(current["graph"]["edges"]),
                   "vectors": "not implemented or required", "specialized_graph_database": "not used"},
        "parity": {"search_ranking_and_exact_sources": "equal", "typed_graph_and_backlinks": "equal",
                   "refreshed_vs_clean_rebuild": "byte-identical-JSON-and-logical-backup",
                   "unrelated_reviewed_record": "unchanged",
                   "pre_refresh_projections": "refused-under-renewed-authority"},
        "artifact_sha256": artifacts,
        "source_objects": "original and changed capture objects retained; restored vault matches",
        "knowledge_review": "authored synthetic human-review fixture; never granted by capture",
        "network": "blocked-in-process", "models": "unused", "google": "synthetic-provider-only",
        "private_pilot": "not performed", "relationships": "authored fixture link; no automatic discovery",
    }
    assert str(workspace).encode() not in canonical_json(report)
    return report


def run_demo(workspace):
    with (patch.dict(os.environ, {}, clear=True),
          patch("socket.socket", side_effect=AssertionError("Network attempted")),
          patch("urllib.request.urlopen", side_effect=AssertionError("HTTP attempted")),
          patch("subprocess.run", side_effect=AssertionError("External process attempted"))):
        return workflow(workspace)
