---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T19:26:02Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Apply the exact compaction proof deadline through the final report and verified bundle checks.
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
  objective: Apply the exact compaction proof deadline through the final report and verified bundle checks.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#46
    url: https://github.com/egohygiene/mindgarden/issues/46
  next:
    kind: action
    id: review-bounded-46-checkpoint
    description: 'Review the exact deadline and preserved-original checks in draft #189.'
    readiness: ready
    references:
    - docs/compaction-retention.md
    - https://github.com/egohygiene/mindgarden/pull/189
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    verified_at: '2026-12-08T19:26:02Z'
  candidate:
    branch: fix/46-compaction-retention-checkpoint
    revision: b9b17f67532ccea19f8498813a207b99b6bf96d1
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#189
      url: https://github.com/egohygiene/mindgarden/pull/189
  live:
    status: verified
    observed_at: '2026-12-08T19:26:02Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T19:26:02Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_source_compaction tests.test_compaction tests.test_compaction_refresh
      tests.test_output_scope -q
    outcome: passed
    notes: 37 tests passed each on Python 3.12.14 and 3.13.5, with two exact-boundary red-before regressions.
    observed_at: '2026-12-08T19:26:02Z'
  - command: python -S scripts/compaction_demo.py --require-source --workspace <workspace> --report <receipt>
    outcome: passed
    notes: Eight checks passed and both interpreters matched receipt SHA-256 ae8739421f5c7c92f65c8df813537f851f819ebd620ca657d0e2a0c02da356db.
      Original vault verified.
    observed_at: '2026-12-08T19:26:02Z'
  environment_limitations:
  - The approved private pilot, broader quality measures and separate retention operations remain open.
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

Apply the exact compaction proof deadline through the final report and verified bundle checks.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #189](https://github.com/egohygiene/mindgarden/pull/189) and the [checkpoint guide](docs/compaction-retention.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #46 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #189](https://github.com/egohygiene/mindgarden/pull/189) on `fix/46-compaction-retention-checkpoint` has functional revision `b9b17f6`.

## Completed and material changes

Compaction preview, apply and saved-bundle checks enforce the model-context proof deadline as well as the query session. Reaching the exact deadline gives an explicit failure and keeps saved files and immutable originals available.

## Validation and review evidence

Two controlled clock regressions failed on the prior tree. The fixed checkpoint passed 37 tests per supported Python. The offline eight-check proof rebuilt identically, and an older verified proof retained its exact hashes and modification times.

## Blockers, risks, unknowns, and deferred work

The approved private pilot, broader quality measures and separate retention operations remain open.

## Next dependency-ready work

Review the exact deadline and preserved-original checks in draft #189.

## Parallel changes and reconciliation

The draft review order is #189. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Prior drafts #186 through #188 merged in order. GitHub canceled the last draft’s macOS Python 3.12 job before any steps ran because no runner was available. The other hosted Test jobs and both local interpreter suites passed. [Prior Test run](https://github.com/egohygiene/mindgarden/actions/runs/48127905791)
