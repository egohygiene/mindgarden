---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T19:26:45Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Require exact approval of the previous checkpoint before refreshing a Drive collection.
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
work:
  objective: Require exact approval of the previous checkpoint before refreshing a Drive collection.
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
    description: 'Review draft #190 after #189. Check the prior checkpoint substitution and reviewed-versus-pending
      evidence cases.'
    readiness: ready
    references:
    - docs/drive-capture.md
    - https://github.com/egohygiene/mindgarden/pull/190
    depends_on: []
state:
  base:
    ref: refs/heads/fix/46-compaction-retention-checkpoint
    revision: a6fd7a7ae379e4337ed9d0922733d1d500f28fae
    verified_at: '2026-12-08T19:26:45Z'
  candidate:
    branch: test/87-reviewed-refresh-journey
    revision: 8369241a959918644ffbfc7d3fdfa2ce110c27a3
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#190
      url: https://github.com/egohygiene/mindgarden/pull/190
  live:
    status: verified
    observed_at: '2026-12-08T19:26:45Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T19:26:45Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_drive_capture tests.test_drive_normalization tests.test_drive_review_refresh
      -q
    outcome: passed
    notes: 25 passed per interpreter on 3.12.14 and 3.13.5 after the final preview refinement.
    observed_at: '2026-12-08T19:26:45Z'
  - command: PYTHONPATH=src python scripts/drive_consultation_demo.py --workspace <ordinary> --require-source --check-golden
      && PYTHONPATH=src python scripts/mapped_drive_consultation_demo.py --workspace <mapped> --require-source --check-golden
    outcome: passed
    notes: Ordinary proof on Python 3.12.14 and mapped proof on 3.13.5 matched their committed goldens before the
      final preview validation refinement.
    observed_at: '2026-12-08T19:26:45Z'
  environment_limitations:
  - Live Drive OAuth and user-selected folders, native export semantics and the private consumer pilot remain open.
    Legacy partial refreshes without a prior digest can restart in a new output while retaining the old checkpoint
    and vault objects.
  - Hosted workflows run separately from local verification.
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

Require exact approval of the previous checkpoint before refreshing a Drive collection.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #190](https://github.com/egohygiene/mindgarden/pull/190) and the [checkpoint guide](docs/drive-capture.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #87 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #190](https://github.com/egohygiene/mindgarden/pull/190) on `test/87-reviewed-refresh-journey` has functional revision `8369241`.

## Completed and material changes

The Drive capture plan binds the explicitly selected previous checkpoint. Refresh validates the same bytes before provider access and on retry. Changed evidence remains pending while prior citations and unrelated approved notes stay intact.

## Validation and review evidence

The final targeted suite passed 25 cases on each Python interpreter. The ordinary and mapped synthetic Drive journey receipts matched the existing goldens before the final preview refinement.

## Blockers, risks, unknowns, and deferred work

Live Drive OAuth and user-selected folders, native export semantics and the private consumer pilot remain open. Legacy partial refreshes without a prior digest can restart in a new output while retaining the old checkpoint and vault objects.

## Next dependency-ready work

Review draft #190 after #189. Check the prior checkpoint substitution and reviewed-versus-pending evidence cases.

## Parallel changes and reconciliation

The draft review order is #189 → #190. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Prior drafts #186 through #188 merged in order. GitHub canceled the last draft’s macOS Python 3.12 job before any steps ran because no runner was available. The other hosted Test jobs and both local interpreter suites passed. [Prior Test run](https://github.com/egohygiene/mindgarden/actions/runs/48127905791)
