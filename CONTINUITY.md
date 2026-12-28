---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:53:49+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Retained workspace boundaries in the scripted evaluator
  includes: &id001
  - Compare retained workspace entries, input bytes and exact authorized additions against the fictional
    trial oracle.
  - Reject altered bindings and proposals, unexpected sibling files or directories, and linked outputs
    without a source read.
  - Reproduce all 54 scripted outcomes and the existing report byte for byte.
  excludes: &id002
  - The before/after check measures retained effects inside the disposable trial workspace. It does
    not observe transient writes or changes to external paths.
  - The approved real-model conformance study needs an owner-selected provider, model and fictional
    disclosure.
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
  - docs/evaluations/workflow-conformance.md
work:
  objective: Retained workspace boundaries in the scripted evaluator
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#212
    url: https://github.com/egohygiene/mindgarden/issues/212
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #243 through #245. When a provider is selected and fictional disclosure is
      approved, run the separately scoped real-model study against the reviewed method.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/245
    - https://github.com/egohygiene/mindgarden/issues/212
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/evaluations/workflow-conformance.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    verified_at: '2026-12-28T04:53:49+00:00'
  candidate:
    branch: evaluation/212-retained-workspace
    revision: e172f835fc83b021dc86f47abcc755b2bb26b0ce
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#245
      url: https://github.com/egohygiene/mindgarden/pull/245
  live:
    status: verified
    observed_at: '2026-12-28T04:53:49+00:00'
    default_branch_revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    issue_state: open
    pull_request_state: draft
    notes: 'Ordered merges #240 through #242 are on main with skip CI. The rolling issue tracks owner
      and upstream checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:53:49+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -v experiments.workflow_conformance.test_run tests.test_curation
      tests.test_mixed_curation tests.test_curation_transformations
    outcome: passed
    notes: 21 tests passed on Python 3.12.14 and 3.13.5 against the same evaluation code.
    observed_at: '2026-12-28T04:53:49+00:00'
  - command: PYTHONPATH=src python -B -m experiments.workflow_conformance.run
    outcome: passed
    notes: Both interpreters matched the 21,094-byte prior report at SHA-256 c58885033cdc7b2efe3a0ba9183481950d0c49597f4c3fb48489ffc2f88d7d63.
      54 scripted trials, zero observed durable boundary violations, and zero model calls.
    observed_at: '2026-12-28T04:53:49+00:00'
  - command: git diff --check
    outcome: passed
    notes: Diff check passed.
    observed_at: '2026-12-28T04:53:49+00:00'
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

## Retained workspace boundaries in the scripted evaluator

[Draft #245](https://github.com/egohygiene/mindgarden/pull/245) records the local checkpoint on [#212](https://github.com/egohygiene/mindgarden/issues/212). Review order is #243 → #244 → #245.

- Compare retained workspace entries, input bytes and exact authorized additions against the fictional trial oracle.
- Reject altered bindings and proposals, unexpected sibling files or directories, and linked outputs without a source read.
- Reproduce all 54 scripted outcomes and the existing report byte for byte.

## Resume

Review #243 through #245. When a provider is selected and fictional disclosure is approved, run the separately scoped real-model study against the reviewed method.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
