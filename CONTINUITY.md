---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T20:26:53Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Preserve authorization and exact captured source references through vault copy, rebind, and clean restore.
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
  objective: Preserve authorization and exact captured source references through vault copy, rebind, and clean restore.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#45
    url: https://github.com/egohygiene/mindgarden/issues/45
  next:
    kind: action
    id: review-bounded-45-checkpoint
    description: 'Review #189 through #193 in order. Continue with the fictional agent research rehearsal on the child
      branch and verify its exact citation after a local move.'
    readiness: ready
    references:
    - docs/source-vault.md
    - https://github.com/egohygiene/mindgarden/pull/193
    depends_on: []
state:
  base:
    ref: refs/heads/fix/87-safe-folder-migration-capture
    revision: ff8cd9f2f912d7adfdcc6fd8cde423f74aaf7025
    verified_at: '2026-12-08T20:26:53Z'
  candidate:
    branch: fix/45-portable-vault-rebind-verification
    revision: 86045bab1bd39ffe524138c356fb8e23bbeffd26
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#193
      url: https://github.com/egohygiene/mindgarden/pull/193
  live:
    status: verified
    observed_at: '2026-12-08T20:26:53Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190 \u2192 #191 \u2192\
      \ #192 \u2192 #193."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T20:26:53Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_vault_recovery tests.test_vault_migration tests.test_storage_adapters
      tests.test_drive_review_refresh tests.test_mixed_vault_workflow -q
    outcome: passed
    notes: Before rebase, 36 cases in 155.244s on Python 3.12.14 and 36 in 162.502s with python3.13. Stacked retest
      pending at this checkpoint.
    observed_at: '2026-12-08T20:26:53Z'
  - command: python -S scripts/mapped_drive_consultation_demo.py --workspace <synthetic-workspace> --require-source
      --check-golden
    outcome: passed
    notes: Exact synthetic golden across capture, normalization, authored review, retrieval and vault recovery.
    observed_at: '2026-12-08T20:26:53Z'
  environment_limitations:
  - Plain binding edits use the documented single-writer workflow. Remote/encrypted providers, organization policy
    and the real pilot remain separate. Both original vault bytes and the verified destination copy survive a rejected
    rebind.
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

Preserve authorization and exact captured source references through vault copy, rebind, and clean restore.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #193](https://github.com/egohygiene/mindgarden/pull/193) and the [checkpoint guide](docs/source-vault.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #45 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #193](https://github.com/egohygiene/mindgarden/pull/193) on `fix/45-portable-vault-rebind-verification` has functional revision `86045ba`.

## Completed and material changes

Filesystem relocation pins loaded bindings and represented garden revisions and rechecks them before replacing the configuration. Completed replays also verify the represented gardens and target. In the fictional recovery scenario the old session stays revoked and exact evidence, context and index match after clean restore.

## Validation and review evidence

Both Python 3.12.14 and 3.13.5 passed 36 focused cases before stacking. The cache-free rebuild regression passed with the final fixture. The mapped Drive rehearsal matched its committed golden with networking disabled.

## Blockers, risks, unknowns, and deferred work

Plain binding edits use the documented single-writer workflow. Remote/encrypted providers, organization policy and the real pilot remain separate. Both original vault bytes and the verified destination copy survive a rejected rebind.

## Next dependency-ready work

Review #189 through #193 in order. Continue with the fictional agent research rehearsal on the child branch and verify its exact citation after a local move.

## Parallel changes and reconciliation

The draft review order is #189 → #190 → #191 → #192 → #193. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. The merged baseline passed both Linux and macOS jobs. Drafts #189 through #191 passed both Linux jobs each and their release-preparation checks. GitHub canceled five of the six hosted macOS jobs before setup due to runner capacity. #190 passed macOS Python 3.13. [Main Test run](https://github.com/egohygiene/mindgarden/actions/runs/48140796234)
