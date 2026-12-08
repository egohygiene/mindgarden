---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T20:27:33Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reopen an exact reviewed citation from the versioned agent entry point after physical garden and vault
    relocation.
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
  objective: Reopen an exact reviewed citation from the versioned agent entry point after physical garden and vault
    relocation.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#162
    url: https://github.com/egohygiene/mindgarden/issues/162
  next:
    kind: action
    id: review-bounded-162-checkpoint
    description: 'Review #189 through #194 in order. Continue with read-only verification of a copied local projection
      bundle and reconfirm the combined synthetic workflow.'
    readiness: ready
    references:
    - docs/garden-brief.md
    - https://github.com/egohygiene/mindgarden/pull/194
    depends_on: []
state:
  base:
    ref: refs/heads/fix/45-portable-vault-rebind-verification
    revision: e5ecfd538f4ca41e3979846471653d8dc9788d35
    verified_at: '2026-12-08T20:27:33Z'
  candidate:
    branch: fix/162-migration-safe-agent-entrypoint
    revision: e970cf5c0c05cb57fb39bc623992c65cf80d39c4
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#194
      url: https://github.com/egohygiene/mindgarden/pull/194
  live:
    status: verified
    observed_at: '2026-12-08T20:27:33Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190 \u2192 #191 \u2192\
      \ #192 \u2192 #193 \u2192 #194."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T20:27:33Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_garden_brief tests.test_research tests.test_v1_retrieval
      -q
    outcome: passed
    notes: 19 tests on Python 3.12.14 in 72.226s and 19 on Python 3.13.5 in 92.052s before stacking.
    observed_at: '2026-12-08T20:27:33Z'
  - command: python -S scripts/garden_brief_demo.py --workspace <owned-synthetic-directory> --require-source --prove-relocation
    outcome: passed
    notes: Both interpreters produced identical results. The original two-step research result SHA-256 is 5a7616a96aded18a90be02e7b31aea68cb40249ed6fe34b782539a8662c69e0d.
    observed_at: '2026-12-08T20:27:33Z'
  environment_limitations:
  - This composes the present deterministic local interfaces. The approved private first sweep, configured Codex and
    governed provider isolation remain separate evidence. The same proof needs no model or network access.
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

Reopen an exact reviewed citation from the versioned agent entry point after physical garden and vault relocation.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #194](https://github.com/egohygiene/mindgarden/pull/194) and the [checkpoint guide](docs/garden-brief.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #162 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #194](https://github.com/egohygiene/mindgarden/pull/194) on `fix/162-migration-safe-agent-entrypoint` has functional revision `e970cf5`.

## Completed and material changes

The optional fictional brief proof emits an owner-only research request. The same context and evidence result survives moving both roots. Direct search finds the same reviewed reference. A changed represented garden denies the old session and stale request until separately renewed.

## Validation and review evidence

Python 3.12.14 and 3.13.5 each passed 19 brief, research and retrieval tests and the exact fictional rehearsal. Both receipts matched. Calling research directly on the saved request produced the same result digest.

## Blockers, risks, unknowns, and deferred work

This composes the present deterministic local interfaces. The approved private first sweep, configured Codex and governed provider isolation remain separate evidence. The same proof needs no model or network access.

## Next dependency-ready work

Review #189 through #194 in order. Continue with read-only verification of a copied local projection bundle and reconfirm the combined synthetic workflow.

## Parallel changes and reconciliation

The draft review order is #189 → #190 → #191 → #192 → #193 → #194. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. The merged baseline passed both Linux and macOS jobs. Drafts #189 through #191 passed both Linux jobs each and their release-preparation checks. GitHub canceled five of the six hosted macOS jobs before setup due to runner capacity. #190 passed macOS Python 3.13. [Main Test run](https://github.com/egohygiene/mindgarden/actions/runs/48140796234)
