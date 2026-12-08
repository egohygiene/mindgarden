---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T18:10:33Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reconcile authorized projection outputs independently when other inputs are unavailable.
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
work:
  objective: Reconcile authorized projection outputs independently when other inputs are unavailable.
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
    description: 'Review the authorized-sibling reconciliation and the privacy assertions in draft #186.'
    readiness: ready
    references:
    - docs/dependency-builds.md
    - https://github.com/egohygiene/mindgarden/pull/186
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 9da996cff1c91348d600b74d3ad8bd6ada0508d2
    verified_at: '2026-12-08T18:10:33Z'
  candidate:
    branch: fix/37-projection-reconciliation-checkpoint
    revision: 343073ab4e3be64a3d6dd85f7f4e92c35dfffcf8
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#186
      url: https://github.com/egohygiene/mindgarden/pull/186
  live:
    status: verified
    observed_at: '2026-12-08T18:10:33Z'
    default_branch_revision: 9da996cff1c91348d600b74d3ad8bd6ada0508d2
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #179\u2013#185 are merged. Current draft review order is #186."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T18:10:33Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_context_dependencies tests.test_dependency_builds tests.test_selected_builds
      tests.test_output_scope -q
    outcome: passed
    notes: 23 passed per interpreter on 3.12.14 and 3.13.5. Baseline 9da996c fails the new reconciliation regression
      with BUILD_INPUT.
    observed_at: '2026-12-08T18:10:33Z'
  environment_limitations:
  - Broader observation and consumer integration, Mindcap work-history capture and the approved private pilot remain
    open.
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

Reconcile authorized projection outputs independently when other inputs are unavailable.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #186](https://github.com/egohygiene/mindgarden/pull/186) and the [checkpoint guide](docs/dependency-builds.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #37 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `9da996c`. [Draft #186](https://github.com/egohygiene/mindgarden/pull/186) on `fix/37-projection-reconciliation-checkpoint` has functional revision `343073a`.

## Completed and material changes

Read-only dependency reconciliation reports authorized context packs even when another pack loses a required record. Omitted outputs leave no identifiers, prior fingerprints or counts in the report.

## Validation and review evidence

The synthetic CLI regression failed at main and passed after the change. The focused suite passed 23 cases each on Python 3.12 and 3.13.

## Blockers, risks, unknowns, and deferred work

Broader observation and consumer integration, Mindcap work-history capture and the approved private pilot remain open.

## Next dependency-ready work

Review the authorized-sibling reconciliation and the privacy assertions in draft #186.

## Parallel changes and reconciliation

The draft review order is #186. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements.
