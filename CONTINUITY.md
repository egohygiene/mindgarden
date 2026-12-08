---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T21:13:56Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Open exact reviewed ledger evidence from a private Studio booklet and verify the combined local checkpoint
    from the ordered merged baseline.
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
  objective: Open exact reviewed ledger evidence from a private Studio booklet and verify the combined local checkpoint
    from the ordered merged baseline.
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
    description: 'Review #196, #197, and #198 in order. For an offline verification of the combined branch, rebuild
      Studio and open a source excerpt in the private synthetic booklet. Keep live account and personal pilot input
      selection separate.'
    readiness: ready
    references:
    - docs/mindgarden-studio.md
    - https://github.com/egohygiene/mindgarden/pull/198
    depends_on: []
state:
  base:
    ref: refs/heads/fix/44-verify-pinned-adr-routes
    revision: aa3b486a93e4daaf64008e53d182e0d80a8fb237
    verified_at: '2026-12-08T21:13:56Z'
  candidate:
    branch: fix/165-verify-booklet-citations
    revision: 38fe6e0525eed77afc8e479c4a514c3ca0f33790
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#198
      url: https://github.com/egohygiene/mindgarden/pull/198
  live:
    status: verified
    observed_at: '2026-12-08T21:13:56Z'
    default_branch_revision: 9fb269c2a50c4bc16ac1f1299824354b81ad967e
    issue_state: open
    pull_request_state: draft
    notes: "PRs #189\u2013#195 merged in order with verified trees at 9fb269c. Current draft review order is #196\
      \ \u2192 #197 \u2192 #198."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T21:13:56Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_bookmarks tests.test_captured_bookmarks tests.test_captured_source
      tests.test_decisions tests.test_decision_relationships tests.test_portal tests.test_studio_private_booklet tests.test_visit_launch
      -q
    outcome: passed
    notes: 61 cases on Python 3.12.14 in 97.541s and 61 with python3.13 in 93.298s.
    observed_at: '2026-12-08T21:13:56Z'
  - command: PYTHONPATH=src python -m unittest tests.test_studio_private_booklet tests.test_visit_launch tests.test_monthly_booklet
      -q
    outcome: passed
    notes: 14 cases on the equivalent Studio patch in 65.347s on 3.12.14 and 62.110s on 3.13.5.
    observed_at: '2026-12-08T21:13:56Z'
  - command: npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: Production build and 11 web tests passed. The inherited garden-cover.webp runtime path warning remains.
    observed_at: '2026-12-08T21:13:56Z'
  - command: PYTHONPATH=src python scripts/check_studio_private_booklet_browser.py --chromium /usr/bin/chromium --axe
      <axe-core>
    outcome: passed
    notes: 1120 by 900 Chromium. Exact text, disclosure clearing, altered response rejection, downloads and stale
      request. Zero axe findings in the audited view.
    observed_at: '2026-12-08T21:13:56Z'
  - command: PYTHONPATH=src python3.13 scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: Synthetic Drive capture, exact excerpt, omitted provider metadata and reviewed PDF with eight exact citations.
      AI and Drive account were unused.
    observed_at: '2026-12-08T21:13:56Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Wheel installed with pip --no-index. Version, public v0 validation and agent verification, booklet visit
      help, packaged source route and compiled Studio bundle passed.
    observed_at: '2026-12-08T21:13:56Z'
  - command: PYTHONPATH=src python -m unittest tests.test_release_journey tests.test_drive_review_refresh tests.test_vault_recovery
      tests.test_dependency_builds tests.test_context_dependencies tests.test_garden_brief -q
    outcome: passed
    notes: 'Main 9fb269c, 40 tests in 91.866s on Python 3.12.14. The merged tree matched #195 byte for byte.'
    observed_at: '2026-12-08T21:13:56Z'
  environment_limitations:
  - The wider private pilot and live provider authoring remain open. Earlier editions and review authority retain
    their existing boundaries. No real Drive, profile, or financial data was used. The 33 open parent issues were
    left open.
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

Open exact reviewed ledger evidence from a private Studio booklet and verify the combined local checkpoint from the ordered merged baseline.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #198](https://github.com/egohygiene/mindgarden/pull/198) and the [checkpoint guide](docs/mindgarden-studio.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #165 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `9fb269c` after the ordered merge of #189 through #195. Each merge tree matched its reviewed draft head. [Draft #198](https://github.com/egohygiene/mindgarden/pull/198) on `fix/165-verify-booklet-citations` has functional revision `38fe6e0`.

## Completed and material changes

A private Studio booklet can reopen a selected citation under exact current source grants. The response leaves upstream capture metadata in the vault. The browser verifies the normalized row checksum and clears it on close or navigation. Stale or revoked requests fail before returning the excerpt. The same draft stack includes the bookmark snapshot and public ADR route fixes.

## Validation and review evidence

On the same combined functional tree as 38fe6e0, 61 focused cases passed per interpreter, the production web build and 11 tests passed, Chromium and axe passed, and the scoped mocked Drive booklet reopened its citation. A clean wheel installed offline and contained the updated Studio bundle. Merged main independently passed 40 focused tests on Python 3.12 and the synthetic Studio proof on Python 3.13.

## Blockers, risks, unknowns, and deferred work

The wider private pilot and live provider authoring remain open. Earlier editions and review authority retain their existing boundaries. No real Drive, profile, or financial data was used. The 33 open parent issues were left open.

## Next dependency-ready work

Review #196, #197, and #198 in order. For an offline verification of the combined branch, rebuild Studio and open a source excerpt in the private synthetic booklet. Keep live account and personal pilot input selection separate.

## Parallel changes and reconciliation

The draft review order is #196 → #197 → #198. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. Main verification and all seven merge receipts were checked against GitHub. No code-check failure was observed at merge. GitHub canceled five macOS jobs on #189–#191 and one on #195 before assigning runners. Linux checks for #192 (3.12), #194 (3.12), and #195 (3.13) were in progress at merge. #193 completed all checks. [Merged main workflow](https://github.com/egohygiene/mindgarden/actions/runs/48161151679)
