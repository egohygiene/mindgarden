---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T19:33:27Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Open a selected, reviewed monthly request in regular Studio and verify the offline Drive-to-PDF journey.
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
work:
  objective: Open a selected, reviewed monthly request in regular Studio and verify the offline Drive-to-PDF journey.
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
    description: 'Review drafts #189, #190 and #191 in that order. Start the combined branch with the synthetic mapped
      Drive rehearsal before selecting any real inputs.'
    readiness: ready
    references:
    - docs/mindgarden-studio.md
    - https://github.com/egohygiene/mindgarden/pull/191
    depends_on: []
state:
  base:
    ref: refs/heads/test/87-reviewed-refresh-journey
    revision: c165204bc95afb397a4e7236803fef569547d4d7
    verified_at: '2026-12-08T19:33:27Z'
  candidate:
    branch: feature/165-reviewed-local-booklet
    revision: 57e2d3c815007cc74fe1ab2611be3ad0ef32af97
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#191
      url: https://github.com/egohygiene/mindgarden/pull/191
  live:
    status: verified
    observed_at: '2026-12-08T19:33:27Z'
    default_branch_revision: 625f7aba38aa9b1164639d1ecd08d3302fca2b56
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #186\u2013#188 are merged. Current draft review order is #189 \u2192 #190 \u2192 #191."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T19:33:27Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_studio_private_booklet tests.test_visit_launch -q
    outcome: passed
    notes: 11 tests each on Python 3.12.14 and 3.13.5.
    observed_at: '2026-12-08T19:33:27Z'
  - command: PYTHONPATH=src python -m unittest tests.test_monthly_booklet tests.test_studio_assistant tests.test_studio_model_routes
      -q
    outcome: passed
    notes: 19 legacy tests on Python 3.12.14 in 178.980s.
    observed_at: '2026-12-08T19:33:27Z'
  - command: npm --prefix web run build && npm --prefix web test && python scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: Production Vite build and 11 web tests passed. The mapped Drive loopback CLI passed on Python 3.12.14 and
      3.13.5, returned USD 2259.76 and eight exact citations, rejected stale request download and preserved both captures.
      The inherited garden-cover.webp build warning remains.
    observed_at: '2026-12-08T19:33:27Z'
  - command: PYTHONPATH=src python scripts/check_studio_private_booklet_browser.py --chromium /usr/bin/chromium --axe
      <axe-core> --artifacts <synthetic-downloads>
    outcome: passed
    notes: One 1120x900 private browser workflow and zero axe violations on its audited view. Verified two downloads
      and stale request rejection. Legacy `check_studio_assistant_browser.py` also passed on 1440 and 390 with axe.
    observed_at: '2026-12-08T19:33:27Z'
  - command: PYTHONPATH=src python -m unittest tests.test_source_compaction tests.test_drive_capture tests.test_drive_normalization
      tests.test_drive_review_refresh tests.test_studio_private_booklet tests.test_visit_launch tests.test_monthly_booklet
      tests.test_release_journey -q
    outcome: passed
    notes: Combined functional 57e2d3c passed 58 tests in 183.263s on Python 3.12.14 and 58 in 178.107s on Python
      3.13.5.
    observed_at: '2026-12-08T19:33:27Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Installed via --no-index. Version, public v0 fixture validate/verify, and visit help for both booklet flags
      passed.
    observed_at: '2026-12-08T19:33:27Z'
  environment_limitations:
  - The ordinary flow uses one pre-reviewed full calendar month and a WinAnsi PDF. Corrected real inputs require a
    fresh request, scope when revisions change and a new review. Live Drive, real private pilot and provider-assisted
    authoring require separate qualification.
  - Hosted workflows run separately from local verification.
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

Open a selected, reviewed monthly request in regular Studio and verify the offline Drive-to-PDF journey.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #191](https://github.com/egohygiene/mindgarden/pull/191) and the [checkpoint guide](docs/mindgarden-studio.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #165 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `625f7ab`. [Draft #191](https://github.com/egohygiene/mindgarden/pull/191) on `feature/165-reviewed-local-booklet` has functional revision `57e2d3c`.

## Completed and material changes

A regular private Studio visit can preview and download a selected reviewed monthly booklet and exact evidence manifest with AI off. Scope and request changes invalidate download. Mocked Drive capture and refresh now feed the same entry point using an existing mapped fixture.

## Validation and review evidence

The combined checkout passed 58 focused cases per Python interpreter, 11 frontend tests, the private and fictional Chromium replays with axe, and a clean installed-wheel smoke. The mapped Drive rehearsal retained both original captures and exported a PDF with eight exact citations.

## Blockers, risks, unknowns, and deferred work

The ordinary flow uses one pre-reviewed full calendar month and a WinAnsi PDF. Corrected real inputs require a fresh request, scope when revisions change and a new review. Live Drive, real private pilot and provider-assisted authoring require separate qualification.

## Next dependency-ready work

Review drafts #189, #190 and #191 in that order. Start the combined branch with the synthetic mapped Drive rehearsal before selecting any real inputs.

## Parallel changes and reconciliation

The draft review order is #189 → #190 → #191. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Prior drafts #186 through #188 merged in order. GitHub canceled the last draft’s macOS Python 3.12 job before any steps ran because no runner was available. The other hosted Test jobs and both local interpreter suites passed. [Prior Test run](https://github.com/egohygiene/mindgarden/actions/runs/48127905791)
