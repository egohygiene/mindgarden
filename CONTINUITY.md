---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T22:25:27+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Verify the fictional reviewed Garden brief, scoped entry and optional graph companion from issue 162.
  includes:
  - brief and assistant entry point over reviewed records
  - fictional approval of a disposable proposal copy
  - bounded exact evidence, late revocation and relocation replay
  - source-only JSON-LD companion using the existing scoped projection
  excludes:
  - actual operator disposition of the checked-in candidate
  - live provider or private Drive operation
  - production linked-data delivery, storage or authority decisions
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/garden-brief.md
  - docs/curation-plans.md
  - docs/evaluations/scoped-linked-data.md
  - docs/open-issue-coverage.md
  - examples/mock-garden/manual-sweep.md
work:
  objective: Qualify issue 162's fictional workflow and retain the operator review gate in issue 213.
  success_conditions:
  - Rebuild a short human brief and versioned entry from the same approved sources.
  - Reopen exact evidence under current limits and suppress stale or revoked output.
  - Verify that the optional graph companion preserves the selected record, citation and scope.
  - Apply a simulated human-reviewed copy without changing the shipped proposal or original bytes.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-scoped-brief-closeout
    readiness: ready
    description: Review draft 225 and verify its merged tree on approval. Record the original proposal's operator disposition in issue 213.
    references:
    - https://github.com/egohygiene/mindgarden/pull/225
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/garden-brief.md
    - examples/mock-garden/manual-sweep.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: a7256c21c3b0dbb260fcb59d1ed241c591053213
    verified_at: '2026-12-22T22:25:27+00:00'
  candidate:
    branch: docs/162-reviewed-brief-closeout
    revision: 8a6b77a71ac93d47e1eb2e261549372e32e5f949
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#225
      url: https://github.com/egohygiene/mindgarden/pull/225
  live:
    status: verified
    observed_at: '2026-12-22T22:25:27+00:00'
    default_branch_revision: a7256c21c3b0dbb260fcb59d1ed241c591053213
    issue_state: open
    pull_request_state: draft
    notes: 'The actual proposal awaits operator disposition under #213. GitHub reported zero Actions runs for this branch.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T22:25:27+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest tests.test_garden_brief tests.test_garden_brief_review
      tests.test_research tests.test_exact_evidence tests.test_curation tests.test_package
      experiments.scoped_linked_data.test_projection experiments.scoped_linked_data.test_brief_handoff -q
    outcome: passed
    notes: 'Clean archives of 8a6b77a passed 41 tests each on Python 3.12.14 (79.189s) and 3.13.5 (77.521s), with zero skips.'
    observed_at: '2026-12-22T22:25:27+00:00'
  - command: >-
      python -S scripts/garden_brief_demo.py --workspace "$fixture_workspace"
      --require-source --prove-relocation
    outcome: passed
    notes: 'Python 3.12 and 3.13 produced byte-identical receipts in fresh workspaces. Brief, entry point and exact research remained valid after a move. Changed authorized inputs rejected the old session and plan. The actual proposal remained awaiting human review.'
    observed_at: '2026-12-22T22:25:27+00:00'
  - command: >-
      PYTHONPATH=src python3.13 -B -m experiments.scoped_linked_data.brief_handoff
      --workspace "$fixture_workspace"
    outcome: passed
    notes: 'The source archive produced the relative graph link and matching checksum. The ordinary brief, ledger and review packet matched their previous checksums.'
    observed_at: '2026-12-22T22:25:27+00:00'
  - command: >-
      ruff check tests/test_garden_brief.py tests/test_garden_brief_review.py
      experiments/scoped_linked_data/brief_handoff.py experiments/scoped_linked_data/test_brief_handoff.py
    outcome: passed
    notes: 'Ruff 0.15.22, formatting checks on new files, experiment and test compilation on both Pythons, and git diff --check passed.'
    observed_at: '2026-12-22T22:25:27+00:00'
  environment_limitations:
  - Fictional reviewer and offline source checkout. Production and live consent remain with their owners.
  - An exported companion copy retains its original classification. Session authority governs subsequent reads and rebuilds.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored Willow fixture data and synthetic review authority were used.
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

## Reviewed Garden brief and scoped companion

[Draft #225](https://github.com/egohygiene/mindgarden/pull/225) follows
[merged #224](https://github.com/egohygiene/mindgarden/pull/224).
The [brief guide](docs/garden-brief.md) explains how to start with the bounded
authorized view and open exact records and evidence as needed. An optional
source-only companion matches the reviewed record, evidence locator, scope
and represented revisions in JSON-LD. The ordinary brief and ledger remain
available. The disposable approved copy verifies three exact citations and
two reviewed links while the checked-in proposal stays pending.

## Resume

Review #225 and verify the merged tree on approval. Use
[#213](https://github.com/egohygiene/mindgarden/issues/213) to record the
operator's decisions on the original proposal and its two candidate links.
The live Studio and private source workflow stays with #161 and its owners.
