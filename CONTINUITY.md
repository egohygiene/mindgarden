---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T23:01:48Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Preserve local portal recovery when writing or syncing its final ownership receipt is interrupted.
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
work:
  objective: Preserve local portal recovery when writing or syncing its final ownership receipt is interrupted.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#18
    url: https://github.com/egohygiene/mindgarden/issues/18
  next:
    kind: action
    id: review-bounded-18-checkpoint
    description: 'Review #199 then #200. Once the Studio exact chat citation draft is stacked, rerun the local portal,
      storage, CLI, and browser checks together.'
    readiness: ready
    references:
    - docs/portal-composition.md
    - https://github.com/egohygiene/mindgarden/pull/200
    depends_on: []
state:
  base:
    ref: refs/heads/fix/45-check-vault-file-types
    revision: e4996c387bd70c26cc745c5e656013a6919572ef
    verified_at: '2026-12-08T23:01:48Z'
  candidate:
    branch: fix/18-retry-portal-receipt
    revision: 9faf9fa58e9cd9ac92a8df8369ee4d04261bc4ca
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#200
      url: https://github.com/egohygiene/mindgarden/pull/200
  live:
    status: verified
    observed_at: '2026-12-08T23:01:48Z'
    default_branch_revision: a3de1cd3fb0a40578426f5e6a0763b2b4c87f301
    issue_state: open
    pull_request_state: draft
    notes: "PRs #196\u2013#198 merged in order with verified trees at a3de1cd. Current draft review order is #199\
      \ \u2192 #200."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T23:01:48Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_portal.PortalTests.test_receipt_sync_failure_leaves_complete_site_and_allows_same_cli_plan
      tests.test_portal.PortalTests.test_changed_source_while_staging_never_commits_receipt tests.test_portal.PortalTests.test_late_receipt_creation_verifies_identical_bytes_and_preserves_conflicts
      -q
    outcome: passed
    notes: 'Three on Python 3.12.14 in 23.134s. Two previous faults reproduced on old #198.'
    observed_at: '2026-12-08T23:01:48Z'
  - command: git diff --check e4996c3...HEAD
    outcome: passed
    notes: Candidate adds the local portal receipt change and synthetic evidence.
    observed_at: '2026-12-08T23:01:48Z'
  environment_limitations:
  - 'The supported path is local same-filesystem composition. Whole-portal promotion, Relay #40 adoption and the actual
    Empathy mount have their own acceptance. No hosted surface was changed.'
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

Preserve local portal recovery when writing or syncing its final ownership receipt is interrupted.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #200](https://github.com/egohygiene/mindgarden/pull/200) and the [checkpoint guide](docs/portal-composition.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #18 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `a3de1cd` after the ordered merge of #196 through #198. Each merge tree matched its reviewed draft head. [Draft #200](https://github.com/egohygiene/mindgarden/pull/200) on `fix/18-retry-portal-receipt` has functional revision `9faf9fa`.

## Completed and material changes

The compositor stages and syncs its final receipt, rechecks the current reviewed input and composed output, then installs the complete bytes without replacing a competing file. A failure preserves the complete garden and leaves the prior reviewed digest usable for an unchanged retry.

## Validation and review evidence

Three focused regressions passed locally. An interrupted receipt sync and source mutation during staging both reproduced spurious final receipts on the prior implementation. Separate fixtures verify identical and conflicting receipt races. The wider suites were running when this draft was opened.

## Blockers, risks, unknowns, and deferred work

The supported path is local same-filesystem composition. Whole-portal promotion, Relay #40 adoption and the actual Empathy mount have their own acceptance. No hosted surface was changed.

## Next dependency-ready work

Review #199 then #200. Once the Studio exact chat citation draft is stacked, rerun the local portal, storage, CLI, and browser checks together.

## Parallel changes and reconciliation

The draft review order is #199 → #200. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. All checks on #196 and #197 passed. On #198 both Linux jobs, macOS Python 3.12, and release preparation passed. GitHub canceled macOS Python 3.13 before setup due to runner capacity. All three merged trees matched their reviewed heads. [Main Test workflow](https://github.com/egohygiene/mindgarden/actions/runs/48181780279)
