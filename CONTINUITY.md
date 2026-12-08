---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T20:31:37Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Verify the local migration workflow end to end and check saved projections against current authorized bytes
    after relocation.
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
work:
  objective: Verify the local migration workflow end to end and check saved projections against current authorized
    bytes after relocation.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#37
    url: https://github.com/egohygiene/mindgarden/issues/37
  next:
    kind: action
    id: review-bounded-37-checkpoint
    description: 'Review drafts #189 through #195 in order. Reproduce the synthetic local proofs from the #195 head
      while folder organization continues. When a private pilot is ready, select a small set of stable provider IDs
      and record its specific approval before live capture.'
    readiness: ready
    references:
    - docs/dependency-builds.md
    - https://github.com/egohygiene/mindgarden/pull/195
    depends_on: []
state:
  base:
    ref: refs/heads/fix/162-migration-safe-agent-entrypoint
    revision: 9a50609b8afe1b8a3c3400f3f6a1f0b3f6557940
    verified_at: '2026-12-08T20:31:37Z'
  candidate:
    branch: fix/37-check-relocated-projection-bundles
    revision: df08e08a3e1187ff45ae6bf4239bfe4bf438d925
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#195
      url: https://github.com/egohygiene/mindgarden/pull/195
  live:
    status: verified
    observed_at: '2026-12-08T20:31:37Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190 \u2192 #191 \u2192\
      \ #192 \u2192 #193 \u2192 #194 \u2192 #195."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T20:31:37Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_drive_review_refresh tests.test_vault_recovery tests.test_dependency_builds
      tests.test_context_dependencies tests.test_garden_brief -q
    outcome: passed
    notes: 38 cases on Python 3.12.14 in 121.865s and 38 with python3.13 in 105.436s on the same functional tree as
      df08e08.
    observed_at: '2026-12-08T20:31:37Z'
  - command: PYTHONPATH=src python -m unittest tests.test_scope_policy tests.test_scope_bindings tests.test_scoped_retrieval
      tests.test_output_scope tests.test_scope_bundle_outputs tests.test_context_dependencies tests.test_query_store
      tests.test_query_store_evolution tests.test_source_compaction -q
    outcome: passed
    notes: '83 on Python 3.12.14 in 201.631s and 83 with python3.13 in 212.665s on the published #191 runtime before
      the migration changes.'
    observed_at: '2026-12-08T20:31:37Z'
  - command: PYTHONPATH=src python3.13 scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: 'Combined tree produced the approved local PDF and eight exact references with AI off. Earlier baseline
      on #192 passed on both interpreters. Production web build and 11 tests passed.'
    observed_at: '2026-12-08T20:31:37Z'
  - command: python -S scripts/garden_brief_demo.py --workspace <owned-synthetic-directory> --require-source --prove-relocation
    outcome: passed
    notes: 'Exact #194 stack produced matching receipts on Python 3.12.14 and 3.13.5. Vault recovery plus stacked
      Drive capture passed 38 tests per interpreter on #193.'
    observed_at: '2026-12-08T20:31:37Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Combined artifacts built and wheel installed with --no-index. Version, public v0 validation and agent verification,
      build-projections help, and `python -I scripts/garden_brief_demo.py --require-installed --prove-relocation`
      passed. Installed and source receipts matched.
    observed_at: '2026-12-08T20:31:37Z'
  - command: git diff --check 625f7ab...df08e08 && python -m compileall -q src scripts tests
    outcome: passed
    notes: Combined functional tree checked. Hosted release-preparation passed, hosted Test jobs were still running
      or queued.
    observed_at: '2026-12-08T20:31:37Z'
  environment_limitations:
  - 'Live Drive/OAuth, the approved private pilot, provider isolation, and wider #37 consumers remain open. The local
    capture checks observable moves and uses scoped selection during reorganization. #88 and #91 remain deferred under
    the existing roadmap. No real Drive activity was used.'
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

Verify the local migration workflow end to end and check saved projections against current authorized bytes after relocation.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #195](https://github.com/egohygiene/mindgarden/pull/195) and the [checkpoint guide](docs/dependency-builds.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #37 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #195](https://github.com/egohygiene/mindgarden/pull/195) on `fix/37-check-relocated-projection-bundles` has functional revision `df08e08`.

## Completed and material changes

Build verification reuses the exact managed bundle verifier. The current approved plan and scope precede any historical read. Exact inventory and artifact content survive a move and renewed authority; tampered, missing or extra bytes fail read-only verification. The stacked Drive, vault and agent checkpoints preserve selected evidence during folder changes and physical rebind.

## Validation and review evidence

The combined functional tree passed 38 focused cases on each Python, all 11 web tests, a Studio PDF with eight exact synthetic citations and a clean installed-wheel relocation rehearsal. The earlier #191 tree passed 83 scope, query-store and compaction compatibility cases per Python. Local results and hosted checks are recorded separately.

## Blockers, risks, unknowns, and deferred work

Live Drive/OAuth, the approved private pilot, provider isolation, and wider #37 consumers remain open. The local capture checks observable moves and uses scoped selection during reorganization. #88 and #91 remain deferred under the existing roadmap. No real Drive activity was used.

## Next dependency-ready work

Review drafts #189 through #195 in order. Reproduce the synthetic local proofs from the #195 head while folder organization continues. When a private pilot is ready, select a small set of stable provider IDs and record its specific approval before live capture.

## Parallel changes and reconciliation

The draft review order is #189 → #190 → #191 → #192 → #193 → #194 → #195. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. The merged baseline passed both Linux and macOS jobs. Drafts #189 through #191 passed both Linux jobs each and their release-preparation checks. GitHub canceled five of the six hosted macOS jobs before setup due to runner capacity. #190 passed macOS Python 3.13. [Main Test run](https://github.com/egohygiene/mindgarden/actions/runs/48140796234)
