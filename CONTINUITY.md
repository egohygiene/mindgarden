---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:52:48+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Matched fictional return-plan trial kit
  includes: &id001
  - Prepare both fictional proofing tasks, their matched interruptions, and a facilitator key.
  - Make the first four proofing items inspectable and keep the fifth correctly bound to the original
    reviewed citation.
  - Provide a private paired observation sheet for attention, second-task accuracy, return time, pause
    cost, skips, and adverse or null outcomes.
  excludes: &id002
  - Voluntary matched-task comparison, including observed effort and null or adverse outcomes.
  - Adopt, revise, or park decision based on the voluntary results.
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
  - docs/evaluations/resume-checkpoints.md
  - docs/evaluations/resume-matched-task-kit.md
work:
  objective: Matched fictional return-plan trial kit
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#208
    url: https://github.com/egohygiene/mindgarden/issues/208
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #243 and #244. Use the trial kit when volunteers are ready. Preserve the
      two prototype conditions and collect only minimal voluntary results before deciding on adoption.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/244
    - https://github.com/egohygiene/mindgarden/issues/208
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/evaluations/resume-checkpoints.md
    - docs/evaluations/resume-matched-task-kit.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    verified_at: '2026-12-28T04:52:48+00:00'
  candidate:
    branch: docs/208-matched-return-trial
    revision: 372cbf03d3ff8ea3dfcf2fddd0b42b36b3d1e9aa
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#244
      url: https://github.com/egohygiene/mindgarden/pull/244
  live:
    status: verified
    observed_at: '2026-12-28T04:52:48+00:00'
    default_branch_revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    issue_state: open
    pull_request_state: draft
    notes: 'Ordered merges #240 through #242 are on main with skip CI. The rolling issue tracks owner
      and upstream checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:52:48+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q experiments.resume_checkpoint.test_run
    outcome: passed
    notes: All 6 tests passed on both Python 3.12.14 (18.295s) and 3.13.5 (16.989s).
    observed_at: '2026-12-28T04:52:48+00:00'
  - command: python -B -m experiments.resume_checkpoint.run setup --workspace <private-workspace>;
      python -B -m experiments.resume_checkpoint.run pause|open|discard --workspace <private-workspace>
      --garden <copy-proof-or-table-proof>
    outcome: passed
    notes: Each Garden exposed four reference lines for the initial task. A separate pause, open and
      discard replay recovered exact lines:2-2 and returned Cedar lamp and Birch table respectively.
    observed_at: '2026-12-28T04:52:48+00:00'
  - command: uvx --offline ruff check experiments/resume_checkpoint/fixture.py && git diff --check
    outcome: passed
    notes: Scoped lint and diff checks passed.
    observed_at: '2026-12-28T04:52:48+00:00'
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

## Matched fictional return-plan trial kit

[Draft #244](https://github.com/egohygiene/mindgarden/pull/244) records the local checkpoint on [#208](https://github.com/egohygiene/mindgarden/issues/208). Review order is #243 → #244.

- Prepare both fictional proofing tasks, their matched interruptions, and a facilitator key.
- Make the first four proofing items inspectable and keep the fifth correctly bound to the original reviewed citation.
- Provide a private paired observation sheet for attention, second-task accuracy, return time, pause cost, skips, and adverse or null outcomes.

## Resume

Review #243 and #244. Use the trial kit when volunteers are ready. Preserve the two prototype conditions and collect only minimal voluntary results before deciding on adoption.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
