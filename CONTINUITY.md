---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T20:12:42+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the fictional longitudinal profile and scoped question workflow in issue 210.
  includes:
  - authored temporal view over exact reviewed Garden revisions
  - independent and explicitly joint fictional research scopes
  - digest-reviewed question selection and redacted packet
  - retained editions and exact scoped evidence reopening
  excludes:
  - real personal and companion records, credentials and publication
  - clinical recommendations and automation
  - canonical temporal contract adoption and actual private relationship discovery
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/evaluations/longitudinal-profile.md
  - docs/target-architecture.md
  - docs/scoped-research.md
  - docs/open-issue-coverage.md
work:
  objective: Finish issue 210's fictional prototype using the existing Garden engine.
  success_conditions:
  - Display reviewed effective state and preserve exact earlier editions and contradictions.
  - Prove scoped evidence and independent and joint research with authorized metadata.
  - Preview and export a reviewed question selection with redaction and exact private evidence reopening.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-longitudinal-profile-prototype
    readiness: ready
    description: Review draft 224 and verify its merged tree on approval. Continue owner decisions and live qualification under issue 213.
    references:
    - https://github.com/egohygiene/mindgarden/pull/224
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/evaluations/longitudinal-profile.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 66c8a212e255a90093ed42b724ba411375873b8f
    verified_at: '2026-12-22T20:12:42+00:00'
  candidate:
    branch: experiment/210-longitudinal-profile
    revision: 32c47a31d92a56aa4d894c9d60da98fca8407cac
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#224
      url: https://github.com/egohygiene/mindgarden/pull/224
  live:
    status: verified
    observed_at: '2026-12-22T20:12:42+00:00'
    default_branch_revision: 66c8a212e255a90093ed42b724ba411375873b8f
    issue_state: open
    pull_request_state: draft
    notes: 'Owner and live acceptance is retained in #213. GitHub reports zero Actions runs for the branch.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T20:12:42+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest --verbose
      experiments.longitudinal_profile.test_timeline
      experiments.longitudinal_profile.test_research
      experiments.longitudinal_profile.test_packet
      experiments.longitudinal_profile.test_demo
    outcome: passed
    notes: 'All 13 cases passed from a clean archive of 32c47a3 on Python 3.12.14 (63.954s) and 3.13.5 (62.101s), with zero skips.'
    observed_at: '2026-12-22T20:12:42+00:00'
  - command: >-
      PYTHONPATH=src python -B -m unittest tests.test_package tests.test_exact_evidence
      tests.test_scope_bundle_outputs tests.test_research tests.test_projection_selection -q
    outcome: passed
    notes: '35 neighboring tests passed on each Python against 66c8a21 (55.800s and 53.877s). The engine, contracts, workflow and shipped profiles are byte-identical in the candidate.'
    observed_at: '2026-12-22T20:12:42+00:00'
  - command: >-
      PYTHONPATH=src python3.12 -B -m experiments.longitudinal_profile.demo
      --workspace "$fixture_workspace/fictional"
    outcome: passed
    notes: 'The local walkthrough rendered current coverage and ambiguous check-in, retained the earlier edition, and produced a single selected question. An exact original reopen was scoped to the owner.'
    observed_at: '2026-12-22T20:12:42+00:00'
  - command: ruff check experiments/longitudinal_profile && ruff format --check experiments/longitudinal_profile
    outcome: passed
    notes: 'Ruff 0.15.22 passed. Both Python versions compiled the experiment. git diff --check passed.'
    observed_at: '2026-12-22T20:12:42+00:00'
  environment_limitations:
  - Fictional administrative examples on the local engine. Live sharing, recipient and source rights, cross-owner consent and a production temporal contract remain owner decisions.
  - The real private relationship scan still follows issue 205 and its populated-store prerequisite.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - All profiles, dates, notices and evidence are authored fictional fixtures.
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

## Fictional longitudinal profile

[Draft #224](https://github.com/egohygiene/mindgarden/pull/224) follows
[merged #223](https://github.com/egohygiene/mindgarden/pull/223).
The [prototype guide](docs/evaluations/longitudinal-profile.md) shows a reviewed
coverage correction, a retained earlier edition, and ambiguous companion
check-in evidence. Separate fictional owners can research their authorized
records and compare selected findings in an explicitly scoped joint session.
The demo preserves the unreviewed link as a hypothesis outside reviewed
results. It prepares a redacted question-only packet and lets the owner reopen
its exact citation under their current authority.

## Resume

Review #224 and verify the merged tree on approval. Review canonical temporal
semantics and future live consent, rights and recipient controls in
[#213](https://github.com/egohygiene/mindgarden/issues/213). The actual private
relationship scan stays under [#205](https://github.com/egohygiene/mindgarden/issues/205).
