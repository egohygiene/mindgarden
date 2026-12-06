---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:19:01Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Prove the reviewed private bookmark repeat-capture handoff.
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
  objective: Prove the reviewed private bookmark repeat-capture handoff.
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
    id: review-private-bookmark-handoff
    description: Review the pinned private handoff proof and continue the independent Studio and public rendering checks.
    readiness: ready
    references:
    - docs/bookmark-pilot.md
    - docs/evidence/bookmark-incremental-replay.json
    depends_on: []
state:
  base:
    revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    ref: refs/heads/main
    verified_at: '2026-12-06T17:19:01Z'
  candidate:
    branch: test/48-bookmark-incremental-replay
    revision: 05929b9843ec61b64364e26dda308137ce57d1b2
    pull_request:
      provider: github
      id: egohygiene/mindgarden#179
      url: https://github.com/egohygiene/mindgarden/pull/179
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:19:01Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: 'Offline closeout draft stack #179. Main includes #178.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:19:01Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_bookmarks tests.test_captured_bookmarks tests.test_captured_source
      -v
    outcome: passed
    notes: 20 tests on each of Python 3.12.14 and 3.13.5.
    observed_at: '2026-12-06T17:19:01Z'
  - command: python experiments/capture_handoff/incremental_replay.py --mindcap-checkout <pinned-Mindcap> --akashic-checkout
      <pinned-Akashic> | cmp - docs/evidence/bookmark-incremental-replay.json
    outcome: passed
    notes: Pinned revisions and exact owner-specific test commands are in the bookmark pilot guide. Receipt matches.
    observed_at: '2026-12-06T17:19:01Z'
  environment_limitations:
  - Chromium 151 disables native import under its managed policy. Native browser import, private recurring queue adoption,
    and approved public Akashic intake remain open.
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

Prove the reviewed private bookmark repeat-capture handoff.

## Resume protocol

Refresh GitHub before acting. Review [Draft #179](https://github.com/egohygiene/mindgarden/pull/179) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #48, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #179 on `test/48-bookmark-incremental-replay` has functional revision `05929b9`.

## Completed and material changes

Verified two synthetic Chrome snapshots, their separately bound Mindcap delta, stale approval rejection, and exact reviewed Netscape HTML re-import through the pinned Akashic parser and freshness reducer.

## Validation and review evidence

Twenty focused Mindgarden tests passed per supported Python. Pinned Mindcap passed 36 tests and pinned Akashic passed 18 tests. The offline receipt replay was byte-identical.

## Blockers, risks, unknowns, and deferred work

Chromium 151 disables native import under its managed policy. Native browser import, private recurring queue adoption, and approved public Akashic intake remain open.

## Next dependency-ready work

Review the pinned private handoff proof and continue the independent Studio and public rendering checks.

## Parallel changes and reconciliation

Review the stack in order #179. The combined checkout for this checkpoint is `test/48-bookmark-incremental-replay`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
