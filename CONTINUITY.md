---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T23:05:10Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Open the precise authorized excerpt from a Studio chat citation and qualify the combined offline follow-through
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
work:
  objective: Open the precise authorized excerpt from a Studio chat citation and qualify the combined offline follow-through
    batch.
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
    id: review-bounded-164-checkpoint
    description: 'Review drafts #199, #200 and #201 in order. Reproduce the fictional chat citation from the combined
      branch before selecting any real session or provider. Keep the live provider and consumer rollout separate.'
    readiness: ready
    references:
    - docs/studio-assistant-pilot.md
    - https://github.com/egohygiene/mindgarden/pull/201
    depends_on: []
state:
  base:
    ref: refs/heads/fix/18-retry-portal-receipt
    revision: 998a30d7378163b98276964b2004975df58b61ce
    verified_at: '2026-12-08T23:05:10Z'
  candidate:
    branch: fix/164-open-reviewed-chat-citations
    revision: 5213e799713fd307c68d3851f36cd21f21a91baf
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#201
      url: https://github.com/egohygiene/mindgarden/pull/201
  live:
    status: verified
    observed_at: '2026-12-08T23:05:10Z'
    default_branch_revision: a3de1cd3fb0a40578426f5e6a0763b2b4c87f301
    issue_state: open
    pull_request_state: draft
    notes: "PRs #196\u2013#198 merged in order with verified trees at a3de1cd. Current draft review order is #199\
      \ \u2192 #200 \u2192 #201."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T23:05:10Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_local_vault tests.test_vault_recovery tests.test_portal
      tests.test_studio_private_booklet tests.test_release_journey -q
    outcome: passed
    notes: 41 per interpreter on combined 5213e79. Python 3.12.14 ran in 131.505s and python3.13 in 124.042s.
    observed_at: '2026-12-08T23:05:10Z'
  - command: PYTHONPATH=src python -m unittest tests.test_studio_assistant tests.test_local_web -q
    outcome: passed
    notes: 21 tests on 3.12.14 in 224.977s and 21 with 3.13.5 in 217.686s on the exact Studio patch.
    observed_at: '2026-12-08T23:05:10Z'
  - command: PYTHONPATH=src python scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium --axe <axe-core>
    outcome: passed
    notes: 1440 and 390 px. Exact second citation, stale case with no source request, and inherited full synthetic
      assistant proof. Ordinary Studio and scope replays also passed.
    observed_at: '2026-12-08T23:05:10Z'
  - command: npm --prefix web run build && npm --prefix web test && PYTHONPATH=src python3.13 scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: Production build, 12 web tests and scoped synthetic PDF with eight citations. The inherited garden-cover.webp
      build warning remains.
    observed_at: '2026-12-08T23:05:10Z'
  - command: PYTHONPATH=src python -m unittest tests.test_local_vault tests.test_vault_recovery tests.test_vault_migration
      tests.test_storage_adapters tests.test_mixed_vault_workflow -q
    outcome: passed
    notes: 41 per interpreter on the vault patch. Python 3.12.14 in 99.866s and python3.13 in 102.835s.
    observed_at: '2026-12-08T23:05:10Z'
  - command: PYTHONPATH=src python -m unittest tests.test_portal tests.test_site tests.test_publication_conformance
      -q
    outcome: passed
    notes: 36 per interpreter on the portal patch. Python 3.12.14 in 206.282s and python3.13 in 198.332s. Portal golden
      matched both.
    observed_at: '2026-12-08T23:05:10Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>
    outcome: passed
    notes: Installed with --no-index. Version, v0 validation and verification, packaged vault/portal imports and Studio
      assets passed.
    observed_at: '2026-12-08T23:05:10Z'
  environment_limitations:
  - 'Live provider and approved private pilot evidence remain open. Broader #45 storage and the hosted consumer/Relay
    portions of #18 remain open. The work used synthetic files. No Drive, private archives, release or hosted surface
    was changed.'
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

Open the precise authorized excerpt from a Studio chat citation and qualify the combined offline follow-through batch.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #201](https://github.com/egohygiene/mindgarden/pull/201) and the [checkpoint guide](docs/studio-assistant-pilot.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #164 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `a3de1cd` after the ordered merge of #196 through #198. Each merge tree matched its reviewed draft head. [Draft #201](https://github.com/egohygiene/mindgarden/pull/201) on `fix/164-open-reviewed-chat-citations` has functional revision `5213e79`.

## Completed and material changes

Studio carries the exact note revision and citation into its reader, opens only the matching excerpt, and verifies the authorizing note and source checksum before rendering. The stack also includes non-regular vault file rejection and no-replace portal receipt recovery.

## Validation and review evidence

The exact combined tree passed 41 tests per supported Python, 12 web tests, compilation, the synthetic Drive-to-PDF rehearsal and a clean wheel install. The identical Studio patch passed desktop and mobile Chromium with axe, including the second of two citations and stale rejection before an excerpt request.

## Blockers, risks, unknowns, and deferred work

Live provider and approved private pilot evidence remain open. Broader #45 storage and the hosted consumer/Relay portions of #18 remain open. The work used synthetic files. No Drive, private archives, release or hosted surface was changed.

## Next dependency-ready work

Review drafts #199, #200 and #201 in order. Reproduce the fictional chat citation from the combined branch before selecting any real session or provider. Keep the live provider and consumer rollout separate.

## Parallel changes and reconciliation

The draft review order is #199 → #200 → #201. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. All checks on #196 and #197 passed. On #198 both Linux jobs, macOS Python 3.12, and release preparation passed. GitHub canceled macOS Python 3.13 before setup due to runner capacity. All three merged trees matched their reviewed heads. [Main Test workflow](https://github.com/egohygiene/mindgarden/actions/runs/48181780279)
