---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-08T23:01:10Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reject non-regular files in filesystem vault inventory and verified reads while retaining original objects.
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
  objective: Reject non-regular files in filesystem vault inventory and verified reads while retaining original objects.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#45
    url: https://github.com/egohygiene/mindgarden/issues/45
  next:
    kind: action
    id: review-bounded-45-checkpoint
    description: 'Review #199 first. Continue with the portal composition receipt checkpoint and run recovery plus
      browser checks on the combined branch.'
    readiness: ready
    references:
    - docs/source-vault.md
    - https://github.com/egohygiene/mindgarden/pull/199
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: a3de1cd3fb0a40578426f5e6a0763b2b4c87f301
    verified_at: '2026-12-08T23:01:10Z'
  candidate:
    branch: fix/45-check-vault-file-types
    revision: d8377455811e8ae59dfd4ef82fd6c25e1a0bcc23
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#199
      url: https://github.com/egohygiene/mindgarden/pull/199
  live:
    status: verified
    observed_at: '2026-12-08T23:01:10Z'
    default_branch_revision: a3de1cd3fb0a40578426f5e6a0763b2b4c87f301
    issue_state: open
    pull_request_state: draft
    notes: "PRs #196\u2013#198 merged in order with verified trees at a3de1cd. Current draft review order is #199."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-08T23:01:10Z'
  reviewed_by: codex
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_local_vault -q
    outcome: passed
    notes: Eight cases each with Python 3.12.14 and python3.13 (3.13.5). No skips on the local Linux host.
    observed_at: '2026-12-08T23:01:10Z'
  - command: git diff --exit-code 7c10f92 HEAD && git diff --check a3de1cd...HEAD
    outcome: passed
    notes: Candidate on the newly merged baseline matches the tested checkpoint exactly.
    observed_at: '2026-12-08T23:01:10Z'
  environment_limitations:
  - The local files and portable reference contract are covered. Remote and encrypted adapters, owner policy, and
    approved private pilot remain separate work. The broader local storage suite was running when this draft was opened.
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

Reject non-regular files in filesystem vault inventory and verified reads while retaining original objects.

## Resume protocol

Refresh live GitHub state before acting. Read [Draft #199](https://github.com/egohygiene/mindgarden/pull/199) and the [checkpoint guide](docs/source-vault.md).

## Current objective and success conditions

Exercise the supported local checkpoint for #45 with synthetic fixtures and preserve the existing authority model.

## State snapshot

Main is `a3de1cd` after the ordered merge of #196 through #198. Each merge tree matched its reviewed draft head. [Draft #199](https://github.com/egohygiene/mindgarden/pull/199) on `fix/45-check-vault-file-types` has functional revision `d837745`.

## Completed and material changes

Vault inventory now reports recognized object paths of the wrong file type as corrupted and unknown special entries as unsupported. Manifest and object reads use regular-file checks before and after opening to avoid a blocking read. Audit and export preserve the original bytes and unexpected entries.

## Validation and review evidence

Eight local vault tests passed per supported interpreter. The old engine returned a verified audit despite named pipes, lacked the nonblocking object open, and missed the replaced manifest descriptor. The replayed functional tree matches the tested patch exactly.

## Blockers, risks, unknowns, and deferred work

The local files and portable reference contract are covered. Remote and encrypted adapters, owner policy, and approved private pilot remain separate work. The broader local storage suite was running when this draft was opened.

## Next dependency-ready work

Review #199 first. Continue with the portal composition receipt checkpoint and run recovery plus browser checks on the combined branch.

## Parallel changes and reconciliation

The draft review order is #199. The individual checkpoints are independently scoped. The stack keeps the handoff and combined checkout reproducible.

## Privacy and redaction

Use synthetic fixtures and public contract inputs. Store real sources and credentials outside this public repository.

## Handoff update protocol

Record functional revisions, exact checks, remaining acceptance and the next action. Verify live GitHub state separately from the local proof.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains earlier evidence and acceptance requirements. All checks on #196 and #197 passed. On #198 both Linux jobs, macOS Python 3.12, and release preparation passed. GitHub canceled macOS Python 3.13 before setup due to runner capacity. All three merged trees matched their reviewed heads. [Main Test workflow](https://github.com/egohygiene/mindgarden/actions/runs/48181780279)
