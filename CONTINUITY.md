---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2027-01-01T03:16:57+00:00'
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
    verified_at: '2027-01-01T03:16:57+00:00'
  candidate:
    branch: codex/mindgarden-205-208-211
    revision: 2608890516a95dcd7854fcfcd889c6ac0afe5215
    pull_request:
      provider: github
      id: egohygiene/mindgarden#248
      url: https://github.com/egohygiene/mindgarden/pull/248
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2027-01-01T03:16:57+00:00'
    default_branch_revision: 14eac6084a5ad6d7a99a67dee236ce73a8e89d19
    issue_state: open
    pull_request_state: draft
    notes: 'The prior checkpoints through #247 are on main. #213 tracks the remaining checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2027-01-01T03:16:57+00:00'
  reviewed_by: Codex
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -v tests.test_domain_links tests.test_v1_retrieval
      tests.test_v1_contracts tests.test_scoped_retrieval tests.test_output_scope tests.test_projection_selection
      tests.test_query_store tests.test_query_store_evolution tests.test_store_resync tests.test_work_state
      tests.test_workspace_skill tests.test_package tests.test_agent_onboarding tests.test_codex_skill_host
      tests.test_codex_app_server_probe experiments.resume_checkpoint.test_compare experiments.resume_checkpoint.test_run
    outcome: passed
    notes: 107 focused tests passed on each of Python 3.12.14 and 3.13.5 before the final observation-time
      change. The missing-SQLite failure reproduced on main and passed after the work-state import
      fix.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: PYTHONPATH=src python -B -m unittest -v tests.test_domain_links tests.test_v1_contracts
      tests.test_v1_retrieval tests.test_codex_plugin tests.test_store_resync.StoreResyncTests.test_selected_capture_refresh_and_clean_rebuild_agree
    outcome: passed
    notes: 2608890 passed all 22 focused checks on both versions, including reviewed inference, unknown
      timestamps, restricted sources, output budgets, cache integrity and clean store recovery.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: python -m build --sdist --wheel --no-isolation --outdir .cache/dist && python -B -m unittest
      -q tests.test_distribution tests.test_codex_plugin
    outcome: passed
    notes: Clean archives of 2608890 built on both versions. Seven tests passed per build. Both wheels
      installed offline into fresh environments.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: <wheel-python> -I -B scripts/check_codex_plugin.py --expected-version 0.159.0-alpha.3
      --skill-sha256 fc7b190b2d56e1a642f7a35fe9c6b631d6b82a2ad89e39b696a82c48741c3ceb --require-installed
    outcome: passed
    notes: Both Linux installs matched docs/evidence/codex-plugin-proof.json. The user-scoped skill
      reached both workspaces, disappeared on disable, returned after re-enable and disappeared after
      uninstall. The portable manifest validated against Agent Plugins 1.0.0. No signed-in account
      or model was used.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: <wheel-python> -I -B scripts/agent_onboarding_demo.py --workspace <new-fictional-workspace>
      --require-installed
    outcome: passed
    notes: Both manual five-workflow receipts matched docs/evidence/agent-onboarding-proof.json byte
      for byte. The optional Drive path stayed blocked. The revoked session was refused.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: python3.12 -B -S scripts/store_resync_demo.py --workspace <new-fictional-workspace> --require-source
      --report <new-report>
    outcome: passed
    notes: 2608890 reproduced docs/evidence/store-resync-proof.json byte for byte. Both installed
      graph commands gave the same approved relationship from the restored fixture.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: npm --prefix web run build && npm --prefix web test && python3.12 -B scripts/check_studio_browser.py
      --chromium /usr/bin/chromium
    outcome: passed
    notes: Node 24.19.0 build and all 12 frontend tests passed. The loopback Studio rehearsal passed
      at 1440, 390 and 320 pixels. Desktop and mobile checks exercised cancellation, save, edit, resume
      and clear. No human comparison was made.
    observed_at: '2027-01-01T03:16:57+00:00'
  - command: git diff --check origin/main
    outcome: passed
    notes: The branch diff passed whitespace checks. New modules passed Ruff. The broader changed-file
      pass selected E4, E7, E9 and F with E701/E702 omitted for existing compact statements.
    observed_at: '2027-01-01T03:16:57+00:00'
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

[Draft mindgarden#248](https://github.com/egohygiene/mindgarden/pull/248) is ready for review.

- Query already-reviewed canonical links and shared support with exact authorized evidence for #205.
- Compare matched return-plan rounds without retaining participant details for #208.
- Verify a skills-only package on the local Codex host in disposable isolation for #211.

## Resume

Review these changes together. Resume private, voluntary and signed-in checks independently from #213.

The [closeout checklist](https://github.com/egohygiene/mindgarden/issues/213) and [coverage ledger](docs/open-issue-coverage.md) preserve the earlier gates.
