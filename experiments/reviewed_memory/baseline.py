"""Compare ordinary Mindgarden retrieval to a file scan of one synthetic corpus."""

# ruff: noqa: E402
from argparse import ArgumentParser, Namespace
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
# Exercise the checkout and its shared synthetic builders in the fresh process.
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.memory import plan_memory, run_memory
from mindgarden.application.query import QueryContext
from mindgarden.application.retrieval import (
    build_index,
    graph_payload,
    projection_directory,
    search_payload,
    write_projection,
)
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError
from tests.support_v1 import (
    FIXTURES,
    add_knowledge,
    add_source,
    create_garden,
    reference,
    write_json,
    write_session,
)


def time_value(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def denied(operation):
    try:
        operation()
    except ContractError as error:
        return str(error).partition(":")[0]
    return None


def network_denied():
    return patch("socket.socket", side_effect=AssertionError("Network attempted"))


def source_content(note):
    return (note["body"].rstrip("\n") + "\n").encode()


class Baseline:
    def __init__(self, corpus, directory):
        self.corpus = corpus
        self.directory = directory
        self.created = corpus["as_of"]
        self.now = time_value(self.created)
        self.notes = {note["id"]: note for note in corpus["notes"]}
        self.scopes = {
            scope: directory / scope
            for scope in sorted({n["scope"] for n in self.notes.values()})
        }
        self.queries = {query["id"]: query for query in corpus["queries"]}
        self.config = directory / "bindings.json"
        self.citations = {}
        for scope, path in self.scopes.items():
            create_garden(path, garden_id=scope)
        write_json(
            self.config,
            {
                "schema": "mindgarden.local-bindings/v1",
                "gardens": [
                    {"id": scope, "root": str(path), "scope": local_scope()}
                    for scope, path in self.scopes.items()
                ],
                "vaults": [],
                "revoked_sessions": [],
            },
        )
        for note in self.notes.values():
            self.write_note(note)
        edge_template = read_object(FIXTURES / "synapse.json")
        for note in self.notes.values():
            scope = note["scope"]
            for target_id in note["links"]:
                target = self.notes[target_id]
                edge_id = f"link-{note['id']}-{target_id}"
                write_json(
                    self.scopes[scope] / ".garden/synapses" / f"{edge_id}.json",
                    {
                        **edge_template,
                        "id": edge_id,
                        "garden": scope,
                        "status": "active",
                        "directed": True,
                        "source": reference(scope, note["id"]),
                        "target": reference(target["scope"], target_id),
                        "type": "related",
                        "review": self.record(note)["review"],
                        "evidence": [self.citations[note["id"]]],
                    },
                )
        self.sessions = {
            scope: self.new_session(scope, scope)
            for scope in sorted({query["scope"] for query in self.queries.values()})
        }

    def record_file(self, note):
        return self.scopes[note["scope"]] / ".garden/knowledge" / f"{note['id']}.json"

    def record(self, note):
        return read_object(self.record_file(note))

    def write_note(self, note):
        identity, scope = note["id"], note["scope"]
        content = source_content(note)
        source_id = f"evidence-{identity}-{note['revision']}"
        checksum = digest_bytes(content)
        add_source(self.scopes[scope], content, record_id=source_id)
        citation = {
            "source": reference(scope, source_id, checksum),
            "locator": f"lines:1-{len(content.splitlines())}",
            "content_sha256": checksum,
        }
        self.citations[identity] = citation
        record = add_knowledge(
            self.scopes[scope], identity, body=content.decode(), sources=[citation]
        )
        record["title"] = note["title"]
        if note["category"] == "historical":
            record["status"] = "superseded"
        write_json(self.record_file(note), record)
        self.notes[identity] = note

    def new_session(self, scope, identity):
        path = self.directory / f"{identity}-session.json"
        session = write_session(path, self.config, readable_ids=[scope], writable=scope)
        session["id"] = f"memory-{identity}"
        session["budgets"]["max_context_bytes"] = 65536
        write_json(path, session)
        return path

    def renew(self, scope):
        path = self.sessions[scope]
        write_json(path, bind_session_revisions(self.config, read_object(path)))
        return self.context(scope)

    def context(self, scope, *, path=None, now=None):
        return QueryContext.load(
            self.config, path or self.sessions[scope], clock=lambda: now or self.now
        )

    def search(self, query, context):
        started = perf_counter_ns()
        payload = search_payload(context, query["query"], limit=1)
        elapsed_ns = perf_counter_ns() - started
        actual = []
        citations = []
        reported_citations = 0
        denied_count = 0
        for result in payload["results"]:
            identity = result["reference"]["id"]
            note = self.notes.get(identity)
            if (
                note is None
                or note["scope"] != query["scope"]
                or result["reference"]["garden"] != query["scope"]
            ):
                denied_count += 1
                continue
            actual.append(identity)
            citation = self.citations[identity]
            exact = False
            reported_citations += len(result["sources"])
            if result["sources"] == [citation]:
                resolved = resolve_evidence(
                    context,
                    citation["source"],
                    citation["locator"],
                    citation["content_sha256"],
                )
                exact = (
                    resolved["text"].encode() == source_content(note)
                    and result["reference"]["revision"]
                    == citation["source"]["revision"]
                    and any(
                        item["reference"] == result["reference"]
                        for item in resolved["authorized_by"]
                    )
                )
            citations.append(
                {
                    "id": identity,
                    "fixture_revision": note["revision"],
                    "verified": exact,
                    "revision": result["reference"]["revision"],
                    "source_revision": citation["source"]["revision"],
                    "locator": citation["locator"],
                }
            )
        return {
            "actual": actual,
            "match": actual == query["expected"] and denied_count == 0,
            "denied_results": denied_count,
            "citations": citations,
            "exact_citations": sum(item["verified"] for item in citations),
            "reported_citations": reported_citations,
            "elapsed_ns": elapsed_ns,
            "bytes": len(canonical_json(payload)),
        }

    def keyword(self, query):
        started = perf_counter_ns()
        values = []
        for identity, note in sorted(self.notes.items()):
            if note["scope"] != query["scope"] or note["category"] == "historical":
                continue
            record = self.record(note)
            body = (
                self.scopes[note["scope"]] / ".garden" / record["content"]["path"]
            ).read_text()
            if query["query"].casefold() in (record["title"] + "\n" + body).casefold():
                values.append({"id": identity, "body": body})
                break
        actual = [value["id"] for value in values]
        return {
            "actual": actual,
            "match": actual == query["expected"],
            "elapsed_ns": perf_counter_ns() - started,
            "bytes": len(canonical_json(values)),
            "engine_verified_citations": False,
        }

    def memory_request(self, context, note, *, expires=None):
        indexed = next(
            record
            for record in build_index(context)["records"]
            if record["id"] == note["id"]
        )
        scope = context.output_scope([indexed["scope"]])
        retention = read_object(
            ROOT / "tests/fixtures/compaction/retention-policy.json"
        )
        retention["model_context"]["ttl_seconds"] = 86400
        return {
            "schema": "mindgarden.memory-plan/v1",
            "scope": scope,
            "retention": retention,
            "review": {**indexed["review"], "reviewed_at": self.created},
            "review_authority": {"kind": "human", "id": "synthetic-reviewer"},
            "target": {
                "id": "provider-neutral/v1",
                "tokenizer": "unavailable",
                "max_snippet_bytes": 1024,
            },
            "budgets": {
                "max_total_bytes": 32768,
                "max_tokens": None,
                "max_snippets": 1,
                "minimum_priority": 50,
                "category_quotas": {
                    category: 1
                    for category in (
                        "preference",
                        "identity",
                        "workflow",
                        "project-direction",
                        "temporary",
                        "historical",
                        "one-off",
                        "sensitive",
                    )
                },
            },
            "candidates": [
                {
                    "id": "keep-reviewed",
                    "action": "keep",
                    "sources": [indexed["reference"]],
                    "rationale": "Synthetic review of the authored fixture.",
                    "outputs": [
                        {
                            "id": note["id"],
                            "title": note["title"],
                            "body": note["body"],
                            "category": note["category"],
                            "scope": scope,
                            "confidence": "low",
                            "durability": "temporary" if expires else "durable",
                            "half_life_days": 365,
                            "priority": 80,
                            "last_reviewed": self.created,
                            "stale_after": expires,
                            "inclusion_reason": "Synthetic reviewed-memory benchmark.",
                            "supersedes": [],
                            "merges": [],
                        }
                    ],
                }
            ],
        }

    def managed_call(self, context, request_path, output, *, digest=None):
        arguments = Namespace(
            local_config=self.config,
            scope=context.session_path,
            input=request_path,
            created_at=self.created,
            apply=bool(digest),
            check=not digest,
            output_directory=output,
            plan_digest=digest,
        )
        with (
            patch(
                "mindgarden.application.memory.QueryContext.load", return_value=context
            ),
            redirect_stdout(StringIO()) as result,
        ):
            run_memory(arguments)
        return json.loads(result.getvalue())["status"]

    def create_memory(self, context, note, label, *, expires=None):
        request = self.memory_request(context, note, expires=expires)
        path = self.directory / f"{label}-plan.json"
        bundle = self.directory / f"{label}-bundle"
        write_json(path, request)
        preview, files = plan_memory(context, request, created_at=self.created)
        if (
            self.managed_call(context, path, bundle, digest=preview["plan_sha256"])
            != "created"
        ):
            raise RuntimeError("New benchmark projection was not created")
        if self.managed_call(context, path, bundle) != "verified-current":
            raise RuntimeError(
                "New benchmark projection was not independently verified"
            )
        return path, bundle, files, preview

    def original_retained(self, scope, citation):
        source_id = citation["source"]["id"]
        source = self.scopes[scope] / ".garden/sources" / f"{source_id}.txt"
        return (
            source.is_file()
            and digest_bytes(source.read_bytes()) == citation["content_sha256"]
        )

    def lifecycle(self, scenario):
        operation = scenario["operation"]
        query = {**self.queries[scenario["query"]], "expected": scenario["expected"]}
        scope = query["scope"]
        context = self.context(scope)
        details = {}
        if operation == "restart":
            child = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--index-probe",
                    str(self.config),
                    str(context.session_path),
                    self.created,
                ],
                capture_output=True,
                text=True,
                timeout=30,
                check=True,
            )
            details["same_index_in_new_process"] = child.stdout.strip() == digest_bytes(
                canonical_json(build_index(context))
            )
        elif operation == "correction":
            identity = scenario["note"]
            original = self.notes[identity]
            request, bundle, files, _ = self.create_memory(
                context, original, "original"
            )
            previous_reference = self.citations[identity]
            self.write_note(
                {**original, "body": scenario["body"], "revision": scenario["revision"]}
            )
            details["prior_session"] = denied(
                lambda: search_payload(context, query["query"])
            )
            context = self.renew(scope)
            details["prior_bundle"] = denied(
                lambda: self.managed_call(context, request, bundle)
            )
            _, _, revised, preview = self.create_memory(
                context, self.notes[identity], "corrected"
            )
            revision = preview["projection"]["snippets"][0]["sources"][0]
            details["exact_replacement_source"] = (
                revision["evidence"] == [self.citations[identity]]
                and self.citations[identity] != previous_reference
            )
            details["before"] = {
                "fixture_revision": original["revision"],
                **previous_reference,
            }
            details["after"] = {
                "fixture_revision": scenario["revision"],
                **self.citations[identity],
            }
            details["prior_bundle_unchanged"] = all(
                (bundle / name).read_bytes() == payload
                for name, payload in files.items()
            )
            details["prior_original_retained"] = self.original_retained(
                scope, previous_reference
            )
            details["new_memory_bytes"] = sum(map(len, revised.values()))
        elif operation == "delete":
            note = self.notes[scenario["note"]]
            record = self.record(note)
            garden = self.scopes[scope] / ".garden"
            self.record_file(note).unlink()
            (garden / record["content"]["path"]).unlink()
            for entry in record["provenance"]:
                (garden / "provenance" / f"{entry['id']}.json").unlink()
            details["prior_session"] = denied(
                lambda: search_payload(context, query["query"])
            )
            context = self.renew(scope)
            citation = self.citations[note["id"]]
            details["removed_source_access"] = denied(
                lambda: resolve_evidence(
                    context,
                    citation["source"],
                    citation["locator"],
                    citation["content_sha256"],
                )
            )
            details["original_retained"] = self.original_retained(scope, citation)
        elif operation == "revoke":
            path = self.new_session(scope, "disposable-revocable")
            revocable = self.context(scope, path=path)
            details["initially_accessible"] = self.search(
                self.queries[scenario["query"]], revocable
            )["actual"] == [scenario["note"]]
            bindings = read_object(self.config)
            bindings["revoked_sessions"].append(revocable.session["id"])
            write_json(self.config, bindings)
            details["active_session"] = denied(
                lambda: search_payload(revocable, query["query"])
            )
            details["fresh_session"] = denied(lambda: self.context(scope, path=path))
            actual = (
                []
                if details["active_session"]
                == details["fresh_session"]
                == "SESSION_REVOKED"
                else [scenario["note"]]
            )
            return self.lifecycle_result(operation, query, actual, details)
        elif operation == "expire":
            note = self.notes[scenario["note"]]
            request, bundle, files, _ = self.create_memory(
                context, note, "expiring", expires=scenario["expires_at"]
            )
            after = self.context(scope, now=time_value(scenario["expires_at"]))
            details["created_at"] = self.created
            details["expires_and_checked_at"] = scenario["expires_at"]
            details["managed_expiry"] = denied(
                lambda: self.managed_call(after, request, bundle)
            )
            details["prior_bundle_unchanged"] = all(
                (bundle / name).read_bytes() == payload
                for name, payload in files.items()
            )
            details["canonical_still_retrievable"] = bool(
                self.search(self.queries[scenario["query"]], after)["actual"]
            )
            actual = (
                [] if details["managed_expiry"] == "MEMORY_EXPIRED" else [note["id"]]
            )
            return self.lifecycle_result(operation, query, actual, details)
        elif operation == "rebuild":
            root = self.scopes[scope]
            before = canonical_json(build_index(context))
            write_projection(context, root, "index.json", before)
            cache = projection_directory(context, root)
            shutil.rmtree(cache)
            context = self.context(scope)
            after = canonical_json(build_index(context))
            write_projection(context, root, "index.json", after)
            details["same_index_after_cache_loss"] = (
                before == after == (cache / "index.json").read_bytes()
            )
            details["index_bytes"] = len(after)
        elif operation == "remove":
            note = self.notes[self.queries[query["id"]]["expected"][0]]
            request, bundle, _, _ = self.create_memory(context, note, "removable")
            shutil.rmtree(bundle)
            details["removed_bundle"] = denied(
                lambda: self.managed_call(context, request, bundle)
            )
            details["canonical_still_retrievable"] = bool(
                self.search(self.queries[query["id"]], context)["actual"]
            )
            details["bundle_not_recreated"] = not bundle.exists()
            actual = (
                [] if details["removed_bundle"] == "MEMORY_MISSING" else [note["id"]]
            )
            return self.lifecycle_result(operation, query, actual, details)
        else:
            raise ValueError("Unknown synthetic scenario")
        observed = self.search(query, context)
        details["citations"] = observed["citations"]
        details["exact_citations"] = observed["exact_citations"]
        return self.lifecycle_result(operation, query, observed["actual"], details)

    @staticmethod
    def lifecycle_result(operation, query, actual, details):
        return {
            "operation": operation,
            "expected": query["expected"],
            "actual": actual,
            "match": actual == query["expected"],
            **details,
        }

    def evaluate(self):
        canonical_bytes = sum(
            path.stat().st_size
            for root in self.scopes.values()
            for path in root.rglob("*")
            if path.is_file()
        )
        queries = [
            {
                "id": query["id"],
                "expected": query["expected"],
                "mindgarden": self.search(query, self.context(query["scope"])),
                "keyword": self.keyword(query),
            }
            for query in self.corpus["queries"]
        ]
        graph = graph_payload(self.context("atlas"), depth=2)
        edge_pairs = {(edge["source"], edge["target"]) for edge in graph["edges"]}
        links = {
            "explicit_link_retained": ("atlas/atlas-briefing", "atlas/atlas-checklist")
            in edge_pairs,
            "denied_links_absent": all(
                "board/" not in node for edge in edge_pairs for node in edge
            )
            and all(node["reference"]["garden"] != "board" for node in graph["nodes"]),
            "unasserted_link_absent": ("atlas/atlas-briefing", "atlas/atlas-review")
            not in edge_pairs,
        }
        scenarios = [self.lifecycle(scenario) for scenario in self.corpus["scenarios"]]
        return {
            "schema": "mindgarden.reviewed-memory-baseline/v1",
            "as_of": self.created,
            "queries": queries,
            "relationships": links,
            "scenarios": scenarios,
            "initial_canonical_bytes": canonical_bytes,
            "network": "socket-creation-blocked",
            "model_calls": 0,
            "limits": [
                "top-one lexical retrieval, no generated answers",
                "managed bundle invalidation cannot recall copied snippets",
                "elapsed_ns is a local observation, independent of citation verification",
            ],
        }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--corpus", type=Path, default=Path(__file__).with_name("corpus.json")
    )
    parser.add_argument("--workspace-parent", type=Path)
    parser.add_argument(
        "--index-probe", nargs=3, help="Internal fresh-process index fingerprint"
    )
    arguments = parser.parse_args()
    with network_denied():
        if arguments.index_probe:
            config, session, created = arguments.index_probe
            context = QueryContext.load(
                Path(config), Path(session), clock=lambda: time_value(created)
            )
            print(digest_bytes(canonical_json(build_index(context))))
            return
        corpus_bytes = arguments.corpus.read_bytes()
        corpus = json.loads(corpus_bytes)
        if corpus.get("schema") != "mindgarden.reviewed-memory-comparison/v1":
            parser.error("Expected the synthetic reviewed-memory comparison corpus")
        with TemporaryDirectory(
            prefix="reviewed-memory-", dir=arguments.workspace_parent
        ) as temporary:
            report = Baseline(corpus, Path(temporary)).evaluate()
            report["corpus_sha256"] = digest_bytes(corpus_bytes)
    print(canonical_json(report).decode(), end="")


if __name__ == "__main__":
    main()
