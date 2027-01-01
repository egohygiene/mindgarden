---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2027-01-01T03:12:28+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reviewed domain links, paired return-plan analysis and offline plugin qualification
  includes: &id001
  - 'Query already-reviewed canonical links and shared support with exact authorized evidence for
    #205.'
  - 'Compare matched return-plan rounds without retaining participant details for #208.'
  - 'Verify a skills-only package on the local Codex host in disposable isolation for #211.'
  excludes: &id002
  - Owner-selected store population and live relationship discovery.
  - Human trial outcomes, cognitive claims and adoption in Studio.
  - Signed-in host invocation, private distribution approval and publication.
  - 'The earlier macOS, provider, release and private acceptance checks recorded in #213.'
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
  - docs/v1-retrieval.md
  - docs/evaluations/resume-matched-task-kit.md
  - docs/agent-onboarding.md
work:
  objective: Reviewed domain links, paired return-plan analysis and offline plugin qualification
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-mindgarden-sprint
    readiness: ready
    description: 'Review these changes together. Resume private, voluntary and signed-in checks independently
      from #213.'
    references:
    - https://github.com/egohygiene/mindgarden/issues/205
    - https://github.com/egohygiene/mindgarden/issues/208
    - https://github.com/egohygiene/mindgarden/issues/211
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/v1-retrieval.md
    - docs/evaluations/resume-matched-task-kit.md
    - docs/agent-onboarding.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 14eac6084a5ad6d7a99a67dee236ce73a8e89d19
    verified_at: '2027-01-01T03:12:28+00:00'
  candidate:
    branch: codex/mindgarden-205-208-211
    revision: null
    pull_request: null
    handoff_state: in-progress
  live:
    status: verified
    observed_at: '2027-01-01T03:12:28+00:00'
    default_branch_revision: 14eac6084a5ad6d7a99a67dee236ce73a8e89d19
    issue_state: open
    pull_request_state: not-applicable
    notes: 'The prior checkpoints through #247 are on main. #213 tracks the remaining checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2027-01-01T03:12:28+00:00'
  reviewed_by: Codex
  evidence:
  - command: PYTHONPATH=src python -B -m unittest tests.test_domain_links tests.test_v1_retrieval
      tests.test_v1_contracts
    outcome: passed
    notes: Direct, shared, hidden, rejected, changed, moved and revoked fixtures passed on Python
      3.12 and 3.13.
    observed_at: '2027-01-01T03:12:28+00:00'
  - command: PYTHONPATH=src python -B -m unittest experiments.resume_checkpoint.test_compare experiments.resume_checkpoint.test_run
    outcome: passed
    notes: Offline paired comparisons and checkpoint exercises on synthetic inputs passed on Python
      3.12 and 3.13.
    observed_at: '2027-01-01T03:12:28+00:00'
  - command: python -B scripts/check_codex_plugin.py --expected-version 0.159.0-alpha.3 --skill-sha256
      fc7b190b2d56e1a642f7a35fe9c6b631d6b82a2ad89e39b696a82c48741c3ceb
    outcome: passed
    notes: In an isolated Linux home the plugin reached both workspaces, disappeared when disabled,
      returned on re-enable and disappeared after removal. No account or model was used.
    observed_at: '2027-01-01T03:12:28+00:00'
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

- Query already-reviewed canonical links and shared support with exact authorized evidence for #205.
- Compare matched return-plan rounds without retaining participant details for #208.
- Verify a skills-only package on the local Codex host in disposable isolation for #211.

## Resume

Review these changes together. Resume private, voluntary and signed-in checks independently from #213.

The [closeout checklist](https://github.com/egohygiene/mindgarden/issues/213) and [coverage ledger](docs/open-issue-coverage.md) preserve the earlier gates.
