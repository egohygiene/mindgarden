---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T05:03:02+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Private resume entry point and local stability qualification
  includes: &id001
  - Resume an exact reviewed task from a fresh read-only session without inheriting a different session's
    focus.
  - Verify one bounded standard agent entry point, live revocation, action suppression, exact evidence
    and independent work state.
  - Verify the combined five-draft stack against both supported Python versions, offline package installs
    and the selected synthetic store refresh.
  - Reproduce the merged main consultation, research, vault relocation, and mapped Drive Studio checks
    with AI off.
  excludes: &id002
  - Shared provider runtime CAS and authenticated host capability mapping for work coordination.
  - Verified Mindcap producer input, selected macOS and signed-in checks, voluntary return-plan trial,
    approved model study, and private-store qualification.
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
  - docs/work-state.md
  - docs/agent-onboarding.md
  - docs/evaluations/activity-digest.md
  - docs/evaluations/resume-matched-task-kit.md
  - docs/evaluations/workflow-conformance.md
work:
  objective: Private resume entry point and local stability qualification
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#239
    url: https://github.com/egohygiene/mindgarden/issues/239
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #243 through #247 in order. Fetch origin refs/pull/247/head to reconstruct
      the combined stack. Resume owner and upstream qualification from #213 when the selected inputs
      and access are available.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/247
    - https://github.com/egohygiene/mindgarden/issues/239
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/work-state.md
    - docs/agent-onboarding.md
    - docs/evaluations/activity-digest.md
    - docs/evaluations/resume-matched-task-kit.md
    - docs/evaluations/workflow-conformance.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    verified_at: '2026-12-28T05:03:02+00:00'
  candidate:
    branch: feature/239-private-resume-entrypoint
    revision: dd7cb1956f661bf6a8fa052ce0d7f327c321a91f
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#247
      url: https://github.com/egohygiene/mindgarden/pull/247
  live:
    status: verified
    observed_at: '2026-12-28T05:03:02+00:00'
    default_branch_revision: 07248d326b89bf5aae856ed2e92a739ac05974a8
    issue_state: open
    pull_request_state: draft
    notes: 'Ordered merges #240 through #242 are on main with skip CI. The rolling issue tracks owner
      and upstream checks.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T05:03:02+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_work_state tests.test_workspace_skill
      tests.test_package tests.test_v1_contracts tests.test_agent_onboarding tests.test_codex_skill_host
      tests.test_codex_app_server_probe tests.test_garden_brief tests.test_garden_brief_review tests.test_federation
      tests.test_local_federation tests.test_registry_acl tests.test_registry tests.test_registry_views
      tests.test_registry_cache tests.test_routing tests.test_routing_lifecycle tests.test_routing_transfers
      tests.test_reference_repairs experiments.activity_digest.test_handoff experiments.activity_digest.test_model
      experiments.incremental_updates.test_model experiments.incremental_updates.test_compaction experiments.resume_checkpoint.test_run
      experiments.workflow_conformance.test_run tests.test_curation tests.test_mixed_curation tests.test_curation_transformations
    outcome: passed
    notes: Clean archives of dd7cb1956f661bf6a8fa052ce0d7f327c321a91f passed 198 focused tests each
      on Python 3.12.14 (430.634s) and 3.13.5 (415.813s).
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: python -B -m compileall -q src scripts experiments tests && python -B -m build --sdist
      --wheel --no-isolation --outdir .cache/dist && python -B -m unittest -q tests.test_distribution
    outcome: passed
    notes: Compile, source and wheel builds, and both distribution tests passed on each supported
      Python version. Offline uv wheel installs exposed skill inspect and work-state resume.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: <offline-venv>/bin/python -I scripts/registry_demo.py --workspace <fresh-fictional-workspace>
      --require-installed
    outcome: passed
    notes: Installed registry walkthrough passed on both interpreters. Reports matched byte for byte.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: python3.12 -B -S scripts/store_resync_demo.py --workspace <fresh-fictional-workspace>
      --require-source --report <report>; cmp <report> docs/evidence/store-resync-proof.json
    outcome: passed
    notes: Combined code reproduced the committed selected-store JSON and SQLite refresh and restore
      proof, SHA-256 79579e2947d603241dfb88934a8b51971e64a339e2578b44967de5038aa07400.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: npm --prefix web ci --offline --no-fund --audit=false && npm --prefix web run build &&
      npm --prefix web test
    outcome: passed
    notes: Merged main 07248d3 built from the offline cache on Node 24.19.0/npm 11.9.0 and passed
      all 12 frontend tests.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: python3.12 -S -B scripts/<consultation|drive_consultation|research>_demo.py --workspace
      <fresh-fictional-workspace> --report <report> --check-golden --require-source
    outcome: passed
    notes: Exact merged main 07248d3 matched all three committed receipts, including relocated and
      restored source evidence and provider-free research.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: python3.12 -B scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: Exact merged main 07248d3 passed the offline-built loopback Studio journey. All eight reviewed
      citations reached Sources, the reviewed note, context and approved PDF with AI off.
    observed_at: '2026-12-28T05:03:02+00:00'
  - command: uvx --offline ruff check --ignore E701,E702 <changed Python modules and tests> && git
      diff --check origin/main
    outcome: passed
    notes: Scoped lint and diff checks passed. Existing E701/E702 findings in touched legacy files
      were excluded.
    observed_at: '2026-12-28T05:03:02+00:00'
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

## Private resume entry point and local stability qualification

[Draft #247](https://github.com/egohygiene/mindgarden/pull/247) records the local checkpoint on [#239](https://github.com/egohygiene/mindgarden/issues/239). Review order is #243 → #244 → #245 → #246 → #247.

- Resume an exact reviewed task from a fresh read-only session without inheriting a different session's focus.
- Verify one bounded standard agent entry point, live revocation, action suppression, exact evidence and independent work state.
- Verify the combined five-draft stack against both supported Python versions, offline package installs and the selected synthetic store refresh.
- Reproduce the merged main consultation, research, vault relocation, and mapped Drive Studio checks with AI off.

## Resume

Review #243 through #247 in order. Fetch origin refs/pull/247/head to reconstruct the combined stack. Resume owner and upstream qualification from #213 when the selected inputs and access are available.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
