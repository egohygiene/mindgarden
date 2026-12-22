---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T17:35:26+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify issue 217's proposed incremental Garden replay with synthetic local evidence.
  includes:
  - conditional commit and separate single-committer inbox
  - immutable event identity, receipts and scoped cursors
  - verified projection rollup, rollback and catch-up
  excludes:
  - live capture and provider client qualification
  - private records and hosted collaboration
  - production protocol adoption and retention policy
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/evaluations/incremental-garden-replay.md
  - docs/dependency-builds.md
  - docs/private-routing.md
  - docs/open-issue-coverage.md
work:
  objective: Prove issue 217's complete offline design and test scope in draft 223.
  success_conditions:
  - Concurrent same-base writers yield one conditional commit and a safe explicit retry.
  - Lost acknowledgments, repeated deliveries and unknown bases recover without double application.
  - A verified rollup preserves committed history and lets a lagging authorized reader catch up.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-incremental-garden-replay
    readiness: ready
    description: Review draft 223 and verify its merged tree on approval. The proposed next independent issue is the fictional longitudinal view in issue 210.
    references:
    - https://github.com/egohygiene/mindgarden/pull/223
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/210
    - docs/evaluations/incremental-garden-replay.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 9394fff1f21317df06ca00a721230f759e46053f
    verified_at: '2026-12-22T17:35:26+00:00'
  candidate:
    branch: test/217-incremental-replay
    revision: 7f29fa09fd60eed3ece3d6461e3e0091535c1a2b
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#223
      url: https://github.com/egohygiene/mindgarden/pull/223
  live:
    status: verified
    observed_at: '2026-12-22T17:35:26+00:00'
    default_branch_revision: 9394fff1f21317df06ca00a721230f759e46053f
    issue_state: open
    pull_request_state: draft
    notes: 'The live handoff is tracked in #213. GitHub reports zero Actions runs for this branch.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T17:35:26+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest --verbose
      experiments.incremental_updates.test_model experiments.incremental_updates.test_compaction
    outcome: passed
    notes: 'Clean archive of 7f29fa0. All 13 cases passed on Python 3.12.14 (0.010s) and 3.13.5 (0.012s), with zero skips.'
    observed_at: '2026-12-22T17:35:26+00:00'
  - command: >-
      PYTHONPATH=src python -B -m unittest tests.test_package tests.test_dependency_builds
      tests.test_drive_review_refresh tests.test_routing_lifecycle -q
    outcome: passed
    notes: 'All 36 regression tests passed from the same clean archive on 3.12.14 (81.602s) and 3.13.5 (79.362s), with zero skips.'
    observed_at: '2026-12-22T17:35:26+00:00'
  - command: ruff check experiments/incremental_updates && ruff format --check experiments/incremental_updates
    outcome: passed
    notes: 'Ruff 0.15.22 passed on all four files. Python 3.12 and 3.13 compilation and git diff --check also passed.'
    observed_at: '2026-12-22T17:35:26+00:00'
  environment_limitations:
  - The simulated atomic commit is process-local. Real crash durability, authenticated scope and adapter capabilities remain part of the live handoff.
  - The experiment retains the full journal and tests an in-memory projection checkpoint.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Fixture writers, evidence and changes are fictional.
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

## Incremental Garden update and replay

[Draft #223](https://github.com/egohygiene/mindgarden/pull/223) records the
[#217 design and offline experiment](docs/evaluations/incremental-garden-replay.md).
The tests exercise two simultaneous writers, safe retry of independent events,
conflict review, inbox recovery, and authorized catch-up across a 16-event
rollup. Thirteen experiment tests and 36 adjacent regression tests pass on
each supported Python from a clean archive.

The [closeout checklist](https://github.com/egohygiene/mindgarden/issues/213)
carries the live cursor handoff to #216 after Mindcap #33 supplies verified work
history. An optional writer adapter needs its own authorization and durability
proof. Production behavior and ADR dispositions retain their existing authority.

## Resume

Review #223 and verify its merged tree on approval. The next independent
prototype is [#210](https://github.com/egohygiene/mindgarden/issues/210). A
fictional timeline, scoped research and reviewed sharing rehearsal can use
existing records and leave #205's actual private relationship scan separate.
