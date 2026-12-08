---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T20:23:43Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Keep explicitly reviewed Drive capture safe during whole-folder renames, moves and partial reorganizations.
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
work:
  objective: Keep explicitly reviewed Drive capture safe during whole-folder renames, moves and partial reorganizations.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#87
    url: https://github.com/egohygiene/mindgarden/issues/87
  next:
    kind: action
    id: review-bounded-87-checkpoint
    description: 'Review #189 through #192 in order. Continue with the filesystem relocation binding checkpoint on
      a child of #192 and rerun the composed offline workflow on the combined branch.'
    readiness: ready
    references:
    - docs/drive-normalization.md
    - https://github.com/egohygiene/mindgarden/pull/192
    depends_on: []
state:
  base:
    ref: refs/heads/feature/165-reviewed-local-booklet
    revision: c512ab8da122056748f47c7f93dabc03422f1dfb
    verified_at: '2026-12-08T20:23:43Z'
  candidate:
    branch: fix/87-safe-folder-migration-capture
    revision: f31c8afe9dd0332db6b0487021a1b39d92da67eb
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#192
      url: https://github.com/egohygiene/mindgarden/pull/192
  live:
    status: verified
    observed_at: '2026-12-08T20:23:43Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190 \u2192 #191 \u2192\
      \ #192."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T20:23:43Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_drive_capture tests.test_drive_credentials tests.test_drive_normalization
      tests.test_drive_review_refresh -q
    outcome: passed
    notes: 31 on Python 3.12.14 in 31.047s. Same 31 with python3.13 in 30.816s. No skips.
    observed_at: '2026-12-08T20:23:43Z'
  - command: git diff --check c512ab8...HEAD
    outcome: passed
    notes: Review branch contains code and the operator guide, with only synthetic fixture inputs.
    observed_at: '2026-12-08T20:23:43Z'
  environment_limitations:
  - The remote provider does not expose an atomic tree snapshot. Repeated checks fail on observed movements. Live
    Drive/OAuth, shared drives, and the selected private pilot require their own evidence. No real Drive calls were
    made.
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

Keep explicitly reviewed Drive capture safe during whole-folder renames, moves and partial reorganizations.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #192](https://github.com/egohygiene/mindgarden/pull/192) and the [checkpoint guide](docs/drive-normalization.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #87 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #192](https://github.com/egohygiene/mindgarden/pull/192) on `fix/87-safe-folder-migration-capture` has functional revision `f31c8af`.

## Completed and material changes

Capture checks the observed route from a reviewed root to a nested file during traversal and around each read. Stable root IDs survive a move. Departed subtrees do not broaden the capture, and exact prior citations remain usable. The operator guide records when to preserve the earlier selection and review a new one.

## Validation and review evidence

The same 31 focused tests passed on Python 3.12.14 and 3.13.5. Three race cases demonstrated the previous out-of-tree media read on the published base. The request-ceiling regression proves no media fetch once added metadata checks exhaust its declared request budget.

## Blockers, risks, unknowns, and deferred work

The remote provider does not expose an atomic tree snapshot. Repeated checks fail on observed movements. Live Drive/OAuth, shared drives, and the selected private pilot require their own evidence. No real Drive calls were made.

## Next dependency-ready work

Review #189 through #192 in order. Continue with the filesystem relocation binding checkpoint on a child of #192 and rerun the composed offline workflow on the combined branch.

## Parallel changes and reconciliation

The draft review order is #189 → #190 → #191 → #192. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. The merged baseline passed both Linux and macOS jobs. Drafts #189 through #191 passed both Linux jobs each and their release-preparation checks. GitHub canceled five of the six hosted macOS jobs before setup due to runner capacity. #190 passed macOS Python 3.13. [Main Test run](https://github.com/egohygiene/mindgarden/actions/runs/48140796234)
