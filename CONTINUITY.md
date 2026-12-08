---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T23:31:36Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reload an updated reviewed booklet request in the same private Studio visit and qualify the combined offline
    batch.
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
  - docs/local-federation.md
work:
  objective: Reload an updated reviewed booklet request in the same private Studio visit and qualify the combined
    offline batch.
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
    id: review-bounded-165-checkpoint
    description: 'Review drafts #202, #203 and #204 in order. Review the fictional Studio reload before authoring
      a new real request. Keep private pilot and provider qualification separate.'
    readiness: ready
    references:
    - docs/mindgarden-studio.md
    - https://github.com/egohygiene/mindgarden/pull/204
    depends_on: []
state:
  base:
    ref: refs/heads/fix/31-bind-discovery-manifest
    revision: 4b09ea7e550962ade54b98d7c3757b14c4ca7c59
    verified_at: '2026-12-08T23:31:36Z'
  candidate:
    branch: fix/165-reload-reviewed-booklet
    revision: 07cd11d767ca9398a2c85c7310ac9388091782a7
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#204
      url: https://github.com/egohygiene/mindgarden/pull/204
  live:
    status: verified
    observed_at: '2026-12-08T23:31:36Z'
    default_branch_revision: 24f90711166bea828680851febf33f4afcea7d24
    issue_state: open
    pull_request_state: draft
    notes: "PRs #199\u2013#201 merged in order with verified trees at 24f9071. Current draft review order is #202\
      \ \u2192 #203 \u2192 #204."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T23:31:36Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_routing tests.test_local_federation tests.test_studio_private_booklet
      tests.test_release_journey -q
    outcome: passed
    notes: 30 on Python 3.12.14 in 102.989s and 30 with python3.13 in 99.659s on combined 07cd11d.
    observed_at: '2026-12-08T23:31:36Z'
  - command: PYTHONPATH=src python -m unittest tests.test_studio_private_booklet tests.test_visit_launch tests.test_monthly_booklet
      -q
    outcome: passed
    notes: 16 per interpreter on the equivalent final Studio patch. Python 3.12.14 in 90.973s and python3.13 in 86.910s.
      Before the final gate, the late revocation test reproduced an unauthorized successful response.
    observed_at: '2026-12-08T23:31:36Z'
  - command: PYTHONPATH=src python scripts/check_studio_private_booklet_browser.py --chromium /usr/bin/chromium --axe
      <axe-core>
    outcome: passed
    notes: 1120 by 900. Existing downloaded edition preserved, stale access refused, reload unconfirmed, revised PDF
      and manifest verified, axe passed.
    observed_at: '2026-12-08T23:31:36Z'
  - command: npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: Production Vite build and 12 web tests passed. Existing garden-cover.webp runtime warning remains.
    observed_at: '2026-12-08T23:31:36Z'
  - command: PYTHONPATH=src python3.13 scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: Combined synthetic Drive capture and Studio PDF with eight exact citations. No live Drive or provider calls.
    observed_at: '2026-12-08T23:31:36Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Wheel installed with --no-index. Public v0 validation and verification plus the packaged reload route and
      Studio bundle passed.
    observed_at: '2026-12-08T23:31:36Z'
  - command: git diff --check 24f9071...HEAD && python -m compileall -q src scripts tests
    outcome: passed
    notes: Combined functional tree checked before the documentation-only handoff.
    observed_at: '2026-12-08T23:31:36Z'
  environment_limitations:
  - Live Drive, live Codex and user-selected private financial data remain separate. Changed garden or session scope
    still requires ordinary refreshed authority. No remote provider, release or hosted surface was changed.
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

Reload an updated reviewed booklet request in the same private Studio visit and qualify the combined offline batch.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #204](https://github.com/egohygiene/mindgarden/pull/204) and the [checkpoint guide](docs/mindgarden-studio.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #165 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `24f9071` after the ordered merge of #199 through #201. Each merge tree matched its reviewed draft head. [Draft #204](https://github.com/egohygiene/mindgarden/pull/204) on `fix/165-reload-reviewed-booklet` has functional revision `07cd11d`.

## Completed and material changes

The private Studio booklet can reload only the original launch path and verifies the candidate against current exact grants. A new selection resets confirmation and approval. Failed refresh preserves the prior owner selection. The stack also fixes partial routing lock cleanup and keeps discovery on one authorized manifest snapshot.

## Validation and review evidence

The exact combined source passed 30 tests on each Python, 12 web tests, compilation, an offline synthetic booklet with eight citations, and a clean wheel install. The equivalent Studio patch passed 16 focused tests per interpreter and Chromium with axe. Earlier routing and discovery checkpoints passed 37 and 42 tests per interpreter.

## Blockers, risks, unknowns, and deferred work

Live Drive, live Codex and user-selected private financial data remain separate. Changed garden or session scope still requires ordinary refreshed authority. No remote provider, release or hosted surface was changed.

## Next dependency-ready work

Review drafts #202, #203 and #204 in order. Review the fictional Studio reload before authoring a new real request. Keep private pilot and provider qualification separate.

## Parallel changes and reconciliation

The draft review order is #202 → #203 → #204. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. All three merged trees matched their reviewed heads. Both macOS checks and release preparation passed on each draft. Linux jobs were still running at merge, with no failure observed. [Main Test workflow](https://github.com/egohygiene/mindgarden/actions/runs/48186135834)
