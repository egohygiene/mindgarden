# Decisions, vault, and compaction closeout

This checkpoint covers the local implementation and verification available for [#43](https://github.com/egohygiene/mindgarden/issues/43), [#44](https://github.com/egohygiene/mindgarden/issues/44), [#45](https://github.com/egohygiene/mindgarden/issues/45), and [#46](https://github.com/egohygiene/mindgarden/issues/46). Remaining acceptance follows [#213](https://github.com/egohygiene/mindgarden/issues/213). The original issues preserve the full criteria. Closing them through consolidation does not approve an ADR, publish a route, authorize private processing, or qualify an external owner’s implementation.

## #43 · Decisions publication

| Criteria | Evidence and disposition |
| --- | --- |
| Inherited Hygiene plus canonical Mindgarden ADRs, existing Relay renderer | The pinned Hygiene → Observatory normalization and local Relay composition read the canonical records and shared inputs. The Hygiene baseline policy is accepted. Mindgarden’s remaining human architecture decisions stay in #42. [Hygiene ratification](https://github.com/egohygiene/hygiene/blob/e3ed09dc52c6d1aa597eaf597976f9e608942586/docs/decisions/RATIFICATION.md#L57-L68) |
| Caller-owned output, sibling routes, reproducible rebuild | The local browser proof composes into a caller-owned output, compares independent rebuilds and checks the `/garden/` and other caller-supplied sibling surfaces. No parallel renderer or production deployment is introduced. |
| Exact source and represented revision, superseded history, cross-repo authority | The normalized source proof preserves exact pins and terminal history. Relay shows the enclosing snapshot revision on inherited ADR cards. Observatory drops the inferred assertion of tracked edges before Relay renders their links. The pinned browser replay exposes both gaps without changing canonical ownership or asserted authority. |
| Empty, legacy, partial, invalid and stale views, accessibility and responsive layouts | Authority filtering and deep links, compare/reload, keyboard and print reading have local evidence. Relay’s shell emits two banner landmarks and a control outside the main landmark. The rest of the state/filter matrix and manual assistive-technology qualification stay in #213. [Preview details](adr-projections.md) |
| Local preview and PR artifact before publication | A caller can retain the verified 22-file synthetic preview and inspect the browser report. The older hosted preview run was successful; its artifact was no longer available and the repository reported Pages disabled. A renewed Relay PR artifact, caller-owned production deployment and rollback require approved host composition and Relay #27/#33. [Prior hosted run](https://github.com/egohygiene/mindgarden/actions/runs/43345132986) |

## #44 · Typed ADR projection

| Criteria | Evidence and disposition |
| --- | --- |
| Versioned schema, deterministic output, canonical ADR ownership | Existing `mindgarden.adr-projection/v1` artifacts and byte-equivalent golden replay retain exact canonical references without copying ADR prose into `.garden/`. The supported Observatory input envelope remains alpha.2. |
| Lifecycle/supersession, cross-repository ownership | Terminal nodes remain visible. The local guard fails closed on duplicate or invalid source/entity identities before filtering and withholds decision edges with missing or unsupported direction. This prevents an excluded duplicate from silently selecting the canonical endpoint. |
| Public leak protection, scoped and budgeted context, exact evidence | Public fixtures exercise withheld identities and exact pins. Existing bounded agent context emits explicit selection reasons. Broken evidence remains distinguishable from valid present source data. The public-safe stale, incompatible, unavailable and ambiguity coverage must grow only under the shared supported vocabulary. |
| Inherited, local, superseded, conflict, private and cross-repository goldens | Local and cross-repository public fixtures, terminal history and restricted-data negatives exist. Normative conflict/claim/component/projection relations, source-backed narrative shape, and inherited/private authorization require an owner contract before adding positive proof. |
| Consumption by Relay and Observatory without parsing HTML | The reproducible owner proof uses a common normalized Observatory input for Mindgarden and Relay. It does not demonstrate that either owner consumes Mindgarden’s emitted ADR projection. That consumer proof remains in #213. |

## #45 · Private source and media vault

| Criteria | Evidence and disposition |
| --- | --- |
| Versioned manifest and filesystem operation, exact hash/provenance, duplicates | The local vault, assets and adapter suites cover versioned state, archive/media content IDs and exact evidence across plain offline storage. Exact bytes deduplicate independently of their portable source references. [Source vault](source-vault.md) |
| Triage, mobility and backup/restore/audit | Existing #130/#193/#199 and mixed-vault proofs preserve originals and separate triage from deletion. The added fresh-process regression reproduces termination during staging and before and after the immutable link, then proves audit, same-content replay, and exact export/restore. Relocation and referenced views use existing reviewed recovery commands. |
| Public metadata boundary, removable adapters, failure states | Synthetic checks cover excluded private metadata, corrupt, missing, unsupported and unavailable cases, and removal of an optional synthetic storage adapter. Recognized private staging cannot poison committed inventory. Unknown files, invalid layouts and links continue to fail verification. |
| Approved copies, destructive retention and wider qualification | Encryption/remote capabilities remain unavailable by default. Keep explicit reference versus approved-copy rights, policy-controlled lower-sensitivity derivatives, operator-reviewed garbage collection, private encrypted/remote adapter qualification, and native-platform/power-loss recovery in #213. Earlier unowned orphans directly inside content buckets remain unsupported and are preserved for reviewed recovery. |

## #46 · Compaction and retention

| Criteria | Evidence and disposition |
| --- | --- |
| Schema, exact source spans, unknown/conflict/uncertainty, deterministic replay | The existing model-independent design uses versioned schemas, exact citations, a 13-node authored archive hierarchy, explicit unknown/outdated/conflicting statements and deterministic rebuild. [Compaction and retention](compaction-retention.md) |
| Incremental invalidation, distinct retention policies, measurable quality | The fictional multi-source correction marks four nodes stale and leaves five current. The recorded metrics cover exact coverage, compression and retained qualifications. Archival, knowledge, context and publication have distinct policies. Model/scaling comparisons remain outside the fixture evidence. |
| Privacy and human-reviewed application | Reviewed plans gate application and keep originals intact. The source-only preview now checks the complete exact evidence grant set and aggregate budget before opening any source body, including when an authorized span precedes an ungranted one. |
| Synthetic archive and approved private pilot | The synthetic hierarchy passed. The separate private pilot remains tied to #20 and explicit source and disclosure approval. Retain reviewed destructive modes, legal holds and recoverable garbage collection, approved public derivative retention, and actual consumer expiry/revocation as owner-dependent acceptance under #213. |
