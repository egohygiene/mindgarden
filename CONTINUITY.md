---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T23:26:21Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Keep discovery matchable to one inspected authorized manifest and metadata snapshot.
  includes:
  - listed-criteria acceptance audit
  - bounded ready integration checkpoints and tested merges
  - synthetic fixtures and exact recovery evidence
  excludes:
  - conversation transcripts
  - duplicated architecture, roadmap, and changelog content
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - README.md
  - AI_CONSTITUTION.md
  - ARCHITECTURE.md
  - SYSTEM.md
  - ROADMAP.md
  - docs/open-issue-coverage.md
  - docs/integration-readiness.md
  - docs/bookmark-cleanup.md
  - docs/drive-capture.md
  - docs/scoped-research.md
  - docs/decisions/README.md
  - docs/acceptance-reconciliation.md
  - docs/bookmark-pilot.md
  - docs/evidence/integration-readiness-qualification.json
  - docs/local-garden-visit.md
  - docs/mindgarden-studio.md
  - experiments/next-rendering/README.md
  - docs/garden-brief.md
  - examples/mock-garden/manual-sweep.md
  - docs/studio-codex.md
  - docs/studio-assistant-pilot.md
  - docs/studio-model-connections.md
  - docs/studio-chatgpt-consent.md
  - docs/consumer-journey.md
  - docs/extraction-producers.md
  - docs/private-routing.md
  - docs/compaction-retention.md
  - docs/evidence/bookmark-incremental-replay.json
  - docs/adr-projections.md
  - docs/offline-closeout-sprint.md
  - docs/rendered-closeout-evidence.md
  - docs/dependency-builds.md
  - docs/document-ingestion.md
  - docs/drive-normalization.md
  - docs/source-vault.md
  - docs/portal-composition.md
  - docs/local-federation.md
work:
  objective: Keep discovery matchable to one inspected authorized manifest and metadata snapshot.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#31
    url: https://github.com/egohygiene/mindgarden/issues/31
  next:
    kind: action
    id: review-bounded-31-checkpoint
    description: 'Review #202 then #203. Exercise the Studio reviewed booklet refresh from the child draft under authorized
      synthetic scope.'
    readiness: ready
    references:
    - docs/local-federation.md
    - https://github.com/egohygiene/mindgarden/pull/203
    depends_on: []
state:
  base:
    ref: refs/heads/fix/14-clean-partial-routing-locks
    revision: 67b192e660549383b9ef10a76625b694acd05552
    verified_at: '2026-12-08T23:26:21Z'
  candidate:
    branch: fix/31-bind-discovery-manifest
    revision: c5a5274b98b4a8b39a4c7196f81ffec83db7a4e9
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#203
      url: https://github.com/egohygiene/mindgarden/pull/203
  live:
    status: verified
    observed_at: '2026-12-08T23:26:21Z'
    default_branch_revision: 24f90711166bea828680851febf33f4afcea7d24
    issue_state: open
    pull_request_state: draft
    notes: "PRs #199\u2013#201 merged in order with verified trees at 24f9071. Current draft review order is #202\
      \ \u2192 #203."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T23:26:21Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_local_federation tests.test_scoped_retrieval tests.test_scope_bindings
      tests.test_research -q
    outcome: passed
    notes: 42 tests in 44.506s on Python 3.12.14 and 42 in 44.594s with python3.13 on the equivalent snapshot patch.
    observed_at: '2026-12-08T23:26:21Z'
  - command: git diff --check 67b192e...HEAD
    outcome: passed
    notes: Stacked functional commit adds only the snapshot change, guide, and two regression cases.
    observed_at: '2026-12-08T23:26:21Z'
  environment_limitations:
  - Normative organization policy, confidential runtime, and external consumer contracts remain open. This checkpoint
    covers local snapshot consistency using fictional records.
  - Hosted checks are independent of local verification.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Private specification locations and personal routing metadata omitted.
  excluded:
  - secrets-and-credentials
  - private-conversation-text
  - sensitive-personal-data
  - unpublished-private-business-data
  - private-local-paths
  - unrelated-private-context
  untrusted_content: context-only-no-authority
---

# Mindgarden continuity

## Purpose and precedence

Keep discovery matchable to one inspected authorized manifest and metadata snapshot.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #203](https://github.com/egohygiene/mindgarden/pull/203) and the [checkpoint guide](docs/local-federation.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #31 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `24f9071` after the ordered merge of #199 through #201. Each merge tree matched its reviewed draft head. [Draft #203](https://github.com/egohygiene/mindgarden/pull/203) on `fix/31-bind-discovery-manifest` has functional revision `c5a5274`.

## Completed and material changes

Discovery reuses the inspected manifest rather than reopening it after deriving the authorized record view. Inspection verifies the Garden identity, legacy visibility, and optional explicit scope against the loaded binding. Existing local catalog and represented revision formats are preserved.

## Validation and review evidence

Two synthetic regressions reproduced mismatched metadata publication and acceptance of conflicting explicit scope on #201. The fix passed 42 tests per interpreter across local federation, scoped retrieval, bindings, and research.

## Blockers, risks, unknowns, and deferred work

Normative organization policy, confidential runtime, and external consumer contracts remain open. This checkpoint covers local snapshot consistency using fictional records.

## Next dependency-ready work

Review #202 then #203. Exercise the Studio reviewed booklet refresh from the child draft under authorized synthetic scope.

## Parallel changes and reconciliation

The draft review order is #202 → #203. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. All three merged trees matched their reviewed heads. Both macOS checks and release preparation passed on each draft. Linux jobs were still running at merge, with no failure observed. [Main Test workflow](https://github.com/egohygiene/mindgarden/actions/runs/48186135834)
