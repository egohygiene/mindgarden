---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-24T08:24:30+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify exact main locally and hand off the independent offline review drafts.
  includes:
  - standalone Python tests, distribution builds and clean installed runtime checks
  - local Studio build, unit tests, and fictional browser replays
  - reproducible activity digest, workflow evaluator, onboarding, and return-plan prototypes
  excludes:
  - hosted runner and native macOS qualification
  - live provider, private Chrome and Drive, host installs, and public distribution
  - changes to release and proposed architecture decisions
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
  - docs/local-main-qualification.md
  - docs/bookmark-pilot.md
work:
  objective: Complete the current Linux verification item in issue 213 and provide exact draft review and recovery references.
  success_conditions:
  - Compile, run, and document the supported Python test matrix from clean archives.
  - Build and install both distributions and verify the runtime CLI and registry from a fresh environment.
  - Verify the Studio build and fake-provider paths through the ordinary local browser.
  - Keep each draft independent from the owner-dependent bookmark pilot and external integration gates.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-local-qualification
    readiness: ready
    description: Finish the authorized merge of 231 and 233. Review an offline carry-forward for unchanged bookmark decisions before the separate owner-run Chrome pilot.
    references:
    - https://github.com/egohygiene/mindgarden/pull/231
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/local-main-qualification.md
    - docs/bookmark-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89
    verified_at: '2026-12-24T08:24:30+00:00'
  candidate:
    branch: chore/213-local-qualification
    revision: 1b0ac9bfa0c1797a16847419cf479d3292594b9d
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#231
      url: https://github.com/egohygiene/mindgarden/pull/231
  live:
    status: verified
    observed_at: '2026-12-24T08:24:30+00:00'
    default_branch_revision: 8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89
    issue_state: open
    pull_request_state: draft
    notes: GitHub reported zero Actions runs for the drafts. Native Chrome and live integration acceptance remain open.
  parallel_changes:
  - provider: github
    id: egohygiene/mindgarden#227
    url: https://github.com/egohygiene/mindgarden/pull/227
  - provider: github
    id: egohygiene/mindgarden#228
    url: https://github.com/egohygiene/mindgarden/pull/228
  - provider: github
    id: egohygiene/mindgarden#229
    url: https://github.com/egohygiene/mindgarden/pull/229
  - provider: github
    id: egohygiene/mindgarden#230
    url: https://github.com/egohygiene/mindgarden/pull/230
  - provider: github
    id: egohygiene/mindgarden#232
    url: https://github.com/egohygiene/mindgarden/pull/232
review:
  status: partial
  reviewed_at: '2026-12-24T08:24:30+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      python -B -m compileall -q src scripts tests &&
      python -B -m unittest discover --start-directory tests --verbose
    outcome: passed
    notes: Clean archives of 8a1af3d each ran 895 cases. Python 3.12.14 took 2572.797s and Python 3.13.5 took 2423.094s. Each passed 893 and skipped two distribution checks in the source-only run. Both skipped cases passed separately against each interpreter's fresh artifacts.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      python -B -m build --sdist --wheel --no-isolation --outdir ../dist &&
      python -B -m unittest tests.test_distribution --verbose
    outcome: passed
    notes: Both builds passed and the two distribution inventory checks passed separately for each interpreter with its built artifacts in .cache/dist.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      uv pip install --offline --no-index --no-deps --python ../installed/bin/python
      ../dist/mindgarden-0.1.0-py3-none-any.whl
    outcome: passed
    notes: Both fresh installed runtimes passed normal CLI help, version, validation, verify, local publication verification and isolated registry demo. The linked guide lists the commands.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      npm --prefix web ci --offline --no-fund --audit=false &&
      npm --prefix web run build && npm --prefix web test
    outcome: passed
    notes: Studio built and all 12 web tests passed on Node 24.19.0.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      python3.12 -B scripts/check_studio_browser.py --chromium /usr/bin/chromium --axe "$axe_bundle" --webgl
    outcome: passed
    notes: Chromium 151 with Playwright 1.62.0 and axe-core 4.10.3 passed at 1440, 390, and 320 pixels.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: python3.12 -B scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: Revoked excerpts, stale context downloads, and expired diagnostics passed.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      python3.12 -B scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium --axe "$axe_bundle"
    outcome: passed
    notes: The fictional chat, exact evidence, fallback and both booklet editions passed at desktop and mobile widths.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      python3.12 -S "scripts/${proof}_demo.py" --workspace "$proof_root/${proof}-demo"
      --check-golden --require-source
    outcome: passed
    notes: Consultation, Drive-shaped capture and refresh, and scoped research matched their synthetic receipts with networking blocked.
    observed_at: '2026-12-24T08:24:30+00:00'
  - command: >-
      PYTHONPATH=src python -B -m unittest -q experiments.workflow_conformance.test_run
      experiments.activity_digest.test_model experiments.resume_checkpoint.test_run tests.test_agent_onboarding
    outcome: passed
    notes: The four independent drafts combined in tree fca8c44 and passed all 17 tests on each Python version. The local qualification guide records exact commits and the checkout command.
    observed_at: '2026-12-24T08:24:30+00:00'
  environment_limitations:
  - Linux x86_64 local tooling and fixture-only browser sessions.
  - Native Chrome pilot, hosted CI, real provider, authorized private data, and external consumer acceptance are separate.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fictional fixtures and public verification metadata are recorded.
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

## Local integration and offline checkpoints

[Draft #231](https://github.com/egohygiene/mindgarden/pull/231) records
[exact local qualification](docs/local-main-qualification.md) of main
8a1af3d. The independent [workflow evaluator](https://github.com/egohygiene/mindgarden/pull/228),
[activity digest](https://github.com/egohygiene/mindgarden/pull/229),
[skills onboarding](https://github.com/egohygiene/mindgarden/pull/230), and
[return plan](https://github.com/egohygiene/mindgarden/pull/232) were rehearsed against
that same base and have merged. Each has a pinned checkpoint and separate owner handoff.

## Resume

Use [#213](https://github.com/egohygiene/mindgarden/issues/213)
for the remaining verification and integration work. Merged
[#227](https://github.com/egohygiene/mindgarden/pull/227) adds repeat bookmark
review. Its [pinned acceptance](https://github.com/egohygiene/mindgarden/blob/3a27b12e5b0f797a8e8d7bafdf15d4a6e807f7df/CONTINUITY.md)
keeps the owner-run Mac import and publication gates open. The supported Codex replay remains in
[#163](https://github.com/egohygiene/mindgarden/issues/163).
