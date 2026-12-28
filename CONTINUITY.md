---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:54:28+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Explicit workspace skill lifecycle
  includes: &id001
  - Install and remove only the reviewed bundled skill in an owner-selected physical workspace.
  - Preserve edited skills and adjacent files. Reject home-wide, symlink and unsupported platform
    targets.
  - Verify installed-wheel behavior through isolated native local Codex discovery and removal with
    zero model calls.
  excludes: &id002
  - Selected signed-in host invocation, account/plan permissions, revocation, and private distribution
    review.
  - Native host behavior is qualified here on the pinned Linux Codex App Server 0.159.0-alpha.3.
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
  - docs/agent-onboarding.md
  - docs/cli.md
work:
  objective: Explicit workspace skill lifecycle
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#211
    url: https://github.com/egohygiene/mindgarden/issues/211
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #243 through #246. On the selected signed-in host, verify one approved invocation
      under the proposed plan and permission boundary before distribution review.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/246
    - https://github.com/egohygiene/mindgarden/issues/211
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/agent-onboarding.md
    - docs/cli.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    verified_at: '2026-12-28T04:54:28+00:00'
  candidate:
    branch: feature/211-reviewed-workspace-install
    revision: d91b1aa553be35ed03d6036d0b2b909e7c81e8f5
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#246
      url: https://github.com/egohygiene/mindgarden/pull/246
  live:
    status: verified
    observed_at: '2026-12-28T04:54:28+00:00'
    default_branch_revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    issue_state: open
    pull_request_state: draft
    notes: 'Ordered merges #240 through #242 are on main with skip CI. The rolling issue tracks owner
      and upstream checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:54:28+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_workspace_skill tests.test_agent_onboarding
      tests.test_codex_skill_host tests.test_package
    outcome: passed
    notes: 13 tests passed on each supported Python version.
    observed_at: '2026-12-28T04:54:28+00:00'
  - command: python -B -m build --sdist --wheel --no-isolation --outdir .cache/dist && python -B -m
      unittest -q tests.test_distribution
    outcome: passed
    notes: The exact source archive built both distributions and passed both artifact checks.
    observed_at: '2026-12-28T04:54:28+00:00'
  - command: mindgarden skill inspect|install|remove --workspace <disposable-project>
    outcome: passed
    notes: Fresh offline wheels on both interpreters executed the reviewed install and removal. Native
      Codex listed the skill only in that workspace, then removed it from discovery. Adjacent file
      preserved. Zero model calls.
    observed_at: '2026-12-28T04:54:28+00:00'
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

## Explicit workspace skill lifecycle

[Draft #246](https://github.com/egohygiene/mindgarden/pull/246) records the local checkpoint on [#211](https://github.com/egohygiene/mindgarden/issues/211). Review order is #243 → #244 → #245 → #246.

- Install and remove only the reviewed bundled skill in an owner-selected physical workspace.
- Preserve edited skills and adjacent files. Reject home-wide, symlink and unsupported platform targets.
- Verify installed-wheel behavior through isolated native local Codex discovery and removal with zero model calls.

## Resume

Review #243 through #246. On the selected signed-in host, verify one approved invocation under the proposed plan and permission boundary before distribution review.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
