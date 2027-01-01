---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2027-01-01T05:31:09+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Read scoped GitHub activity from verified Mindcap packages
  includes: &id001
  - Ingest the fictional owner-produced chain through the private v1 source adapter and vault.
  - Bind issue and pull request observations to exact granted evidence and independent reader cursors.
  - Verify replay, partial coverage, transfer sizes, denied grants and revocation before output.
  excludes: &id002
  - Real archives, credentials or GitHub calls from Mindgarden.
  - 'Private downstream qualification, production identity and final adoption by the clients under
    #51.'
  - The owner profile remains under review in egohygiene/mindcap#33.
  - 'All older private, voluntary, host-specific, integration and release gates stay with #213.'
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
  - tests/fixtures/captured-source/README.md
  - src/mindgarden/domain/source_access.py
work:
  objective: Read scoped GitHub activity from verified Mindcap packages
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#216
    url: https://github.com/egohygiene/mindgarden/issues/216
  next:
    kind: action
    id: review-activity-replay
    readiness: ready
    description: 'Review the owner profile and reader together. Reopen every citation after a permissions
      change on a separately authorized private host. Qualify both clients before closing #216.'
    references:
    - https://github.com/egohygiene/mindgarden/issues/216
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/51
    - https://github.com/egohygiene/mindcap/pull/50
    - docs/evaluations/activity-digest.md
    - tests/fixtures/captured-source/README.md
    - src/mindgarden/domain/source_access.py
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: f753be65637006d16b48a7aa367e940b25f0f988
    verified_at: '2027-01-01T05:31:09+00:00'
  candidate:
    branch: codex/216-verified-activity
    revision: 7c35f9aeb58475e34c59828b3237d244d852d2ee
    pull_request: null
    handoff_state: in-progress
  live:
    status: verified
    observed_at: '2027-01-01T05:31:09+00:00'
    default_branch_revision: f753be65637006d16b48a7aa367e940b25f0f988
    issue_state: open
    pull_request_state: not-applicable
    notes: 'Before opening the reader PR, #248 is merged. Issues #205, #208 and #211 are closed with
      remaining work in #213. Mindcap #50 is a draft with passing CI.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2027-01-01T05:31:09+00:00'
  reviewed_by: Codex
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -v tests.test_activity_bundles experiments.activity_digest.test_model
      experiments.activity_digest.test_handoff experiments.incremental_updates.test_model experiments.incremental_updates.test_compaction
      tests.test_source_adapters tests.test_captured_bookmarks tests.test_source_compaction tests.test_scoped_retrieval
    outcome: passed
    notes: 78 tests passed on Python 3.12 and 3.13. The broader run included source adapters, captured
      bookmarks, compaction and scoped retrieval.
    observed_at: '2027-01-01T05:31:09+00:00'
  - command: PYTHONPATH=src python -B -m unittest -v tests.test_activity_bundles experiments.activity_digest.test_model
      experiments.activity_digest.test_handoff experiments.incremental_updates.test_model experiments.incremental_updates.test_compaction
    outcome: passed
    notes: 30 tests on each version passed again with the final producer pin ed66c80. Three byte-identical
      ZIPs were reproduced with the installed Mindcap wheel. Clean replay matched the two reader process
      paths. The tiny baseline is 3,429 bytes, two events are 5,673 and the no-op is 1,245.
    observed_at: '2027-01-01T05:31:09+00:00'
  - command: ruff check tests/test_activity_bundles.py experiments/activity_digest/bundles.py experiments/activity_digest/model.py
      experiments/activity_digest/handoff.py
    outcome: passed
    notes: All changed Python files passed. The provider and its dependencies remain outside Mindgarden.
    observed_at: '2027-01-01T05:31:09+00:00'
  - command: git diff --check origin/main
    outcome: passed
    notes: Branch changes passed whitespace checks.
    observed_at: '2027-01-01T05:31:09+00:00'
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

[Issue #216](https://github.com/egohygiene/mindgarden/issues/216) now has a [local reader and reproducible handoff](docs/evaluations/activity-digest.md#read-a-verified-mindcap-chain) against [Mindcap #50](https://github.com/egohygiene/mindcap/pull/50).

- Ingest the fictional owner-produced chain through the private v1 source adapter and vault.
- Bind issue and pull request observations to exact granted evidence and independent reader cursors.
- Verify replay, partial coverage, transfer sizes, denied grants and revocation before output.

## Resume

Review the owner profile and reader together. Reopen every citation after a permissions change on a separately authorized private host. Qualify both clients before closing #216.

The [closeout checklist](https://github.com/egohygiene/mindgarden/issues/213) and [coverage ledger](docs/open-issue-coverage.md) preserve the earlier gates.
