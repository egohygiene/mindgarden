---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T18:14:43Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Resume routing cleanup after an interrupted reviewed private move.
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
  objective: Resume routing cleanup after an interrupted reviewed private move.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#14
    url: https://github.com/egohygiene/mindgarden/issues/14
  next:
    kind: action
    id: review-bounded-14-checkpoint
    description: 'Review drafts #186, #187 and #188 in order. Use the combined branch to rerun the scoped tests before
      deciding whether to merge.'
    readiness: ready
    references:
    - docs/private-routing.md
    - https://github.com/egohygiene/mindgarden/pull/188
    depends_on: []
state:
  base:
    ref: refs/heads/fix/35-document-ingestion-checkpoint
    revision: 4f00562775f711d7c156666720076e058a34b148
    verified_at: '2026-12-08T18:14:43Z'
  candidate:
    branch: fix/14-routing-recovery-checkpoint
    revision: e0814820dcc35102dcaab986fb54395053962cea
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#188
      url: https://github.com/egohygiene/mindgarden/pull/188
  live:
    status: verified
    observed_at: '2026-12-08T18:14:43Z'
    default_branch_revision: 9da996cff1c91348d600b74d3ad8bd6ada0508d2
    issue_state: open
    pull_request_state: draft
    notes: "Prior PRs #179\u2013#185 are merged. Current draft review order is #186 \u2192 #187 \u2192 #188."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T18:14:43Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_routing tests.test_routing_dispositions tests.test_routing_lifecycle
      tests.test_routing_transfers tests.test_routing_incoming tests.test_reference_repairs -q
    outcome: passed
    notes: 45 routing and reference cases passed on each Python interpreter. The baseline fails the interrupted cleanup
      scenario.
    observed_at: '2026-12-08T18:14:43Z'
  - command: PYTHONPATH=src python -m unittest tests.test_routing tests.test_routing_dispositions tests.test_routing_lifecycle
      tests.test_routing_transfers tests.test_routing_incoming tests.test_reference_repairs tests.test_documents tests.test_pdf_process_lifecycle
      tests.test_source_adapters tests.test_v1_contracts tests.test_context_dependencies tests.test_dependency_builds
      tests.test_selected_builds tests.test_output_scope tests.test_release_journey -q
    outcome: passed
    notes: Combined published functional commit e081482. Python 3.12.14 passed 99 tests in 136.014s. Python 3.13.5
      passed 99 tests in 130.552s.
    observed_at: '2026-12-08T18:14:43Z'
  - command: python -S scripts/document_demo.py --workspace <workspace> --tool-directory /usr/bin --require-source
      --report <report> && cmp <report> docs/evidence/privacy-pdf-native.json
    outcome: passed
    notes: Poppler 25.03.0 reproduced all six synthetic PDF states on the combined checkout. Receipt SHA-256 1bec9762e16aff1a8fc09dfc49c36083df9d29c275d2275c37e2189594df3ae0.
    observed_at: '2026-12-08T18:14:43Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Clean --no-index wheel install passed version, v0 validate/verify and the route, document and build-projections
      help commands.
    observed_at: '2026-12-08T18:14:43Z'
  - command: python -m compileall -q src tests && git diff --check 9da996c...HEAD
    outcome: passed
    notes: Scope lint found one inherited unused import in test_documents.py. The E7/E9/F check with existing E701/E702
      and F401 findings excluded passed.
    observed_at: '2026-12-08T18:14:43Z'
  environment_limitations:
  - Public and policy-changing transfers still require the scope and architecture contracts. The recovery proof covers
    the existing local single-writer workflow. Older partial journals without a cleanup checkpoint require verifiable
    originals or a verified backup restore.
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

Resume routing cleanup after an interrupted reviewed private move.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #188](https://github.com/egohygiene/mindgarden/pull/188) and the [checkpoint guide](docs/private-routing.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #14 with synthetic fixtures and preserve the existing authority model.

## State snapshot

The last merged stack ends at `9da996c`. [Draft #188](https://github.com/egohygiene/mindgarden/pull/188) on `fix/14-routing-recovery-checkpoint` has functional revision `e081482`.

## Completed and material changes

Routing recovery persists a checksum-bound cleanup checkpoint after verifying each canonical tree. It can resume deletion of obsolete staging or backup bytes while retaining damaged originals still needed for rollback.

## Validation and review evidence

The process interruption reproduced the recovery failure at main. The fixed two-owner move retained exact canonical fingerprints, rejected changed trees and unsafe paths, resumed cleanup and replayed as a no-op. The combined checkout passed 99 tests each on Python 3.12 and 3.13, the exact Poppler receipt and a clean v0 wheel smoke check.

## Blockers, risks, unknowns, and deferred work

Public and policy-changing transfers still require the scope and architecture contracts. The recovery proof covers the existing local single-writer workflow. Older partial journals without a cleanup checkpoint require verifiable originals or a verified backup restore.

## Next dependency-ready work

Review drafts #186, #187 and #188 in order. Use the combined branch to rerun the scoped tests before deciding whether to merge.

## Parallel changes and reconciliation

The draft review order is #186 → #187 → #188. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements.
