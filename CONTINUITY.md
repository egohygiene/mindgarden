---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:21:07Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Prepare the fictional garden brief for exact human review.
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
work:
  objective: Prepare the fictional garden brief for exact human review.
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
    id: review-fictional-garden-brief
    description: Review the exact fictional proposal and continue the local Studio browser acceptance checks.
    readiness: ready
    references:
    - docs/garden-brief.md
    depends_on: []
state:
  base:
    revision: 7e1f279b4b863872cfaae7f1a0ce6680bd7d4e1d
    ref: refs/heads/test/48-bookmark-incremental-replay
    verified_at: '2026-12-06T17:21:07Z'
  candidate:
    branch: test/162-fictional-brief-review
    revision: 79dfda9ca638222d1de30d1cf4f29b04b98471c1
    pull_request:
      provider: github
      id: egohygiene/mindgarden#180
      url: https://github.com/egohygiene/mindgarden/pull/180
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:21:07Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180. Main includes #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:21:07Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_garden_brief -q
    outcome: passed
    notes: '4 focused cases passed after stacking on #179. Includes exact references and denied, changed and revoked authority.'
    observed_at: '2026-12-06T17:21:07Z'
  - command: python scripts/garden_brief_demo.py --workspace <fresh-workspace>
    outcome: passed
    notes: Two clean workspaces and a reuse matched byte for byte. The view preserves the existing unapproved candidate
      and approved projections.
    observed_at: '2026-12-06T17:21:07Z'
  environment_limitations:
  - 'The candidate is unreviewed. Applying it still requires explicit human review. The separate optional graph format
    under #91 remains deferred.'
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

Prepare the fictional garden brief for exact human review.

## Resume protocol

Refresh GitHub before acting. Review [Draft #180](https://github.com/egohygiene/mindgarden/pull/180) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #162, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #180 on `test/162-fictional-brief-review` has functional revision `79dfda9`.

## Completed and material changes

Build an owner-only packet for the existing fictional proposal. The proof reopens all three exact evidence slices and two reviewed target references without applying the candidate or changing the approved projections.

## Validation and review evidence

Four focused garden-brief tests passed after stacking. The author rehearsal matched two independent workspaces and a repeat of the same workspace, including the review packet digest.

## Blockers, risks, unknowns, and deferred work

The candidate is unreviewed. Applying it still requires explicit human review. The separate optional graph format under #91 remains deferred.

## Next dependency-ready work

Review the exact fictional proposal and continue the local Studio browser acceptance checks.

## Parallel changes and reconciliation

Review the stack in order #179 → #180. The combined checkout for this checkpoint is `test/162-fictional-brief-review`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
