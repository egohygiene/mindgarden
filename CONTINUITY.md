---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:23:05Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Verify ADR evidence ownership and qualify the local Decisions preview.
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
work:
  objective: Verify ADR evidence ownership and qualify the local Decisions preview.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#43
    url: https://github.com/egohygiene/mindgarden/issues/43
  next:
    kind: action
    id: review-decisions-preview-and-owner-boundary
    description: Review the owner-boundary fix and send the documented presentation findings through the shared Observatory
      and Relay review process.
    readiness: ready
    references:
    - docs/adr-projections.md
    depends_on: []
state:
  base:
    revision: ccccb8682daf675ff2673b12174994825d46fca9
    ref: refs/heads/test/162-fictional-brief-review
    verified_at: '2026-12-06T17:23:05Z'
  candidate:
    branch: test/43-44-decisions-projections
    revision: 21d05d6014e8cafa1d0579810b3d7fab621e7e97
    pull_request:
      provider: github
      id: egohygiene/mindgarden#181
      url: https://github.com/egohygiene/mindgarden/pull/181
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:23:05Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180 \u2192 #181. Main includes #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:23:05Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_portal
      -q
    outcome: passed
    notes: 26 cases on each Python interpreter. New mismatch regression fails twice at baseline.
    observed_at: '2026-12-06T17:23:05Z'
  - command: python scripts/verify_decision_relationships.py --owner-sources "$DECISIONS_OWNER_SOURCES" --require-source
      | cmp - tests/fixtures/decisions/owner-proof.json
    outcome: passed
    notes: Owner golden rebuilt identically on 3.12 and 3.13.
    observed_at: '2026-12-06T17:23:05Z'
  - command: python scripts/check_decisions_preview_browser.py --owner-sources "$DECISIONS_OWNER_SOURCES" --chromium /usr/bin/chromium
      --axe-script "$DECISIONS_AXE_SCRIPT"
    outcome: limited
    notes: Keyboard, exact links, route siblings, static rendering and widths passed. Exit 1 recorded shared renderer
      provenance labels and three landmark violations.
    observed_at: '2026-12-06T17:23:05Z'
  environment_limitations:
  - Hosted Decisions composition, manual accessibility, two shared provenance display gaps, and the full narrative and
    private relationship contracts remain open.
  - Hosted workflow results are verified separately.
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

Verify ADR evidence ownership and qualify the local Decisions preview.

## Resume protocol

Refresh GitHub before acting. Review [Draft #181](https://github.com/egohygiene/mindgarden/pull/181) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #43, #44, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #181 on `test/43-44-decisions-projections` has functional revision `21d05d6`.

## Completed and material changes

Verify owner repository identity before emitting GitHub evidence and qualify the pinned shared Decisions preview.

## Validation and review evidence

On Python 3.12 and 3.13 all 26 focused tests passed and the owner proof rebuilt identically. The local pinned view built 22 identical files and exposed reproducible shared renderer findings.

## Blockers, risks, unknowns, and deferred work

Hosted Decisions composition, manual accessibility, two shared provenance display gaps, and the full narrative and private relationship contracts remain open.

## Next dependency-ready work

Review the owner-boundary fix and send the documented presentation findings through the shared Observatory and Relay review process.

## Parallel changes and reconciliation

Review the stack in order #179 → #180 → #181. The combined checkout for this checkpoint is `test/43-44-decisions-projections`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
