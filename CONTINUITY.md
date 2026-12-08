---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:24:48Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Discard resident Studio views when local authorization expires or changes.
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
  objective: Discard resident Studio views when local authorization expires or changes.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#31
    url: https://github.com/egohygiene/mindgarden/issues/31
  next:
    kind: action
    id: review-studio-scope-revocation
    description: Review the compiled browser regression and continue any host policy proofs once their owner contracts
      are ready.
    readiness: ready
    references:
    - docs/mindgarden-studio.md
    depends_on: []
state:
  base:
    revision: 92075377fb165cf0a702ccb9160d2c74d1446cc3
    ref: refs/heads/fix/165-booklet-selection
    verified_at: '2026-12-06T17:24:48Z'
  candidate:
    branch: fix/31-studio-scope-revocation
    revision: 286cff927a458567da127babc9efa811cd99e768
    pull_request:
      provider: github
      id: egohygiene/mindgarden#183
      url: https://github.com/egohygiene/mindgarden/pull/183
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:24:48Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180 \u2192 #181 \u2192 #182 \u2192 #183. Main includes #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:24:48Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_local_web tests.test_studio_model_routes -q
    outcome: passed
    notes: 19 cases passed.
    observed_at: '2026-12-06T17:24:48Z'
  - command: npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: 11 web tests passed and the production build succeeded.
    observed_at: '2026-12-06T17:24:48Z'
  - command: python scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: All three real-browser revocation, scope-change and expiry cases passed. Main baseline wrote the cached context
      after the scope file changed.
    observed_at: '2026-12-06T17:24:48Z'
  environment_limitations:
  - Broader host policy and cross-organization declassification remain open. Files and clipboard copies already saved
    remain under operator control.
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

Discard resident Studio views when local authorization expires or changes.

## Resume protocol

Refresh GitHub before acting. Review [Draft #183](https://github.com/egohygiene/mindgarden/pull/183) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #31, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #183 on `fix/31-studio-scope-revocation` has functional revision `286cff9`.

## Completed and material changes

Revalidate Studio authority without returning source metadata. Clear resident views and caches after it changes, and recheck click-time clipboard and context downloads.

## Validation and review evidence

Chromium reproduced the stale download at the old head. The fixed build removed revoked citations and blocked changed-scope downloads and expired clipboard writes. Nineteen Python and eleven web tests passed.

## Blockers, risks, unknowns, and deferred work

Broader host policy and cross-organization declassification remain open. Files and clipboard copies already saved remain under operator control.

## Next dependency-ready work

Review the compiled browser regression and continue any host policy proofs once their owner contracts are ready.

## Parallel changes and reconciliation

Review the stack in order #179 → #180 → #181 → #182 → #183. The combined checkout for this checkpoint is `fix/31-studio-scope-revocation`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
