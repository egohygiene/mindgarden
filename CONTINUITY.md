---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-21T23:19:06+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: 'Qualify the next oldest issues locally and preserve outstanding acceptance under #213.'
  includes:
  - reviewed pilot attachments
  - bounded scoped output
  - infographic history
  - owner gate audit
  excludes:
  - real private corpus or credentials
  - hosted workflows and deployment
  - release execution
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - README.md
  - ROADMAP.md
  - docs/datastore-resync-roadmap.md
  - docs/store-resync-checkpoint.md
  - docs/query-stores.md
  - docs/consumer-journey.md
  - docs/open-issue-coverage.md
  - docs/evidence/store-resync-qualification.json
work:
  objective: Preserve the merged closeout evidence and resume local acceptance for the vault, retention and shared
    services.
  success_conditions:
  - 'Preserve all remaining criteria and owners in #213.'
  - Use only synthetic local verification.
  - 'Keep architecture decisions under #42 and distinguish local evidence from hosted qualification.'
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-local-vault-acceptance
    description: 'Start with #45 local vault recovery, then evaluate #46 retention and #47 shared services. Keep the
      approved private pilot in #20 and the external gates in #213.'
    readiness: ready
    references:
    - https://github.com/egohygiene/mindgarden/pull/215
    - https://github.com/egohygiene/mindgarden/issues/213
    - ROADMAP.md
    - docs/open-issue-coverage.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 46374dcc278f8195d9b5bfb6e31aefc59ace61fc
    verified_at: '2026-12-21T23:19:06+00:00'
  candidate:
    branch: null
    revision: null
    handoff_state: no-active-change
    pull_request: null
  live:
    status: verified
    observed_at: '2026-12-21T23:19:06+00:00'
    default_branch_revision: 46374dcc278f8195d9b5bfb6e31aefc59ace61fc
    issue_state: open
    pull_request_state: merged
    notes: '#214 and #215 are merged with skip CI. The setup guides use main. Issue evidence uses immutable commits.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-21T23:19:06+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_private_pilot tests.test_archive_diagrams tests.test_insights
      tests.test_v1_contracts tests.test_scoped_retrieval tests.test_scope_bundle_outputs tests.test_output_scope
      experiments.openviking.test_adapter tests.test_query_store -q
    outcome: passed
    notes: 68 tests in 106.079s on Python 3.12.14. Same command with python3.13 passed 68 tests in 102.660s on Python
      3.13.5. Code revision 29811ff.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_output_scope tests.test_scoped_retrieval tests.test_scope_bundle_outputs
      tests.test_scope_bindings tests.test_local_federation tests.test_research tests.test_query_store tests.test_v1_retrieval
    outcome: passed
    notes: 70 tests per interpreter on the isolated equivalent scope patch 4ca2466, in 98.441s on Python 3.12.14 and
      97.331s on Python 3.13.5.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_portal
      -q
    outcome: passed
    notes: 31 tests per interpreter on merged c6f9678. 80.985s on Python 3.12.14 and 79.531s on Python 3.13.5.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: python scripts/verify_decision_relationships.py --owner-sources <pinned-owner-checkouts> --require-source
      | cmp - tests/fixtures/decisions/owner-proof.json
    outcome: passed
    notes: Pinned native owner proof matches byte for byte on both Python versions at c6f9678.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: python scripts/check_decisions_preview_browser.py --owner-sources <pinned-owner-checkouts> --chromium
      /usr/bin/chromium --axe-script <axe-core-4.10.3>/axe.min.js
    outcome: failed
    notes: Chromium 151 on c6f9678 exited 1. Inherited revision label, inferred relation and landmark failures. 22
      files rebuilt byte-identically and sibling routes remained intact.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: python scripts/release.py bootstrap; python scripts/release.py plan --release-version v0.1.0; python
      scripts/release.py prepare --release-version v0.1.0 --source-revision c6f9678e364f0e67fff394df1fcfb719702663d1
      --output-directory .cache/release-candidate; python scripts/release.py verify --release-version v0.1.0 --output-directory
      .cache/release-candidate --artifact-only
    outcome: passed
    notes: Local artifact preparation reproduced the wheel and sdist; verification and clean --no-index wheel install
      passed. No release created.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: python scripts/release.py verify --release-version v0.1.0 --output-directory .cache/release-candidate
    outcome: failed
    notes: Exit 2, Relay RELEASE_UPSTREAM_SCHEMA_PARITY at /component/version_authority/path.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: python -m compileall -q src scripts tests && git diff --check c6f9678...HEAD
    outcome: passed
    notes: Syntax and patch checks. GitHub Actions reports no runs for merge c6f9678 or the draft branch.
    observed_at: '2026-12-21T23:05:39+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_visit_launch tests.test_private_pilot tests.test_archive_diagrams
      tests.test_insights tests.test_v1_contracts tests.test_scoped_retrieval tests.test_scope_bundle_outputs tests.test_output_scope
      experiments.openviking.test_adapter tests.test_query_store -q
    outcome: passed
    notes: 73 tests in 125.362s on Python 3.12.14. The same command on Python 3.13.5 passed all 73 tests in 119.477s.
    observed_at: '2026-12-21T23:19:06+00:00'
  - command: npm --prefix web ci --offline --no-audit --no-fund && npm --prefix web run build
    outcome: passed
    notes: Node 24.19.0 built Studio from an archived checkout of the exact merged tree. The documented Vite cover
      warning persisted.
    observed_at: '2026-12-21T23:19:06+00:00'
  - command: PYTHONPATH=src python3.13 -m mindgarden visit --demo --workspace <new-demo-workspace>
    outcome: passed
    notes: Classic and --interface studio served local assets and authorized Willow Garden API responses in separate
      synthetic workspaces. Both ran on Python 3.12 and 3.13 and stopped cleanly.
    observed_at: '2026-12-21T23:19:06+00:00'
  environment_limitations:
  - 'Local synthetic checks only. The full suite, native OS coverage, production integrations, and owner approvals
    stay in #213.'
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

## Oldest issue closeout

[Merged #214](https://github.com/egohygiene/mindgarden/pull/214) advanced main to `c6f9678` with the exact reviewed tree and `[skip ci]`.
[#213](https://github.com/egohygiene/mindgarden/issues/213) carries the remaining acceptance for #21, #27, #31 and #34, including the scope policy and confidential runtime, reviewed private-source infographic handoff, release convention, and deferred OpenViking qualification. Closure consolidated those items. #19, #20, #40, #42, #43 and #44 retain their active gates.

## Local implementation evidence

[Merged #215](https://github.com/egohygiene/mindgarden/pull/215) binds pilot attachment selection to reviewed archive bytes, rejects infographic supersession cycles, applies the tighter byte budget when selecting whole context records, and records why OpenViking stays optional. Main `46374dc` has the exact reviewed tree. The browse and Studio guides launch from `main`. The evidence links in 17 issues and eight PRs now use immutable commits.

The combined local suite passed 73 tests on each Python version. Both demo interfaces passed a local HTTP smoke on Python 3.12 and 3.13. The pinned decision owner proof reproduced locally. Chromium still reproduced an inherited revision label defect, a missing inferred relationship, and duplicate or unnamed landmarks in the composed view. Strict release verification failed at Relay's root version-authority path rule. #213 preserves the follow-ups and prior evidence. No private source, hosted workflow, release, or live provider was used.

## Resume

Continue local acceptance under #45, #46, and #47. The real private pilot stays under #20, the broader product under #40, and human architecture disposition under #42. Keep credentials, personal files, and other private data outside this repository.
