---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T21:06:51Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Make private bookmark cleanup review bind the exact comparison catalog and prior receipt consumed by the
    planner and apply recheck.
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
  objective: Make private bookmark cleanup review bind the exact comparison catalog and prior receipt consumed by
    the planner and apply recheck.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#48
    url: https://github.com/egohygiene/mindgarden/issues/48
  next:
    kind: action
    id: review-bounded-48-checkpoint
    description: 'Review #196 and proceed with exact pinned ADR route verification on its child draft. Keep the native
      bookmark pilot and Akashic handoff separate from this local checkpoint.'
    readiness: ready
    references:
    - docs/bookmark-cleanup.md
    - https://github.com/egohygiene/mindgarden/pull/196
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 9fb269c2a50c4bc16ac1f1299824354b81ad967e
    verified_at: '2026-12-08T21:06:51Z'
  candidate:
    branch: fix/48-pin-bookmark-review-inputs
    revision: 741efc770b68890dc7a188a970da40c523c8fc6b
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#196
      url: https://github.com/egohygiene/mindgarden/pull/196
  live:
    status: verified
    observed_at: '2026-12-08T21:06:51Z'
    default_branch_revision: 9fb269c2a50c4bc16ac1f1299824354b81ad967e
    issue_state: open
    pull_request_state: draft
    notes: "PRs #189\u2013#195 merged in order with verified trees at 9fb269c. Current draft review order is #196."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T21:06:51Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_bookmarks tests.test_captured_bookmarks -q
    outcome: passed
    notes: 16 cases in 12.793s on Python 3.12.14. Equivalent run on Python 3.13.5 passed 16 in 12.942s.
    observed_at: '2026-12-08T21:06:51Z'
  - command: PYTHONPATH=src python -m unittest tests.test_captured_source -q
    outcome: passed
    notes: Six cases in 1.976s on Python 3.12.14 and six with python3.13 in 1.946s.
    observed_at: '2026-12-08T21:06:51Z'
  - command: git diff --check 9fb269c...HEAD && git diff --exit-code d5bfbad HEAD
    outcome: passed
    notes: The rebased functional tree is identical to the qualified tree.
    observed_at: '2026-12-08T21:06:51Z'
  environment_limitations:
  - Native Chrome import, recurring private adoption and separate approved Akashic publication remain open. The checks
    exercised no personal profile, Drive, or publication.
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

Make private bookmark cleanup review bind the exact comparison catalog and prior receipt consumed by the planner and apply recheck.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #196](https://github.com/egohygiene/mindgarden/pull/196) and the [checkpoint guide](docs/bookmark-cleanup.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #48 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `9fb269c` after the ordered merge of #189 through #195. Each merge tree matched its reviewed draft head. [Draft #196](https://github.com/egohygiene/mindgarden/pull/196) on `fix/48-pin-bookmark-review-inputs` has functional revision `741efc7`.

## Completed and material changes

The planner now hashes the same bounded bytes that it parses for each review input. The CLI rejects a catalog or prior receipt replaced between reads. The existing private review and publication boundaries remain in effect.

## Validation and review evidence

Both regressions reproduced an unexpected successful apply on the old engine. Python 3.12.14 and 3.13.5 each passed 16 bookmark and six captured-source tests. The rebased draft tree matched the tested tree.

## Blockers, risks, unknowns, and deferred work

Native Chrome import, recurring private adoption and separate approved Akashic publication remain open. The checks exercised no personal profile, Drive, or publication.

## Next dependency-ready work

Review #196 and proceed with exact pinned ADR route verification on its child draft. Keep the native bookmark pilot and Akashic handoff separate from this local checkpoint.

## Parallel changes and reconciliation

The draft review order is #196. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Main verification and all seven merge receipts were checked against GitHub. No code-check failure was observed at merge. GitHub canceled five macOS jobs on #189–#191 and one on #195 before assigning runners. Linux checks for #192 (3.12), #194 (3.12), and #195 (3.13) were in progress at merge. #193 completed all checks. [Merged main workflow](https://github.com/egohygiene/mindgarden/actions/runs/48161151679)
