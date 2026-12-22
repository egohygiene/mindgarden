---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T05:46:49+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Consolidate the remaining product, ADR approval and shared runtime acceptance with exact local evidence.
  includes:
  - CLI compatibility inventory
  - architecture ownership and decision state
  - local CLI and loopback read parity
  excludes:
  - private consumer data or credentials
  - hosted runtime and publication
  - human ADR approval or supplier adoption
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/40-42-47-closeout.md
  - docs/target-architecture.md
  - docs/shared-service-slice-proposal.md
  - docs/cli.md
  - docs/open-issue-coverage.md
work:
  objective: 'Qualify the local product surface, preserve the human architecture gate, and track owner-dependent work
    in #213.'
  success_conditions:
  - Verify documented commands and the local synthetic journey through current entry points.
  - Record shared read parity and carry forward the entire hosted runtime and consumer acceptance.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-product-architecture-closeout
    readiness: ready
    description: 'Review draft #221 and verify its merged revision on approval. Resume with the owner review order
      in #213 and preserve the separate #19 release and #20 approved private pilot.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/221
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/40-42-47-closeout.md
    - docs/target-architecture.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 3a02fdb69593ab729881ada1d61ae90bab73a123
    verified_at: '2026-12-22T05:46:49+00:00'
  candidate:
    branch: fix/40-42-47-closeout
    revision: 6d031260881f2642b6538177a20ece4b5ce4ed49
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#221
      url: https://github.com/egohygiene/mindgarden/pull/221
  live:
    status: verified
    observed_at: '2026-12-22T05:46:49+00:00'
    default_branch_revision: 3a02fdb69593ab729881ada1d61ae90bab73a123
    issue_state: open
    pull_request_state: draft
    notes: '#40, #42 and #47 consolidate into #213. The human disposition and hosted acceptance gates remain open.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T05:46:49+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python3.12 -m unittest tests.test_package tests.test_release_journey tests.test_reading_journey
      tests.test_visit_launch tests.test_local_web tests.test_scope_bindings -q
    outcome: passed
    notes: 35 integrated tests on Python 3.12.14 in 114.112s and the equivalent 3.13.5 run in 110.795s.
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: PYTHONPATH=src python3.12 -m unittest tests.test_local_web tests.test_v1_retrieval tests.test_exact_evidence
      tests.test_visit_launch -q
    outcome: passed
    notes: The isolated equivalent read parity patch passed 25 tests on each interpreter.
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: python3.12 -m unittest tests.test_package tests.test_release_journey tests.test_reading_journey tests.test_visit_launch
      -q
    outcome: passed
    notes: 'The earlier run reproduced a stale public site revision on both interpreters. Static source archives attributed
      it to the Quartz change in #214. Only the site revision changed in the replay. After the fixture correction,
      all 16 cases passed per Python.'
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: python -m build --wheel --no-isolation; pip install --no-index --no-deps <wheel>; python -I scripts/release_journey_demo.py
      --workspace <new-fixture-workspace> --require-installed --report <report>
    outcome: passed
    notes: From a clean archive of the exact engine baseline. Installed version, validate and verify passed. The archive-to-reviewed-context/recovery
      report matched the committed golden.
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: npm --prefix web ci --offline --no-fund --audit=false && npm --prefix web run build && npm --prefix web
      test
    outcome: passed
    notes: Node 24.19.0 built Studio and passed 12 web tests. The documented cover URL is resolved at runtime.
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: PYTHONPATH=src python3.12 scripts/check_studio_browser.py --chromium /usr/bin/chromium --axe <axe-core>/axe.min.js
    outcome: passed
    notes: Chromium 151 and axe 4.10.3 passed 24 settled scans across 1440, 390 and 320 px. A held entry-opacity control
      reproduced 11 contrast findings. Manual hosted accessibility remains open.
    observed_at: '2026-12-22T05:46:49+00:00'
  - command: Validate docs/decisions/policy-reference.json and all 18 ADRs with the pinned Hygiene validators on Python
      3.12 and 3.13
    outcome: passed
    notes: Pinned owner a05b14f8. Both interpreters passed schema, policy-reference and decision-set checks. Canonical
      ADR files and the policy reference are byte-identical to baseline.
    observed_at: '2026-12-22T05:46:49+00:00'
  environment_limitations:
  - Synthetic local reproduction. A hosted API/worker, native Compose lifecycle, actual user/organization canaries,
    private data and human ADR acceptance remain separate.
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

## Product, architecture, and shared interfaces

[Draft #221](https://github.com/egohygiene/mindgarden/pull/221) carries the local evidence and [acceptance map](docs/40-42-47-closeout.md) for #40, #42, and #47. Their outstanding decisions and hosted/consumer requirements are in [#213](https://github.com/egohygiene/mindgarden/issues/213). All 18 ADR proposals retain their current state. The older [#220](https://github.com/egohygiene/mindgarden/pull/220) fixes remain the merged engine baseline.

The CLI inventory covers 76 paths. A clean installed wheel and both Python versions replayed synthetic workflows locally. CLI and loopback HTTP reads agree across search, graph, backlinks, context and exact source access. The fixture stops and relaunches the local read server, then rebuilds an absent index while preserving canonical records and immutable sources. The combined suite passed 35 tests per interpreter.

## Resume

Review #221. Then use #213 for human architecture disposition, Realm and Relay host qualification, full write and worker behavior, and independently approved consumer canaries. Keep the local source workflow and the separate #20 pilot under their existing authority.
