---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:51:24+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Separate local readers for the fictional activity handoff
  includes: &id001
  - Verify file-based baseline and delta exchange through two separately invoked local readers.
  - Reject mismatched scopes, malformed event receipts, unreadable authority files and incomplete
    change chains before returning a digest.
  - Confirm that a foreign or missed cursor triggers a fresh authorized baseline and subsequent replay
    matches a clean build.
  excludes: &id002
  - 'Verified Mindcap #33 input contract, authenticated reader sessions, and selected-client handoff
    outside the fictional rehearsal.'
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/open-issue-coverage.md
  - docs/evaluations/activity-digest.md
work:
  objective: Separate local readers for the fictional activity handoff
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#216
    url: https://github.com/egohygiene/mindgarden/issues/216
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #243. After the verified Mindcap work-history bundle is available, bind capture
      lineage and source lookup to the existing real session authority. Qualify the selected authenticated
      consumers with that contract.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/243
    - https://github.com/egohygiene/mindgarden/issues/216
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/evaluations/activity-digest.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    verified_at: '2026-12-28T04:51:24+00:00'
  candidate:
    branch: feature/216-activity-consumer-proof
    revision: 5bbcd617d00680b7e07fb8c860cacdb4ed81e0ab
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#243
      url: https://github.com/egohygiene/mindgarden/pull/243
  live:
    status: verified
    observed_at: '2026-12-28T04:51:24+00:00'
    default_branch_revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    issue_state: open
    pull_request_state: draft
    notes: 'Ordered merges #240 through #242 are on main with skip CI. The rolling issue tracks owner
      and upstream checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:51:24+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q experiments.activity_digest.test_handoff experiments.activity_digest.test_model
      experiments.incremental_updates.test_model experiments.incremental_updates.test_compaction
    outcome: passed
    notes: 24 tests passed on Python 3.12.14 (4.087s) and 3.13.5 (3.589s).
    observed_at: '2026-12-28T04:51:24+00:00'
  - command: uvx --offline ruff check experiments/activity_digest && git diff --check
    outcome: passed
    notes: Scoped lint and diff checks passed.
    observed_at: '2026-12-28T04:51:24+00:00'
  environment_limitations: *id002
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only synthetic fixtures and public test metadata.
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

## Separate local readers for the fictional activity handoff

[Draft #243](https://github.com/egohygiene/mindgarden/pull/243) records the local checkpoint on [#216](https://github.com/egohygiene/mindgarden/issues/216). Review order is #243.

- Verify file-based baseline and delta exchange through two separately invoked local readers.
- Reject mismatched scopes, malformed event receipts, unreadable authority files and incomplete change chains before returning a digest.
- Confirm that a foreign or missed cursor triggers a fresh authorized baseline and subsequent replay matches a clean build.

## Resume

Review #243. After the verified Mindcap work-history bundle is available, bind capture lineage and source lookup to the existing real session authority. Qualify the selected authenticated consumers with that contract.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
