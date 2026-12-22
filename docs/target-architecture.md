# Target architecture: decision and ownership map

This #42 checkpoint maps proposed architecture and prerequisites for the current
CLI, bounded local proofs and broader product work.
[Product destination #40](https://github.com/egohygiene/mindgarden/issues/40)

## Decision state and precedence

Explicit user authority, repository policy, accepted architecture and owner
contracts govern implementation. Proposed ADRs do not become accepted because a
draft is tested or merged. ADR-0007–0024 retain `status: proposed` and
`approval: null`. Their implementation fields record the evidence for each
proposal. Ratification requires its own maintained authority record.
No new accepted or rejected decision is recorded by this checkpoint. Alternatives
discussed in proposals are not independently ratified rejections.

Legacy ADR-0001–0006 retain their original labels in DECISIONS.md. The historical
authority and lineage review from #41 now lives in #213. Relevant historical
evidence can inform a decision while current proposal review proceeds. Hygiene's
pinned policy governs new records. Record the approver, date, durable approval
link, rationale, affected contracts and repositories, and implementation issues.
[Policy pin](decisions/policy-reference.json) · [Decision index](decisions/README.md) · [#213](https://github.com/egohygiene/mindgarden/issues/213)

## Coverage of the ten required decisions

| #42 topic | Proposed ADR | Current implementation evidence | Remaining decision/proof |
| --- | --- | --- | --- |
| 1. Canonical ownership and source precedence | [0007](decisions/ADR-0007-portable-consumer-knowledge.md), [0010](decisions/ADR-0010-local-scope-and-review-authority.md), [0022](decisions/ADR-0022-reviewed-canonical-transitions.md) | Consumer-owned portable records, scoped review and recoverable private routing | Hygiene #39/#61 and Akashic #174 boundary decisions, public or policy-changing transitions under #213, and #48's two approval flows |
| 2. Originals and large assets | [0008](decisions/ADR-0008-immutable-source-vault.md), [0023](decisions/ADR-0023-document-classification-and-local-reader.md), [0024](decisions/ADR-0024-private-assets-and-explicit-storage-ports.md) | Filesystem checksum, audit, export, restore and relocation. Ordinary PDF parsing and interrupted private vault recovery have local proof. [Vault and recovery](43-46-closeout.md#45--private-source-and-media-vault) | Remaining #35/#45 proof under #213, including confidential execution, encrypted/provider qualification and reference-versus-copy rights |
| 3. Shared services/interfaces | [0009](decisions/ADR-0009-shared-local-application-services.md) | CLI and React Studio's local Python server use the same application services. [Studio](mindgarden-studio.md#architecture-and-ownership) | Shared authenticated API, web/worker lifecycle and service parity under #47 |
| 4. Canonical versus disposable stores | [0007](decisions/ADR-0007-portable-consumer-knowledge.md), [0011](decisions/ADR-0011-public-federation-projections.md), [0016](decisions/ADR-0016-query-store-baseline.md) | Deterministic lexical, graph, context and public projections with reviewed dependency builds. [Dependency builds](dependency-builds.md) | Selected real-consumer invalidation and full reconciliation from #37, tracked in #213 with #86/#87 |
| 5. Query-store baseline | [0016](decisions/ADR-0016-query-store-baseline.md) | #32 delivered the optional SQLite adapter. #206 proved JSON/SQLite parity, changed-input refresh and clean rebuild from captured sources. [Resync checkpoint](store-resync-checkpoint.md) | Maintainer disposition before broader store adoption, measured workload evidence for optional engines |
| 6. User/collaboration/tenancy | [0017](decisions/ADR-0017-local-user-and-tenancy-boundary.md) | Explicit local single-user/single-writer baseline | Identity, membership, sync/conflict and tenant threat model before expansion |
| 7. Minimal topology and Realm | [0018](decisions/ADR-0018-minimal-runtime-topology.md) | Python-only CLI and reader. A Vite build prepares Studio's static assets, and optional public rendering uses pinned Quartz. [Local visit](local-garden-visit.md) | Realm #20/#34 lifecycle and minimal authenticated self-host proof under #47 |
| 8. Jobs/lifecycle/retention | [0019](decisions/ADR-0019-bounded-operations-and-retention.md) | Digest-bound plans, owned outputs, recovery, dependency builds and authored synthetic compaction/invalidation. [Retention proof](43-46-closeout.md#46--compaction-and-retention) | Representative private corpus under #20 and reviewed retention, holds, recovery and deletion policy under #213 before worker or destructive operation decisions |
| 9. MCP and agent authority | [0020](decisions/ADR-0020-agent-interface-authority.md) | Scoped CLI research and context, expiration and revocation checks, exact evidence. [Research guide](scoped-research.md) | Aether #69 capability handoff and synthetic transport parity before exposing a shared agent interface |
| 10. Build versus integrate | [0021](decisions/ADR-0021-build-versus-integrate.md) | Optional Obsidian profile and pinned Quartz baseline with removable experiments. [Resource lookup](evaluations/contextual-resource-lookup.md) · [Reviewed memory](evaluations/reviewed-memory.md) | Per-candidate workload, license and exit proof before changing dependencies or introducing a service |

Public site, design, registry and composition boundary proposals are separately
recorded in ADR-0012–0015. They do not select the broader application framework.

## Canonical, generated and control ownership

| Layer | Source of truth and owner | Derived/control boundary |
| --- | --- | --- |
| Captured artifact | Mindcap/supplying producer owns capture fidelity, identity and package contract | Mindgarden consumes supplied captures; it does not silently acquire remote data |
| Original bytes/attachments | Consumer's explicit private vault owns immutable content | Content hash is distinct from logical artifact ID and physical location; provider credentials stay local |
| Normalized text/segments | Mindgarden adapter records deterministic transform/version and exact evidence | Original and normalized hashes/locators remain separately verifiable; normalization is not review |
| Reviewed knowledge/claims/synapses | Each repository, organization or person owns their portable Garden records | Human review records authority, attribution, uncertainty and contradictions; it does not assert universal truth |
| Archival reservoir | Athena owns its separate archive domain | An archive is a referenced source/integration, not a silently duplicated living Garden |
| Public resource catalog/Atlas | Akashic owns reviewed public Markdown/resources and stable IDs | Mindgarden indexes/references generated public projections; private cleanup cannot mutate Akashic |
| Query/index/graph/vector/UI store | Disposable Mindgarden or consumer projection | Exact input revisions, effective scope, rebuild/export/teardown are mandatory |
| Public site and portal | Checked static artifact; consumer owns final composition/deployment | Mindgarden owns output manifest/CLI; Relay owns reusable build mechanics |
| Registry/session/locations | Explicit machine-local consumer control | Membership labels, paths, credentials and authority digests do not enter portable/public lineage |

Existing local-path source records remain supported for compatibility and
synthetic fixtures. The proposed private-vault boundary for originals does not
authorize moving or deleting real sources. Raw archives and attachments never
enter public output merely because their source metadata is referenced.

Source precedence is typed rather than a global last-write rule: original bytes
establish what was captured; normalization establishes a reproducible rendering;
reviewed records establish a consumer's current interpretation. Conflicting or
superseded evidence stays explicit. Repository/organization discovery references
personal/restricted gardens only through authorized views; it cannot take their
ownership. Public curated knowledge requires its own approval, not a weaker
classification inherited from a destination name.

## Repository and runtime responsibility map

This reconciles existing SYSTEM.md with the live Hygiene #61, Mindgarden #40/#42
and Akashic #174 requirements. These are ownership pointers, not mutable runtime
dependencies or claims that every owner has accepted its integration.

| Owner | Responsibility and handoff | Boundary retained here |
| --- | --- | --- |
| Hygiene | Normative information flow, architecture/decision policy and cross-repository ownership | Local policy fixtures do not complete Hygiene #39/#61 |
| Mindgarden | Semantic contracts, normalization, curation, routing, retrieval/context and federation | Consumer records stay consumer-owned; no agent/runtime/provider takeover |
| Mindcap | Faithful capture, verified bundles and source/delta handoffs | Capture approval does not approve knowledge/publication |
| Akashic | Public curated resource knowledge and Atlas | Independent sanitized candidate intake/review; no private browser history |
| Athena | Archival reservoir | Referenced evidence, separate archival ownership/retention |
| Aether | Agent instructions, skills and bounded provider-neutral session capabilities | No self-granted tools, gardens, budgets, network or export authority |
| Realm | Local/self-hosted provisioning, Compose, runtime/model gateways and lifecycle | No duplicate Garden engine; host isolation needs its own proof |
| Relay | Pinned validation/build/publication orchestration | Does not select content or grant publication authority |
| EgoLint | Shared lint/validation mechanics and release-convention checks | Mindgarden remains owner of semantic validation rules |
| Pace | Reviewed convergence and human-owned live focus queue | Activity is evidence, not automatic strategic priority |
| Observatory | Read-only normalized evidence, freshness and projections | No remediation, privacy or content-ownership authority |
| Holon | Materialize pinned contracts/scaffolding | No live Garden database or copied engine |
| Identity | Brand/design authority and reusable identity sources | Mindgarden tokens are a proposed local consumer; no brand ratification claimed |
| RenderFlow | Rendered design/documentation experiences | Output remains derived; no private source access by default |
| Flow | Product/process intake and workflow coordination | Consumes contracts; does not become canonical semantic storage |
| Organization `.github` | Organization coordination and aggregate projections | Links to owner issues; no duplicate policy or issue state |
| Beacon | Optional packaging/distribution of a real publication artifact | No publication dependency for the local knowledge workflow |
| Human consumer/maintainer | Review, declassification, cleanup, publication and merge decisions | Agent implementation and passing tests never replace this authority |

## Two independently approved reference journeys

The implemented finite archive journey is captured original → normalized evidence
→ authored curation → reviewed prompt-bank record → scoped exact-citation search
→ bounded context → vault relocation/rebuild. The synthetic workflow runs with
model providers disabled. Aether-governed execution and feedback into new
reviewed proposals follow as separate capabilities. The context pack carries
evidence and the session determines tool and write authority.
[Private workflow proof](private-garden-evidence.md)

The private bookmark rehearsal verifies captured snapshots, private cleanup
approval, and re-importable output through a pinned offline reader with synthetic
data. The operator's browser import and independent public handoff remain #48
acceptance. [Rehearsal](bookmark-pilot.md) · [#48](https://github.com/egohygiene/mindgarden/issues/48)

1. Consume a verified Mindcap bundle/delta through its actual versioned contract.
2. Plan private reconciliation, duplicate/near-duplicate grouping and quarantine.
3. Obtain cleanup approval; emit a reversible browser-import projection without
   silently changing originals or the live browser.
4. Separately propose per-item sanitized publication candidates, excluding private
   folders, notes, timestamps, session/account metadata and aggregate existence.
5. Obtain independent publication approval through Akashic's actual intake contract.
6. Validate and create a draft PR; a human merge changes canonical public catalog.
7. Consume a rebuilt public Garden projection by stable Akashic IDs/revisions.

Cleanup approval grants no publication authority. Publishing a resource does not
approve private deletion. Removing a personal bookmark never deletes its public
catalog counterpart. These requirements are not claimed as a completed #48 proof.
Unavailable/incompatible producer/intake contracts remain explicit gaps rather
than invented formats.

## Deferred choices and revisit triggers

No deadline below grants adoption authority; it triggers another evidence review.
Revisit at the stated event or by **2027-01-01**, whichever comes first.

| Choice | Evidence needed before decision | Owner/trigger |
| --- | --- | --- |
| Broader SQLite adoption | Scoped parity, local sample measurements and reviewed refresh/recovery are available. Select a representative workload and establish target resource, latency and recovery evidence. [Query-store measurements](query-stores.md) | Mindgarden #42 and ADR-0016 before changing the default or expanding the supported deployment |
| CozoDB/Meilisearch/vector stores | CozoDB #33 completed a bounded evaluation. Any adoption requires workload benefit, exact pins/licenses, privacy/cost/operational and removal evidence. [CozoDB](evaluations/cozodb.md) | #42 and organization search #478, when the baseline reaches a measured limit |
| API/web framework, editor, authentication | Selected single-user wedge, interface parity, security/accessibility and identity lifecycle | #40/#47; before framework or private network endpoint |
| Collaboration/multiple writers/tenancy | Membership, conflict/sync, revocation, audit, export/deletion and host assurance | #47, Aether/Realm; before second writer or shared access |
| Worker/queue/scheduler | Bounded job/checkpoint contract, cancellation/recovery and resource need | #42/#47, follow-up from #37/#46 in #213 and Realm, before recurring background work |
| MCP transport/SDK | Aether #69 compatible capability handoff, read parity and denied-escalation fixtures. #51 supplies provider-switch evidence. | Aether and Mindgarden #47, before endpoint/adapter adoption |
| SilverBullet | Pinned synthetic authoring/export experiment and license/identity/scope/exit evidence | #42/#47; before integration/code reuse |
| AFFiNE | Pinned synthetic editor/export experiment and collaboration/ownership/exit evidence | #42/#47; before integration/code reuse |
| Papra | Realm #41 pinned lab, document corpus, current immutable license/reuse review, provenance/export/removal results | Realm #41; before importing code/assets or documents |
| OpenViking | #34 completed a source review. A named workload needs exact native SDK/model and runtime proof, source round trips, quality, egress and exit evidence. [OpenViking](evaluations/openviking.md) | #213 with Realm and Aether, before an adapter proposal under #42 |
| Cognee | Pinned graph/memory experiment and provenance/invalidation/privacy/exit evidence | #42/#49; before adapter adoption |
| Destructive retention | Accepted policy, explicit human plan, hold/backups/deletion-verification and recovery limits | Hygiene and #213 (from #45/#46), before enabling a destructive operation |

## Dependency-ordered next work and retained gates

1. Review ADR-0007–0010 first. Record which local ownership, vault, service and
   review boundaries are ready for a decision. Reconcile any cross-repository
   ownership and policy changes with their owners. The historical migration can
   proceed in parallel through its shared validation gate. [Hygiene #61](https://github.com/egohygiene/hygiene/issues/61) · [Hygiene #39](https://github.com/egohygiene/hygiene/issues/39) · [Akashic #174](https://github.com/egohygiene/akashic/issues/174)
2. Review ADR-0011–0016 against the existing projection, registry, rendering,
   design and composition paths. ADR-0016 has local #32 and #206 evidence.
   Select a representative workload before deciding on a broader query store.
3. Review ADR-0019 and ADR-0022–0024 after the relevant custody and policy
   decisions. Retain #213's actual consumer invalidation, recovery and retention
   checks, plus the independently approved private corpus in #20. The existing
   #37/#46 synthetic evidence is ready to review.
4. Review ADR-0017–0018 and ADR-0020–0021 against a selected initial audience and
   use case. For #47, record the minimum service, identity, runtime and
   accessibility requirements. Add narrower ADRs when framework, authentication,
   tenancy, worker or agent transport choices become consequential. [Realm #20](https://github.com/egohygiene/realm/issues/20) · [Realm #34](https://github.com/egohygiene/realm/issues/34) · [Aether #69](https://github.com/egohygiene/aether/issues/69)
5. After human disposition of the relevant ADRs, link their implementation
   issues and affected repositories and derive the #40 implementation order
   from those decisions. #48 still requires separate private cleanup and Akashic
   publication approvals against the actual capture and intake contracts.
6. Keep Relay composition, the public Decisions mount and typed projection
   acceptance from #43/#44 in #213. #20 retains its approved private pilot and
   consumer evidence. #19 retains release acceptance.

The #209 resource-lookup evaluation is merged and its live Akashic integration
follows #213. #210 has a fictional longitudinal prototype with temporal qualifiers
in a derived view. A canonical temporal contract still needs a separate decision.
#211 and #212 remain discovery for optional plugin distribution and measured
workflow conformance. [Resource lookup evaluation](evaluations/contextual-resource-lookup.md) · [Longitudinal prototype](evaluations/longitudinal-profile.md) · [#211](https://github.com/egohygiene/mindgarden/issues/211) · [#212](https://github.com/egohygiene/mindgarden/issues/212)
