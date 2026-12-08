---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T21:10:25Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Keep typed public decision projections tied to actual pinned GitHub routes and exact represented revisions.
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
  objective: Keep typed public decision projections tied to actual pinned GitHub routes and exact represented revisions.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#44
    url: https://github.com/egohygiene/mindgarden/issues/44
  next:
    kind: action
    id: review-bounded-44-checkpoint
    description: 'Review #196 and #197 in order. Verify the private Studio booklet citation checkpoint on its child
      draft before selecting any real source.'
    readiness: ready
    references:
    - docs/adr-projections.md
    - https://github.com/egohygiene/mindgarden/pull/197
    depends_on: []
state:
  base:
    ref: refs/heads/fix/48-pin-bookmark-review-inputs
    revision: 2d6f89600a7412abf430d91e3605b0f1fe36e9a0
    verified_at: '2026-12-08T21:10:25Z'
  candidate:
    branch: fix/44-verify-pinned-adr-routes
    revision: b1e7d3bee41259e0791acbc6d282b09afbb76e11
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#197
      url: https://github.com/egohygiene/mindgarden/pull/197
  live:
    status: verified
    observed_at: '2026-12-08T21:10:25Z'
    default_branch_revision: 9fb269c2a50c4bc16ac1f1299824354b81ad967e
    issue_state: open
    pull_request_state: draft
    notes: "PRs #189\u2013#195 merged in order with verified trees at 9fb269c. Current draft review order is #196\
      \ \u2192 #197."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T21:10:25Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_portal
      -q
    outcome: passed
    notes: 28 tests on Python 3.12.14 in 51.349s and 28 with python3.13 in 48.913s on the equivalent ADR patch. The
      rebase preserved all three changed files exactly.
    observed_at: '2026-12-08T21:10:25Z'
  - command: cmp <cli-relationship-projection> tests/fixtures/decisions/expected-relationships.json
    outcome: passed
    notes: The CLI projection compared byte for byte on both interpreters.
    observed_at: '2026-12-08T21:10:25Z'
  - command: git diff --check 2d6f896...HEAD
    outcome: passed
    notes: 'Docs, decision route verification, and its synthetic tests are the only functional difference from #196.'
    observed_at: '2026-12-08T21:10:25Z'
  environment_limitations:
  - The exact pinned Relay and Observatory source inputs were unavailable for the native owner proof. Broader actual
    consumer and private/inherited projection acceptance remain open. ADR statuses and publication are separate.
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

Keep typed public decision projections tied to actual pinned GitHub routes and exact represented revisions.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #197](https://github.com/egohygiene/mindgarden/pull/197) and the [checkpoint guide](docs/adr-projections.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #44 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `9fb269c` after the ordered merge of #189 through #195. Each merge tree matched its reviewed draft head. [Draft #197](https://github.com/egohygiene/mindgarden/pull/197) on `fix/44-verify-pinned-adr-routes` has functional revision `b1e7d3b`.

## Completed and material changes

The decision projector now verifies the route operation and revision in their GitHub positions. A canonical decision must use its pinned blob. It rejects mutable routes with misleading nested revisions and paths normalized across segments, while preserving normal quoted filenames and line anchors.

## Validation and review evidence

Eight synthetic routes reproduced the false pin on the previous version. The exact decision and portal suites passed 28 cases per interpreter and the original relationship golden stayed byte-identical.

## Blockers, risks, unknowns, and deferred work

The exact pinned Relay and Observatory source inputs were unavailable for the native owner proof. Broader actual consumer and private/inherited projection acceptance remain open. ADR statuses and publication are separate.

## Next dependency-ready work

Review #196 and #197 in order. Verify the private Studio booklet citation checkpoint on its child draft before selecting any real source.

## Parallel changes and reconciliation

The draft review order is #196 → #197. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Main verification and all seven merge receipts were checked against GitHub. No code-check failure was observed at merge. GitHub canceled five macOS jobs on #189–#191 and one on #195 before assigning runners. Linux checks for #192 (3.12), #194 (3.12), and #195 (3.13) were in progress at merge. #193 completed all checks. [Merged main workflow](https://github.com/egohygiene/mindgarden/actions/runs/48161151679)
