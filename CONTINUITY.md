---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-28T04:32:58+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Local routing recovery and combined qualification
  includes: &id001
  - Recover an interrupted routing operation from recorded ownership and exact original fingerprints,
    including historical v1 journals.
  - Retry the same reviewed digest and verify a single canonical home and its source references.
  - Verify the combined checkout and qualify a fictional native Chrome bookmark round trip on Linux.
  excludes: &id002
  - Power-loss durability, native hosts beyond this Linux proof, and older orphaned routing stages
    without a recoverable journal.
  - Selected macOS Chrome and registry checks, a signed-in Codex host and approved model use, upstream
    Mindcap activity input, and populated private stores.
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
  - docs/private-routing.md
  - docs/bookmark-pilot.md
  - docs/work-state.md
  - docs/agent-onboarding.md
work:
  objective: Local routing recovery and combined qualification
  success_conditions: *id001
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-local-checkpoints
    readiness: ready
    description: 'Review #240, #241, and #242 in order. Fetch origin refs/pull/242/head for the combined
      draft. Resume the selected macOS and signed-in checks when the owner is ready. Keep the authenticated
      reader and verified Mindcap bundle gates with #216.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/242
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/private-routing.md
    - docs/bookmark-pilot.md
    - docs/work-state.md
    - docs/agent-onboarding.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    verified_at: '2026-12-28T04:32:58+00:00'
  candidate:
    branch: fix/213-routing-crash
    revision: d01bdafffd145a114cc2ef812a9c4e7a5d5b7e22
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#242
      url: https://github.com/egohygiene/mindgarden/pull/242
  live:
    status: verified
    observed_at: '2026-12-28T04:32:58+00:00'
    default_branch_revision: 00383796a0a421820a7c88a25d38d611c9706ef7
    issue_state: open
    pull_request_state: draft
    notes: Local checks only. The rolling issue tracks owner and upstream checks.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-28T04:32:58+00:00'
  reviewed_by: Codex with independent fixture verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_work_state tests.test_v1_contracts
      tests.test_package tests.test_codex_skill_host tests.test_codex_app_server_probe tests.test_agent_onboarding
      tests.test_routing tests.test_routing_lifecycle tests.test_routing_transfers tests.test_reference_repairs
    outcome: passed
    notes: Clean archives of 54f9029bf2896a06130d50330e6dd189007dddff passed all 67 cases on Python
      3.12.14 (110.411s) and 3.13.5 (106.351s). The Linux routing slice covers actual SIGKILL at two
      early stages, retry, and compatibility.
    observed_at: '2026-12-28T04:32:58+00:00'
  - command: python -B -m build --sdist --wheel --no-isolation --outdir .cache/dist && python -B -m
      unittest -q tests.test_distribution
    outcome: passed
    notes: Both interpreters built clean source and wheel distributions and passed both distribution
      tests. Fresh offline wheel installs loaded both exact work-state contracts and exposed work-state
      show.
    observed_at: '2026-12-28T04:32:58+00:00'
  - command: mindcap capture chrome-bookmarks --strategy filesystem --user-data-dir <disposable-profile>
      --profile Default --output <fresh-capture>
    outcome: passed
    notes: Executed for before, after, and imported profiles after real Bookmark Manager operations
      in Chrome for Testing 151.0.7922.34. Replayed the existing reviewed_export and verify_keep_suggestions
      workflows from experiments/capture_handoff/incremental_replay.py, then compared the verified
      imported inventory with all three approved entries. Main 0038379 with Mindcap 4c1b3e7. The browser
      ran in an isolated network namespace.
    observed_at: '2026-12-28T04:32:58+00:00'
  - command: uvx --offline ruff check src/mindgarden/application/transactions.py src/mindgarden/application/work_state.py
      src/mindgarden/adapters/work_state_sqlite.py && git diff --check origin/main
    outcome: passed
    notes: Scoped lint and diff checks passed.
    observed_at: '2026-12-28T04:32:58+00:00'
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

## Local routing recovery and combined qualification

[Draft #242](https://github.com/egohygiene/mindgarden/pull/242) records the local checkpoint on [#213](https://github.com/egohygiene/mindgarden/issues/213). Review order is #240 → #241 → #242.

- Recover an interrupted routing operation from recorded ownership and exact original fingerprints, including historical v1 journals.
- Retry the same reviewed digest and verify a single canonical home and its source references.
- Verify the combined checkout and qualify a fictional native Chrome bookmark round trip on Linux.

## Resume

Review #240, #241, and #242 in order. Fetch origin refs/pull/242/head for the combined draft. Resume the selected macOS and signed-in checks when the owner is ready. Keep the authenticated reader and verified Mindcap bundle gates with #216.

The [rolling handoff](https://github.com/egohygiene/mindgarden/issues/213) tracks the pending owner and upstream proofs. The [coverage ledger](docs/open-issue-coverage.md) links earlier checkpoints.
