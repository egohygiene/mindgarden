---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T01:07:00+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Complete the bounded public resource lookup evaluation and preserve provider ownership and launch scope.
  includes:
  - fictional public resource lookup
  - provider and authorization evidence
  - revision and freshness verification
  excludes:
  - real private corpus or credentials
  - production provider integration
  - hosted workflow execution
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/federation.md
  - docs/evaluations/contextual-resource-lookup.md
  - docs/open-issue-coverage.md
work:
  objective: Reuse the bounded local lookup and record the exact requirements for a future owner-produced Akashic
    projection.
  success_conditions:
  - Verify an exact fictional referral and fail-closed lookup states locally.
  - Keep Akashic producer ownership and external acceptance gates explicit.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#209
    url: https://github.com/egohygiene/mindgarden/issues/209
  next:
    kind: action
    id: review-contextual-resource-evaluation
    readiness: ready
    description: "Review the #209 evidence. For a bounded implementation follow-up, exercise #45 separate-process\
      \ local vault recovery. Resume #216 after the Mindcap #33 bundle is available and keep #217\u2019s design\
      \ distinct from live writes."
    references:
    - https://github.com/egohygiene/mindgarden/issues/209
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/45
    - docs/evaluations/contextual-resource-lookup.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: db0d7d98736ba2e9491cb08cbd7fe03a34b7b889
    verified_at: '2026-12-22T01:07:00+00:00'
  candidate:
    branch: experiment/209-resource-lookup
    revision: f637341247c06c022239f098b76a268206e42b03
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#219
      url: https://github.com/egohygiene/mindgarden/pull/219
  live:
    status: verified
    observed_at: '2026-12-22T01:07:00+00:00'
    default_branch_revision: db0d7d98736ba2e9491cb08cbd7fe03a34b7b889
    issue_state: open
    pull_request_state: draft
    notes: '#218 merged with skip CI, closed #207, and its branch was deleted. #209 is a synthetic evaluation.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T01:07:00+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python3.12 -m unittest tests.test_public_resource_discovery tests.test_federation tests.test_public_bundle_context
      tests.test_local_federation tests.test_research -q
    outcome: passed
    observed_at: '2026-12-22T01:07:00+00:00'
    notes: 50 tests in 118.908s on Python 3.12.14. The equivalent Python 3.13.5 command passed 50 tests in 116.438s.
  - command: ruff check tests/test_public_resource_discovery.py && ruff format --check tests/test_public_resource_discovery.py
      && git diff --check
    outcome: passed
    observed_at: '2026-12-22T01:07:00+00:00'
    notes: Synthetic test lint, formatting and patch checks passed.
  environment_limitations:
  - The replay is synthetic and offline. The Akashic public artifact inspection establishes existing formats, not
    producer acceptance or a live Mindgarden session.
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

## Current checkpoint

[Merged #218](https://github.com/egohygiene/mindgarden/pull/218) closed #207 with `[skip ci]`. Main `db0d7d9` has the exact reviewed tree and the evaluation branch was deleted. The [immutable memory report](https://github.com/egohygiene/mindgarden/blob/db0d7d98736ba2e9491cb08cbd7fe03a34b7b889/docs/evaluations/reviewed-memory.md) records the keep decision.

[Draft #219](https://github.com/egohygiene/mindgarden/pull/219) completes the bounded [#209](https://github.com/egohygiene/mindgarden/issues/209) evaluation. The offline replay uses a fictional public resource and proves exact citation, deterministic lookup, no match, missing bundle, stale revision, denied scope before reading, and an expired read boundary. Akashic owns the public catalog and Atlas. Its live interoperability contract under #174/#176 remains on [#213](https://github.com/egohygiene/mindgarden/issues/213). See the [evaluation and reproduction commands](docs/evaluations/contextual-resource-lookup.md).

## Resume

Review #209. The next bounded engineering slice is [#45](https://github.com/egohygiene/mindgarden/issues/45) process-interruption recovery on the local vault. [#216](https://github.com/egohygiene/mindgarden/issues/216) awaits the verified Mindcap #33 bundle for its real handoff. [#217](https://github.com/egohygiene/mindgarden/issues/217) can rehearse its protocol on synthetic data without authorizing production writes.
