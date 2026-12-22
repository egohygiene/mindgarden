"""Fictional administration records with exact evidence and separate local grants."""

from pathlib import Path

from mindgarden.adapters.filesystem import FilesystemVault
from mindgarden.application.lifecycle import GardenIdentity, apply_init, build_init_plan
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.scope import local_scope
from tests.consultation_fixture import cli
from tests.support_v1 import (
    FIXTURES,
    add_knowledge,
    add_source,
    reference,
    write_json,
    write_session,
)

GARDENS = {"personal": "profile-personal", "companion": "profile-companion"}
OWNERS = {
    "personal": "fictional-profile-owner",
    "companion": "fictional-companion-custodian",
}
VAULT_ID = "fictional-profile-vault"
DENIED_CANARY = "DENIED-FICTIONAL-NOTE-CANARY"


def knowledge_reference(record):
    return reference(record["garden"], record["id"], record["content"]["sha256"])


def capture_source(fixture, group, source_id, statement, captured_on):
    path = fixture["garden_paths"][group]
    raw = f"Fictional administrative source\n{statement}\nFixture footer.\n".encode()
    vault = fixture["vault"]
    source = add_source(
        path,
        raw,
        record_id=source_id,
        vault_reference={"id": VAULT_ID, "content_id": vault.put(raw)},
    )
    source.update(
        title=source_id.replace("-", " ").title(),
        owners=[OWNERS[group]],
        authors=[{"kind": "human", "id": OWNERS[group]}],
        captured_at=captured_on + "T00:00:00Z",
        media_type="text/plain",
        origin="urn:synthetic:profile:" + source_id,
    )
    records = path / ".garden"
    provenance_path = records / "provenance" / f"provenance-{source_id}.json"
    provenance = read_object(provenance_path)
    provenance.update(created_at=source["captured_at"], origin=source["origin"])
    write_json(provenance_path, provenance)
    source["provenance"] = [
        reference(
            source["garden"], provenance["id"], digest_bytes(canonical_json(provenance))
        )
    ]
    write_json(records / "sources" / f"{source_id}.json", source)
    text = statement + "\n"
    fixture["source_texts"][source_id] = text
    fixture["citations"][source_id] = {
        "source": reference(source["garden"], source_id, source["artifact"]["sha256"]),
        "locator": "lines:2-2",
        "content_sha256": digest_bytes(text.encode()),
    }


def add_note(
    fixture,
    group,
    record_id,
    title,
    body,
    captured_on,
    *,
    sources=(),
    verified_on=None,
    supersedes=(),
    classification="synthesis",
    effective_start=None,
    effective_end=None,
    fresh_through=None,
):
    path = fixture["garden_paths"][group]
    note = add_knowledge(
        path,
        record_id,
        body + "\n",
        reviewed=verified_on is not None,
        sources=[fixture["citations"][source] for source in sources],
    )
    note.update(
        title=title,
        kind="note",
        owners=[OWNERS[group]],
        authors=[{"kind": "human", "id": OWNERS[group]}],
        created=captured_on,
        updated=verified_on or captured_on,
        domains=["administrative-records"],
        topics=["coverage" if group == "personal" else "clinic-check-in"],
        supersedes=[
            knowledge_reference(fixture["records"][record]) for record in supersedes
        ],
    )
    if verified_on:
        note["review"].update(
            reviewers=[OWNERS[group]], reviewed_at=verified_on + "T00:00:00Z"
        )
    write_json(path / ".garden" / "knowledge" / f"{record_id}.json", note)
    fixture["records"][record_id] = note
    if effective_start:
        fixture["timeline_facts"][record_id] = {
            "topic": "coverage-desk" if group == "personal" else "clinic-entrance",
            "reference": knowledge_reference(note),
            "classification": classification,
            "captured_on": captured_on,
            "verified_on": verified_on,
            "effective_start": effective_start,
            "effective_end": effective_end,
            "fresh_through": fresh_through,
            "supersedes": tuple(note["supersedes"]),
        }
    return note


def add_claim(fixture, note_id, claim_id, statement, cite):
    note = fixture["records"][note_id]
    claim = read_object(FIXTURES / "claim.json")
    claim.update(
        id=claim_id,
        garden=note["garden"],
        subject=knowledge_reference(note),
        statement=statement,
        epistemic_state="observed",
        status="active",
        confidence="medium",
        owners=note["owners"],
        authors=note["authors"],
        review=note["review"],
        evidence=[
            {
                "relationship": "supports",
                "target": fixture["citations"][cite],
                "rationale": "Identifies the corresponding fictional message.",
            },
        ],
    )
    path = fixture["garden_paths"]["companion"] / ".garden"
    write_json(path / "claims" / f"{claim_id}.json", claim)
    claim_ref = reference(
        claim["garden"], claim_id, digest_bytes(canonical_json(claim))
    )
    note["claims"].append(claim_ref)
    write_json(path / "knowledge" / f"{note_id}.json", note)
    return claim_ref


def add_synapse(fixture, group, identity, kind, source, target, review, evidence):
    record = read_object(FIXTURES / "synapse.json")
    record.update(
        id=identity,
        garden=GARDENS[group],
        type=kind,
        source=source,
        target=target,
        directed=True,
        status="active" if review["state"] == "approved" else "proposed",
        confidence="unknown",
        owners=[OWNERS[group]],
        authors=[{"kind": "human", "id": OWNERS[group]}],
        review=review,
        evidence=[fixture["citations"][item] for item in evidence],
    )
    write_json(
        fixture["garden_paths"][group] / ".garden" / "synapses" / f"{identity}.json",
        record,
    )


def write_research_sessions(fixture):
    configuration = fixture["configuration"]
    for group, path in fixture["session_paths"].items():
        selected = [
            GARDENS[membership]
            for membership, permission in fixture["consents"].items()
            if group in permission["research_sessions"]
        ]
        session = write_session(
            path, configuration, readable_ids=selected, writable=None
        )
        session.update(
            id=f"fictional-{group}-research",
            request_scope=local_scope(publication="never-exportable"),
        )
        session["budgets"]["max_context_bytes"] = 65536
        write_json(path, bind_session_revisions(configuration, session))


def create_fixture(root: Path, *, refreshed=True):
    root = root.resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    paths = {group: root / garden for group, garden in GARDENS.items()}
    configuration = root / "bindings.json"
    fixture = {
        "root": root,
        "garden_paths": paths,
        "configuration": configuration,
        "session_paths": {
            group: root / f"{group}-session.json"
            for group in ("personal", "companion", "joint")
        },
        "records": {},
        "citations": {},
        "source_texts": {},
        "timeline_facts": {},
        "consents": {
            group: {"owner": OWNERS[group], "research_sessions": (group, "joint")}
            for group in paths
        },
        "vault": FilesystemVault(root / "vault", VAULT_ID),
    }
    for group, path in paths.items():
        path.mkdir(mode=0o700)
        garden = GARDENS[group]
        identity = GardenIdentity(
            garden,
            f"Fictional {group} administration",
            "personal",
            "private",
            (OWNERS[group],),
            f"urn:mindgarden:garden:{garden}",
            None,
            ("administrative-records",),
            ("fictional-profile",),
        )
        apply_init(path, build_init_plan(identity))
    write_json(
        configuration,
        {
            "schema": "mindgarden.local-bindings/v1",
            "gardens": [
                {
                    "id": GARDENS[group],
                    "root": str(path.resolve()),
                    "scope": local_scope(),
                }
                for group, path in paths.items()
            ],
            "vaults": [
                {
                    "id": VAULT_ID,
                    "root": str((root / "vault").resolve()),
                    "adapter": "filesystem",
                }
            ],
            "revoked_sessions": [],
        },
    )
    args = [
        "vault",
        "init",
        "--local-config",
        str(configuration),
        "--vault-id",
        VAULT_ID,
    ]
    plan = cli(args)
    cli(args + ["--apply", "--plan-digest", plan["plan_sha256"]])
    capture_source(
        fixture,
        "personal",
        "personal-original",
        "Fictional coverage notice lists North Desk for enrollment questions.",
        "2026-01-03",
    )
    add_note(
        fixture,
        "personal",
        "personal-coverage-original",
        "Original coverage notice",
        "The January coverage notice lists North Desk. Retain the old notice for reference.",
        "2026-01-03",
        sources=("personal-original",),
        verified_on="2026-01-04",
        classification="professional-finding",
        effective_start="2026-01-01",
        fresh_through="2026-03-31",
    )
    add_note(
        fixture,
        "personal",
        "personal-filing-reminder",
        "Fictional filing reminder",
        "Keep an administrative copy in the local records folder.",
        "2026-01-04",
        verified_on="2026-01-04",
    )
    capture_source(fixture, "personal", "denied", DENIED_CANARY, "2026-02-22")
    add_note(
        fixture,
        "personal",
        "denied-draft",
        "Unreviewed coverage check-in",
        DENIED_CANARY,
        "2026-02-22",
        sources=("denied",),
    )
    capture_source(
        fixture,
        "companion",
        "companion-confirmation",
        "Fictional clinic desk email records side-entrance check-in on March 10.",
        "2026-02-25",
    )
    add_note(
        fixture,
        "companion",
        "companion-checkin-digest",
        "Companion clinic check-in",
        "The fictional clinic desk email names the side entrance for the March 10 check-in.",
        "2026-02-25",
        sources=("companion-confirmation",),
        verified_on="2026-02-26",
        classification="professional-finding",
        effective_start="2026-03-10",
        effective_end="2026-03-11",
        fresh_through="2026-03-10",
    )
    add_claim(
        fixture,
        "companion-checkin-digest",
        "desk-email-claim",
        "Clinic check-in email names the side entrance.",
        "companion-confirmation",
    )
    if refreshed:
        refresh_fixture(fixture)
    else:
        write_research_sessions(fixture)
    return fixture


def refresh_fixture(fixture):
    capture_source(
        fixture,
        "personal",
        "personal-replacement",
        "Fictional replacement coverage notice names East Desk from March 1.",
        "2026-02-18",
    )
    replacement = add_note(
        fixture,
        "personal",
        "personal-coverage-digest",
        "Revised coverage notice",
        "The replacement coverage notice names East Desk. The January notice remains historical.",
        "2026-02-18",
        sources=("personal-replacement", "personal-original"),
        verified_on="2026-02-20",
        supersedes=("personal-coverage-original",),
        classification="professional-finding",
        effective_start="2026-03-01",
        fresh_through="2026-03-31",
    )
    capture_source(
        fixture,
        "companion",
        "companion-printed",
        "Fictional printed clinic slip lists front desk check-in on March 10.",
        "2026-02-27",
    )
    printed = add_note(
        fixture,
        "companion",
        "companion-checkin-printed",
        "Contrasting companion clinic slip",
        "A later received printed clinic slip lists the front desk for the same check-in. Ask which entrance applies.",
        "2026-02-27",
        sources=("companion-printed",),
        verified_on="2026-02-28",
        classification="reported-observation",
        effective_start="2026-03-10",
        effective_end="2026-03-11",
        fresh_through="2026-03-10",
    )
    printed_claim = add_claim(
        fixture,
        printed["id"],
        "printed-slip-claim",
        "Clinic check-in printed slip lists the front desk.",
        "companion-printed",
    )
    original_claim = fixture["records"]["companion-checkin-digest"]["claims"][0]
    add_synapse(
        fixture,
        "companion",
        "clinic-checkin-disagreement",
        "contradicts",
        printed_claim,
        original_claim,
        printed["review"],
        ("companion-printed", "companion-confirmation"),
    )
    add_note(
        fixture,
        "personal",
        "same-day-logistics",
        "Joint administrative checklist",
        "Review the two separate appointment logistics questions. Their relationship is unknown.",
        "2026-02-28",
        sources=("personal-replacement", "companion-confirmation"),
        verified_on="2026-02-28",
    )
    hypothesis = add_note(
        fixture,
        "personal",
        "shared-calendar-hypothesis",
        "Unreviewed shared calendar hypothesis",
        "Could one unconfirmed calendar setting explain the two notices? This relationship is unknown.",
        "2026-02-28",
        sources=("personal-replacement", "companion-confirmation"),
        classification="hypothesis",
        effective_start="2026-03-10",
    )
    companion_note = fixture["records"]["companion-checkin-digest"]
    add_synapse(
        fixture,
        "personal",
        "shared-calendar-cross-link",
        "related",
        knowledge_reference(replacement),
        knowledge_reference(companion_note),
        hypothesis["review"],
        ("personal-replacement", "companion-confirmation"),
    )
    add_note(
        fixture,
        "personal",
        "personal-coverage-question",
        "Reviewed coverage desk question",
        "Which desk should I contact about my enrollment?",
        "2026-02-28",
        sources=("personal-replacement",),
        verified_on="2026-02-28",
    )
    add_note(
        fixture,
        "companion",
        "companion-checkin-question",
        "Reviewed clinic check-in question",
        "Which entrance should I use for check-in?",
        "2026-02-28",
        sources=("companion-confirmation", "companion-printed"),
        verified_on="2026-02-28",
    )
    write_research_sessions(fixture)


def timeline_entries(fixture):
    from .timeline import TimelineEntry

    return tuple(TimelineEntry(**value) for value in fixture["timeline_facts"].values())


def research_request(fixture, group):
    session = read_object(fixture["session_paths"][group])
    gardens = session["readable"]
    personal = (
        "personal-coverage-digest"
        if "personal-coverage-digest" in fixture["records"]
        else "personal-coverage-original"
    )
    seed = "companion-checkin-digest" if group == "companion" else personal
    seed_record = fixture["records"][seed]
    artifact = seed_record["garden"] + "/" + seed
    graph_start = artifact
    if group == "companion" and "companion-checkin-printed" in fixture["records"]:
        graph_start = GARDENS["companion"] + "/printed-slip-claim"
    query = {
        "personal": "coverage notice",
        "companion": "clinic check-in",
        "joint": "administrative checklist",
    }[group]
    sources = list(seed_record["sources"])
    if (
        group in {"companion", "joint"}
        and "companion-checkin-printed" in fixture["records"]
    ):
        sources.extend(
            item
            for item in fixture["records"]["companion-checkin-printed"]["sources"]
            if item not in sources
        )

    def local_read(operation, **fields):
        return {
            "schema": "mindgarden.local-federation-query/v1",
            "gardens": gardens,
            "operation": operation,
            **fields,
        }

    return {
        "schema": "mindgarden.research-request/v1",
        "id": f"fictional-{group}-research",
        "question": f"Which reviewed records describe {query}?",
        "planner": {"id": "authored-fixture", "kind": "external-client"},
        "gardens": gardens,
        "sources": sources,
        "allowed_tools": ["search", "graph", "backlinks", "outbound", "evidence"],
        "expires_at": "2098-01-01T00:00:00Z",
        "budgets": {
            "max_steps": 8,
            "max_results": 32,
            "max_bytes": 65536,
            "max_elapsed_ms": 60000,
            "max_model_calls": 0,
        },
        "steps": [
            local_read("search", query=query, limit=5),
            local_read("graph", start=graph_start, depth=1, limit=5),
            local_read("backlinks", artifact=artifact),
            local_read("outbound", artifact=artifact),
            *({"operation": "evidence", "citation": item} for item in sources),
        ],
    }


def run_research(fixture, group, request=None):
    path = fixture["root"] / f"research-{group}.json"
    write_json(path, research_request(fixture, group) if request is None else request)
    return cli(
        [
            "research",
            "--local-config",
            str(fixture["configuration"]),
            "--scope",
            str(fixture["session_paths"][group]),
            "--input",
            str(path),
            "--diagnostic-format",
            "json",
        ]
    )
