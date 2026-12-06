---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:24:38Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Review the fictional monthly booklet and prove its corrected edition.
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
  objective: Review the fictional monthly booklet and prove its corrected edition.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#165
    url: https://github.com/egohygiene/mindgarden/issues/165
  next:
    kind: action
    id: review-fictional-booklet-editions
    description: Review the original and corrected sample PDFs, manifests and selection UI.
    readiness: ready
    references:
    - docs/studio-assistant-pilot.md
    depends_on: []
state:
  base:
    revision: 3bb06cce94404bff5d26439bb659c365fcf4ccc1
    ref: refs/heads/test/43-44-decisions-projections
    verified_at: '2026-12-06T17:24:38Z'
  candidate:
    branch: fix/165-booklet-selection
    revision: 9f7b9a085fe6630fd7a27b88dbf339b0371839fc
    pull_request:
      provider: github
      id: egohygiene/mindgarden#182
      url: https://github.com/egohygiene/mindgarden/pull/182
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:24:38Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180 \u2192 #181 \u2192 #182. Main includes #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:24:38Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_studio_assistant.StudioAssistantTests.test_booklet_correction_requires_new_review_and_keeps_prior_downloads
      tests.test_visit_launch -q
    outcome: passed
    notes: 6 HTTP and launcher checks. The correction invalidates previous PDF and manifest approval and preserves the
      saved copy.
    observed_at: '2026-12-06T17:24:38Z'
  - command: npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: Production build and 10 web tests passed.
    observed_at: '2026-12-06T17:24:38Z'
  - command: python scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium --artifacts <local-artifacts-directory>
    outcome: passed
    notes: Original and corrected downloads passed on Chromium at 1440 and 390 pixels. Independent PDF extraction checked
      the totals and exact source locators.
    observed_at: '2026-12-06T17:24:38Z'
  environment_limitations:
  - Owner-selected private inputs and broader account and calendar configuration remain outside the shipped fictional
    fixture.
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

Review the fictional monthly booklet and prove its corrected edition.

## Resume protocol

Refresh GitHub before acting. Review [Draft #182](https://github.com/egohygiene/mindgarden/pull/182) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #165, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #182 on `fix/165-booklet-selection` has functional revision `9f7b9a0`.

## Completed and material changes

Show the fictional booklet's reviewed period, timezone and account choices. A simulated source revision expires prior approval and produces a distinct corrected edition.

## Validation and review evidence

Six focused HTTP checks and ten web tests passed. Chromium at both widths and independent PDF extraction verified both reviewed editions, exact evidence and separate USD and EUR totals.

## Blockers, risks, unknowns, and deferred work

Owner-selected private inputs and broader account and calendar configuration remain outside the shipped fictional fixture.

## Next dependency-ready work

Review the original and corrected sample PDFs, manifests and selection UI.

## Parallel changes and reconciliation

Review the stack in order #179 → #180 → #181 → #182. The combined checkout for this checkpoint is `fix/165-booklet-selection`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
