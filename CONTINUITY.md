---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:23:51+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Offline native Codex skill discovery
  includes: &id001
  - Verify initial absence, repo-only discovery and absence after removal through the documented Codex
    App Server tools.
  - Pin the installed Codex version and byte digest and report zero model turns.
  excludes: &id002
  - Selected host's signed-in skill invocation, account and permission behavior, and approved private
    distribution.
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
work:
  objective: Offline native Codex skill discovery
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#211
    url: https://github.com/egohygiene/mindgarden/issues/211
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review draft #240. After review, qualify installation and one approved invocation
      in the selected signed-in Codex host. Continue the unrelated local work-state and routing recovery
      checkpoints in review order.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/240
    - https://github.com/egohygiene/mindgarden/issues/211
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/agent-onboarding.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    verified_at: '2026-12-28T04:23:51+00:00'
  candidate:
    branch: experiment/211-codex-skill-host-preflight
    revision: a26f82a525a8d0bd9040447d783a8b539e6d634c
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#240
      url: https://github.com/egohygiene/mindgarden/pull/240
  live:
    status: verified
    observed_at: '2026-12-28T04:23:51+00:00'
    default_branch_revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    issue_state: open
    pull_request_state: draft
    notes: Local checks only. The rolling issue tracks owner and upstream checks.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:23:51+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: python3.12 -B -S scripts/check_codex_skill_host.py --expected-version 0.159.0-alpha.3
      && python3.13 -B -S scripts/check_codex_skill_host.py --expected-version 0.159.0-alpha.3
    outcome: passed
    notes: Native Linux Codex passed in both runs. The outside workspace and removed skill were absent.
      Zero model calls.
    observed_at: '2026-12-28T04:23:51+00:00'
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_codex_skill_host tests.test_codex_app_server_probe
      tests.test_agent_onboarding
    outcome: passed
    notes: 12 tests passed on each of Python 3.12 and 3.13.
    observed_at: '2026-12-28T04:23:51+00:00'
  - command: ruff check scripts/check_codex_skill_host.py tests/test_codex_skill_host.py && git diff
      --check
    outcome: passed
    notes: Scoped lint and diff checks passed.
    observed_at: '2026-12-28T04:23:51+00:00'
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

## Offline native Codex skill discovery

[Draft #240](https://github.com/egohygiene/mindgarden/pull/240) records the local checkpoint on [#211](https://github.com/egohygiene/mindgarden/issues/211). Review order is #240.

- Verify initial absence, repo-only discovery and absence after removal through the documented Codex App Server tools.
- Pin the installed Codex version and byte digest and report zero model turns.

## Resume

Review draft #240. After review, qualify installation and one approved invocation in the selected signed-in Codex host. Continue the unrelated local work-state and routing recovery checkpoints in review order.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
