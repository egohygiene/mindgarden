---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:29:59+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Owner-local focus and resumable work
  includes: &id001
  - Keep per-session focus independent of resumable work with an exact reviewed note and citation
    digest.
  - Atomically compare the expected work revision and commit the retry receipt in one owner-local
    SQLite transaction.
  - Reject changed evidence and revoked authority before releasing saved work. Permit safe detach
    when a former focus becomes unavailable.
  excludes: &id002
  - Selected external provider CAS and host/organization authorization contracts.
  - Cross-provider execution, retention automation and the private operator coordination pilot.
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
  - docs/work-state.md
  - docs/cli.md
work:
  objective: Owner-local focus and resumable work
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#239
    url: https://github.com/egohygiene/mindgarden/issues/239
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #240, then #241. Use the local state guide for the fictional focus and competing-writers
      checkpoint. Qualify the selected external provider with a supported host mapping and an approved
      private trial after the organization contracts are ready.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/241
    - https://github.com/egohygiene/mindgarden/issues/239
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/work-state.md
    - docs/cli.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    verified_at: '2026-12-28T04:29:59+00:00'
  candidate:
    branch: feature/239-local-work-coordination
    revision: 80909104a3afbb533d9488fd26bbde86030cee81
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#241
      url: https://github.com/egohygiene/mindgarden/pull/241
  live:
    status: verified
    observed_at: '2026-12-28T04:29:59+00:00'
    default_branch_revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    issue_state: open
    pull_request_state: draft
    notes: Local checks only. The rolling issue tracks owner and upstream checks.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:29:59+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -v tests.test_work_state
    outcome: passed
    notes: Final implementation at 8090910 passed all 5 tests on Python 3.12.14 (26.045s) and 3.13.5
      (25.342s).
    observed_at: '2026-12-28T04:29:59+00:00'
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_work_state tests.test_registry_acl
      tests.test_registry tests.test_local_federation tests.test_package tests.test_v1_contracts
    outcome: passed
    notes: All 50 passed on each interpreter at 369245b. Work-state tests were rerun after binding
      the receipt to exact reviewed citations.
    observed_at: '2026-12-28T04:29:59+00:00'
  - command: python -B -m build --sdist --wheel --no-isolation --outdir .cache/dist && python -B -m
      unittest -q tests.test_distribution
    outcome: passed
    notes: Python 3.12 source and wheel builds passed from a clean combined archive at be9d9d4. Both
      distribution cases passed, and a fresh offline wheel install exposed work-state show.
    observed_at: '2026-12-28T04:29:59+00:00'
  - command: uvx --offline ruff check src/mindgarden/adapters/work_state_sqlite.py src/mindgarden/application/work_state.py
      tests/test_work_state.py && git diff --check
    outcome: passed
    notes: Scoped lint and diff checks passed.
    observed_at: '2026-12-28T04:29:59+00:00'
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

## Owner-local focus and resumable work

[Draft #241](https://github.com/egohygiene/mindgarden/pull/241) records the local checkpoint on [#239](https://github.com/egohygiene/mindgarden/issues/239). Review order is #240 → #241.

- Keep per-session focus independent of resumable work with an exact reviewed note and citation digest.
- Atomically compare the expected work revision and commit the retry receipt in one owner-local SQLite transaction.
- Reject changed evidence and revoked authority before releasing saved work. Permit safe detach when a former focus becomes unavailable.

## Resume

Review #240, then #241. Use the local state guide for the fictional focus and competing-writers checkpoint. Qualify the selected external provider with a supported host mapping and an approved private trial after the organization contracts are ready.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
