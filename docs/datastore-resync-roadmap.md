# Datastore indexing milestone and resync roadmap

[#206](https://github.com/egohygiene/mindgarden/pull/206) merged the synthetic
resync proof. The [remaining acceptance checklist](https://github.com/egohygiene/mindgarden/issues/213)
now tracks the private consumer freshness proof from #37 and other deferred
closeout work. The inventory below is the snapshot taken before that closeout.

This pass uses existing issues. Finish a bounded store/index checkpoint, run the selected private pilot, resync its evidence, then choose the next functional batch. New polish issues stay outside this pass.

## Audit snapshot

- Observed 2026-12-12, initial audit: **34 open issues**, no open PRs, and no assigned GitHub milestones. After criterion-based closure of #165, **33 issues remain open**; no new issue was created.
- Source main: `1a2cc33193e9987813a185e61bf1b64f150bc7e6`.
- GitHub issues remain the task authority. This document orders their work; it does not create another issue backlog or change issue state.
- Old draft/merge observations inside issue bodies and continuity files are historical. The selected query-store implementation is already merged.

## Datastore formats already available

| Layer | Existing representation | Ownership |
| --- | --- | --- |
| Sources and media | Private content-addressed original bytes and manifests | Retained originals; never replaced by an index |
| Reviewed knowledge | Canonical Markdown and versioned JSON metadata, sources, claims and typed relationships | Reviewable authority with stable identity and scope |
| Portable projections | Deterministic JSON index, typed graph, backlinks and cited context | Rebuildable views over authorized records |
| Optional local query store | SQLite node/edge relations and FTS5 lexical index | Disposable acceleration and logical backup; not the source of truth |
| Optional experiments | Vector/CozoDB/OpenViking/RDF or JSON-LD | Not required for the first indexing/resync milestone |

Closed foundations include source adapters (#11), deterministic projections (#12), local/private workflow (#15), public discovery (#16), local registry (#30), ordinary query stores (#32), evaluated/deferred CozoDB (#33), and the synthetic preparation packet (#90). Their closure does not configure or populate a user's private corpus.

The existing SQLite adapter already implements reviewed build, incremental refresh, audit, traversal/backlinks, logical backup/restore, schema migration and owned reset. Do not reimplement it or require a new hosted database.

## Milestone: selected private indexing checkpoint, then resync

This is a finite proposed checkpoint, not an assigned GitHub milestone and not a claim of production readiness.

1. **Qualify the combined offline workflow.** Reuse the source/capture and existing JSON/SQLite implementations in the [store-resync checkpoint](store-resync-checkpoint.md). Exercise one selected synthetic collection, exact citations, a real input revision, renewed authority, refresh and clean rebuild. This supplies code evidence, not a populated private Garden.
2. **Choose and configure one real bounded corpus.** Pin the engine, local garden/vault/query locations, source IDs, formats, budgets and applicable access/classification. Keep private configuration and data outside this public repository. Reuse retained originals before downloading again.
3. **Capture, review and populate.** Keep source capture separate from reviewed knowledge and calculated interpretations. Preserve provider/source identities, bytes, versions and review decisions. Build current JSON and SQLite projections from the same authorized records.
4. **Prove refresh and recovery on that corpus.** Repeat unchanged input without duplicates; change a source and renew the session; inspect stale-output handling; reconcile a skipped event; rebuild projections and compare supported fingerprints, search, graph and evidence results. A rename/move keeps logical identity.
5. **Build a useful entrypoint.** Run and review the existing revision-bound brief and assistant evidence map under #162; do not build another generator. Record source coverage and unsupported/preserved-only formats. A saved PDF/image is not automatically searchable.
6. **Stop and resync.** Map completed criteria to actual evidence, record operator configuration and remaining limits, then choose the next work. Close only issues whose complete acceptance is met. Broad parents can remain open while this selected checkpoint passes.

Ordinary personal/offline operation uses the supported current local policy. Whole #29/#31 umbrellas, optional confidential-runtime integrations, all Studio journeys and permanent engine adoption are not automatic blockers for that bounded path. A corpus needing stricter classification or a new runtime must satisfy its actual policy boundary.

For a later full Garden baseline, agree on a selected source set and dated cutoff. Use bounded resumable jobs for one logical version; label late arrivals, excluded credentials, unsupported formats and missing extraction explicitly. A pending outbox receipt is not an applied index acknowledgement. Correctness must also survive full reconciliation without a background watcher.

### Existing issues to work next

| Order | Issue | Bounded outcome |
| --- | --- | --- |
| 1 | [#87](https://github.com/egohygiene/mindgarden/issues/87) | Configure and qualify the selected capture → review → JSON/SQLite query/refresh/rebuild path using existing source-vault and scope services. |
| 2 | [#162](https://github.com/egohygiene/mindgarden/issues/162) | Review the reproducible human/assistant brief and exact evidence entrypoint for those represented revisions. |
| 3 | [#213](https://github.com/egohygiene/mindgarden/issues/213) (original #37) | Qualify the selected consumer's freshness, changed inputs and missed-event full reconciliation. |
| After setup | [#205](https://github.com/egohygiene/mindgarden/issues/205) | Discover/persist cross-domain relationships only after actual private stores are created and populated. Curated relationships must survive rebuild. |

Compaction (#46), provider/UI journeys and optional engines do not need to expand the first milestone. Preserve their existing functional acceptance and explicit deferments.

## Closed during this reconciliation

[#165](https://github.com/egohygiene/mindgarden/issues/165) is closed against its original fictional Studio-chat → reviewed local PDF/evidence scope. All three criteria have merged implementation and prior desktop/mobile browser/PDF qualification; five focused current-main tests passed. The [issue's acceptance reconciliation](https://github.com/egohygiene/mindgarden/issues/165) links the evidence. Private inputs and live provider-assisted authoring remain separately scoped follow-ups, not invented closure prerequisites.

#162 remains open for the original operator disposition of the shipped fictional proposal and two links. Its generator, four focused tests and relocation demo pass; the receipt correctly still says awaiting human review. No private corpus or RDF engine is required to finish that child.

## All remaining issues, grouped by dependency

Each of the 33 currently open issues below appears once; the separately completed #165 is excluded. A group is a work lane, not a claim that every item is immediately actionable. The remaining-gate descriptions distinguish implemented foundations from actual operator, owner, runtime or consumer evidence.

### Storage, scope and projection owners (7)

Use the supported ordinary local baseline now; resolve only the remaining acceptance that applies to the selected pilot. Broader confidential/declassification/platform claims stay gated.

| Existing issue | Remaining gate |
| --- | --- |
| [#14 — Route knowledge across gardens with a private fallback](https://github.com/egohygiene/mindgarden/issues/14) | Public/policy-changing lifecycle and broader recovery remain; matching-policy ordinary private move/split/merge/reference repair is already evidenced. |
| [#29 — Define federated garden scopes and sensitivity inheritance](https://github.com/egohygiene/mindgarden/issues/29) | Accepted classification/declassification and wider runtime/policy assurance; preserve existing independent scope and sensitivity semantics. |
| [#31 — Enforce scoped retrieval and derived-output sensitivity](https://github.com/egohygiene/mindgarden/issues/31) | Normative confidential policy and actual intended-runtime assurance plus retained boundary acceptance; ordinary deterministic scoped filtering is already implemented. |
| [#35 — Add provenance-preserving confidential document ingestion](https://github.com/egohygiene/mindgarden/issues/35) | Positive confidential execution/runtime assurances remain; the ordinary PDF extraction/managed-process synthetic baseline is already present. Broader formats are separate scope. |
| [#37 — Treat knowledge projections as dependency builds with evidence-backed claims](https://github.com/egohygiene/mindgarden/issues/37) | Qualify actual selected consumers/private bounded inputs against dependency fingerprints, selective invalidation and full missed-event reconciliation. |
| [#45 — Define the private content-addressed source and media vault](https://github.com/egohygiene/mindgarden/issues/45) | Qualify the selected actual source-vault/configuration and recovery boundary; approved-copy/declassification/GC and broader provider/runtime assurances stay explicit. Optional providers are not baseline prerequisites. |
| [#87 — Connect Drive collections with explicit garden locations and incremental refresh](https://github.com/egohygiene/mindgarden/issues/87) | Run and qualify an explicitly configured bounded actual Drive/private-workspace capture and refresh; broader native/export/platform/provider cases stay separately identified. |

### Bounded pilot, reviewed brief and milestone reconciliation (3)

Connect the existing source-to-query path, produce an inspectable entrypoint, then stop for a scope/evidence resync.

| Existing issue | Remaining gate |
| --- | --- |
| [#20 — Validate the complete workflow with Empathy and a legacy archive](https://github.com/egohygiene/mindgarden/issues/20) | Approved actual legacy archive pilot/redacted report and outstanding final consumer mount/Relay inputs; synthetic golden path is already accepted. |
| [#86 — Coordinate the local source-to-reviewed-packet workflow and deferred extensions](https://github.com/egohygiene/mindgarden/issues/86) | Reconcile actual child dispositions, source-to-reviewed-packet state and remaining operator/private/model gates; keep deferred extensions deferred. |
| [#162 — Prepare a reviewed garden brief and assistant entry point](https://github.com/egohygiene/mindgarden/issues/162) | The fictional brief generator and reproducibility/freshness checks are implemented. The existing attributed proposal and candidate links still need operator accept/revise/reject; no private corpus or RDF engine is required for this finite child. |

### After store setup: compaction and cross-domain relationships (2)

Do not make full compaction quality or relationship discovery a prerequisite for first indexing. #205 explicitly waits for actual store setup and population.

| Existing issue | Remaining gate |
| --- | --- |
| [#46 — Define provenance-preserving hierarchical compaction and retention](https://github.com/egohygiene/mindgarden/issues/46) | An approved private compaction pilot and broader quality/retention evaluation remain. Source retention stays separate; no source deletion is implied. |
| [#205 — Discover and persist cross-domain Garden relationships after private store setup](https://github.com/egohygiene/mindgarden/issues/205) | Actual private stores must exist and be populated first; then prove typed, reviewed, provenance-backed relationship discovery and idempotent rebuild without changing originals. |

### Shared product, research and Studio journeys (6)

Parallel/follow-on product work, with its own provider/runtime/UI acceptance. It is not a blanket blocker for the first no-model index milestone.

| Existing issue | Remaining gate |
| --- | --- |
| [#47 — Deliver the first shared CLI, API, and web second-brain vertical slice](https://github.com/egohygiene/mindgarden/issues/47) | Accepted architecture plus a clean shared CLI/API/web/runtime journey, persistence/rebuild/recovery and scoped consumer canaries; no implicit framework/topology selection. |
| [#89 — Add a scoped AI research role that returns evidence-backed context to assistants](https://github.com/egohygiene/mindgarden/issues/89) | Broader live/local-model qualification and research quality/budget/policy evidence remain; deterministic synthetic research capability is not full model/private acceptance. |
| [#161 — Pilot Studio chat with Codex and a cited monthly booklet](https://github.com/egohygiene/mindgarden/issues/161) | Integrate brief, selected Drive capture/refresh, qualified provider/chat and reviewed booklet in one repeatable journey; retain parent acceptance. |
| [#163 — Prove a local Codex connection through a Studio provider adapter](https://github.com/egohygiene/mindgarden/issues/163) | Choose a supported, pinned local Codex adapter path and prove a live synthetic turn with sign-in, streaming, cancellation and bounded authority. |
| [#164 — Add scoped chat and source navigation to Mindgarden Studio](https://github.com/egohygiene/mindgarden/issues/164) | Qualify source/chat navigation, citations, denied/stale evidence and disconnected/cancel/resume browser behavior through the supported provider path. |
| [#166 — Qualify a second AI provider for Studio](https://github.com/egohygiene/mindgarden/issues/166) | Select and qualify a second provider against the shared contract; prove disconnect, removal, disclosure and capability differences. |

### Cross-cutting roadmap and architecture/decision owners (6)

Human architecture/policy decisions apply before consequential choices. Umbrellas reconcile child outcomes; they do not justify replacing completed adapters.

| Existing issue | Remaining gate |
| --- | --- |
| [#5 — Deliver the Mindgarden 1.0 execution roadmap](https://github.com/egohygiene/mindgarden/issues/5) | Reconcile current closed children and remaining true 1.0 gates; old unchecked child boxes do not reopen closed accepted scope. |
| [#40 — Productize Mindgarden as a self-hostable second-brain platform while preserving the CLI](https://github.com/egohygiene/mindgarden/issues/40) | Broader self-hosted product umbrella: reconcile children and remaining accepted architecture/runtime/consumer outcomes, not one giant implementation issue. |
| [#41 — Backfill repository ADR history and enable continuous decision capture](https://github.com/egohygiene/mindgarden/issues/41) | Shared ADR foundations and human policy readiness gate the bounded evidence-backed history backfill and continuous capture. |
| [#42 — Ratify the target self-hosted Mindgarden architecture through an ADR sequence](https://github.com/egohygiene/mindgarden/issues/42) | Human disposition of consequential ADR choices and an accepted ownership/topology map; proposed ADRs and synthetic prototypes are not ratification. |
| [#43 — Publish Mindgarden decision lineage at /decisions/](https://github.com/egohygiene/mindgarden/issues/43) | Use the shared decision-ledger renderer/shell for the final /decisions/ route and its accessibility/consumer/publication proof. |
| [#44 — Project ADRs as typed knowledge and federated decision relationships](https://github.com/egohygiene/mindgarden/issues/44) | Complete typed ADR projection/federation integration and owner-policy acceptance with canonical ADR bodies retained in place. |

### Other consumers, publication and release (6)

Retain the distinct 1.0, portal, bookmark and post-1.0 horizons. Studio is not automatically a prerequisite for every 1.0 release criterion.

| Existing issue | Remaining gate |
| --- | --- |
| [#17 — Build the Obsidian-like garden web experience](https://github.com/egohygiene/mindgarden/issues/17) | Full manual accessibility and actual selected consumer/hosting/mount acceptance; bounded automated graph/search/route proofs are not full UI closure. |
| [#18 — Make garden builds composable with repository portals](https://github.com/egohygiene/mindgarden/issues/18) | Final selected portal mount/composed promotion/recovery and reusable Relay adoption; the local compositor and prior hosted consumer are already evidenced. |
| [#19 — Release Mindgarden 1.0 with reproducible artifacts](https://github.com/egohygiene/mindgarden/issues/19) | Reproducible reviewed 1.0 artifacts, clean install, PyPI/OIDC/public release and consumer pinning after the actual release gates. |
| [#21 — Emit reviewed insight candidates for infographic pipelines](https://github.com/egohygiene/mindgarden/issues/21) | Approved private-to-public derivation and downstream renderer adoption remain; existing reviewed insight export is not authority to publish private evidence. |
| [#27 — ci(releases): pilot the Python package release convention](https://github.com/egohygiene/mindgarden/issues/27) | Approved organization Python release convention integration and release-candidate/artifact qualification, coordinated with release owners. |
| [#48 — Deliver a reviewed bookmark-cleanup and Akashic-publication vertical slice](https://github.com/egohygiene/mindgarden/issues/48) | Qualify the real reviewed bookmark-cleanup and independently approved sanitized Akashic journey; synthetic private/public boundary proofs alone do not finish it. |

### Optional or explicitly deferred format/engine work (3)

#88 and #91 are explicitly deferred until queue disposition plus reconciliation. #34 is an optional evaluation, not a required datastore.

| Existing issue | Remaining gate |
| --- | --- |
| [#34 — Evaluate OpenViking as an optional context and memory projection](https://github.com/egohygiene/mindgarden/issues/34) | Optional OpenViking evaluation against baseline costs/privacy/rebuild; a reject/defer outcome must leave the deterministic path useful. |
| [#88 — Deferred: install and manage versioned data-only garden context packages](https://github.com/egohygiene/mindgarden/issues/88) | Explicitly deferred local context-package lifecycle proof; installing data must not install tools/skills or grant source access. |
| [#91 — Deferred: evaluate scoped RDF/JSON-LD context packages with W3C PROV lineage](https://github.com/egohygiene/mindgarden/issues/91) | Explicitly deferred RDF/JSON-LD/PROV format evaluation; do not adopt a new canonical format or reasoning database for the first indexing milestone. |

## Closure and scope discipline

- Preserve closed accepted work; an unchecked historical parent box does not reopen its completed child.
- Use `Refs #...` for bounded partial changes. Do not close an umbrella because a new fixture passes.
- Keep code-complete, operator-configured, pilot-verified, deferred and externally blocked states distinct.
- No production source move, deletion, publication, provider activation, policy ratification or service provisioning follows from this document.
- Reconcile live issue/PR state at the milestone before adding polish. Record newly found essential gaps under their current owner rather than creating duplicate broad epics.

Sources: the [open issue inventory](https://github.com/egohygiene/mindgarden/issues?q=is%3Aissue+is%3Aopen), [query-store guide](query-stores.md), [private pilot](private-pilot.md), [Drive capture](drive-capture.md), [dependency builds](dependency-builds.md), [coverage ledger](open-issue-coverage.md), and the individual linked issue acceptance criteria.
