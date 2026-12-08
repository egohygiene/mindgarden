---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T18:11:22Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Bind PDF classification and page evidence to the exact bytes sent to the local reader.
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
  objective: Bind PDF classification and page evidence to the exact bytes sent to the local reader.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#35
    url: https://github.com/egohygiene/mindgarden/issues/35
  next:
    kind: action
    id: review-bounded-35-checkpoint
    description: 'Review the captured-byte and page-span evidence in draft #187 after #186.'
    readiness: ready
    references:
    - docs/document-ingestion.md
    - https://github.com/egohygiene/mindgarden/pull/187
    depends_on: []
state:
  base:
    ref: refs/heads/fix/37-projection-reconciliation-checkpoint
    revision: fb98e9ae8620cac4283c4522f994c910034bfc79
    verified_at: '2026-12-08T18:11:22Z'
  candidate:
    branch: fix/35-document-ingestion-checkpoint
    revision: 1273a7c41b371a7e9937d08a133474b4b82ba688
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#187
      url: https://github.com/egohygiene/mindgarden/pull/187
  live:
    status: verified
    observed_at: '2026-12-08T18:11:22Z'
    default_branch_revision: 9da996cff1c91348d600b74d3ad8bd6ada0508d2
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #179\u2013#185 are merged. Current draft review order is #186 \u2192 #187."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T18:11:22Z'
  reviewed_by: codex
  evidence:
  - command: python -m unittest tests.test_documents tests.test_pdf_process_lifecycle tests.test_source_adapters tests.test_v1_contracts
      -q
    outcome: passed
    notes: 29 tests passed per interpreter on 3.12.14 and 3.13.5.
    observed_at: '2026-12-08T18:11:22Z'
  - command: python -m unittest tests.test_mixed_vault_workflow -q
    outcome: passed
    notes: One ordinary mixed source-vault recovery case passed.
    observed_at: '2026-12-08T18:11:22Z'
  - command: python -S scripts/document_demo.py --workspace <workspace> --tool-directory /usr/bin --require-source
      --report <report> && cmp <report> docs/evidence/privacy-pdf-native.json
    outcome: passed
    notes: Actual Poppler 25.03.0 and all six synthetic states produced the committed receipt byte for byte.
    observed_at: '2026-12-08T18:11:22Z'
  environment_limitations:
  - The positive confidential path depends on organization policy and verified encrypted storage, runtime and host
    assurance. OCR and additional formats remain separate adapters.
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

Bind PDF classification and page evidence to the exact bytes sent to the local reader.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #187](https://github.com/egohygiene/mindgarden/pull/187) and the [checkpoint guide](docs/document-ingestion.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #35 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `9da996c`. [Draft #187](https://github.com/egohygiene/mindgarden/pull/187) on `fix/35-document-ingestion-checkpoint` has functional revision `1273a7c`.

## Completed and material changes

The PDF adapter verifies the captured buffer before calling the reader. It rejects mismatched original identity, missing or unordered pages and unlocated text. Apply still rechecks the source before vault writes.

## Validation and review evidence

The replacement and malformed page cases reproduced on main. The corrected checkpoint passed 29 cases per Python interpreter and one mixed-vault workflow case. Poppler 25.03.0 reproduced the committed six-state receipt byte for byte.

## Blockers, risks, unknowns, and deferred work

The positive confidential path depends on organization policy and verified encrypted storage, runtime and host assurance. OCR and additional formats remain separate adapters.

## Next dependency-ready work

Review the captured-byte and page-span evidence in draft #187 after #186.

## Parallel changes and reconciliation

The draft review order is #186 → #187. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements.
