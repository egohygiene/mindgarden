---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:26:03Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Replay scoped Studio chat end to end with the offline adapter.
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
  objective: Replay scoped Studio chat end to end with the offline adapter.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#164
    url: https://github.com/egohygiene/mindgarden/issues/164
  next:
    kind: action
    id: review-offline-studio-assistant
    description: Review the offline browser trace and use the same turn criteria when qualifying Codex with approved fictional
      disclosure.
    readiness: ready
    references:
    - docs/studio-assistant-pilot.md
    depends_on: []
state:
  base:
    revision: e9367f7aa483e10710667013585ca219059dceab
    ref: refs/heads/fix/31-studio-scope-revocation
    verified_at: '2026-12-06T17:26:03Z'
  candidate:
    branch: test/164-offline-studio-chat
    revision: ad12247eb8d61580ec3e798c068a61083d11c2ae
    pull_request:
      provider: github
      id: egohygiene/mindgarden#184
      url: https://github.com/egohygiene/mindgarden/pull/184
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:26:03Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180 \u2192 #181 \u2192 #182 \u2192 #183 \u2192 #184. Main includes\
      \ #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:26:03Z'
  reviewed_by: codex
  evidence:
  - command: npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: Production build and 10 UI cases passed on the isolated checkpoint.
    observed_at: '2026-12-06T17:26:03Z'
  - command: python scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: Isolated run at both widths included graph, cancel, resume, evidence, provider failure and context fallback.
    observed_at: '2026-12-06T17:26:03Z'
  environment_limitations:
  - 'Native live Codex authorization and provider behavior under #163 and owner-selected source capture under #87 remain
    open.'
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

Replay scoped Studio chat end to end with the offline adapter.

## Resume protocol

Refresh GitHub before acting. Review [Draft #184](https://github.com/egohygiene/mindgarden/pull/184) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #164, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #184 on `test/164-offline-studio-chat` has functional revision `ad12247`.

## Completed and material changes

Exercise Studio's graph focus, canceled and resumed fictional turns, opposing dates, exact evidence reopen, denied response shapes and deterministic fallback in Chromium.

## Validation and review evidence

The isolated Chromium replay passed at 1440 and 390 pixels. It kept unreviewed content out of preview metadata and reopened a cited excerpt with the exact digest. The same harness retains the fictional booklet review.

## Blockers, risks, unknowns, and deferred work

Native live Codex authorization and provider behavior under #163 and owner-selected source capture under #87 remain open.

## Next dependency-ready work

Review the offline browser trace and use the same turn criteria when qualifying Codex with approved fictional disclosure.

## Parallel changes and reconciliation

Review the stack in order #179 → #180 → #181 → #182 → #183 → #184. The combined checkout for this checkpoint is `test/164-offline-studio-chat`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
