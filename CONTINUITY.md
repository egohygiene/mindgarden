---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T06:32:10+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Give the locally authorized Studio session a clear overview, branch navigation, and one next action.
  includes:
  - illustrated overview with branches derived from authorized notes
  - branch-filtered maps and exact note and evidence navigation
  - one tab-local next action and existing reviewed packet entry points
  excludes:
  - durable tasks, nested garden storage contracts, and cognitive outcomes
  - approved private Drive capture and signed-in provider qualification
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ARCHITECTURE.md
  - ROADMAP.md
  - docs/open-issue-coverage.md
  - docs/mindgarden-studio.md
  - docs/studio-workspace.md
  - docs/local-main-qualification.md
  - docs/bookmark-pilot.md
work:
  objective: Review a focused Studio workspace using fictional records before opening an authorized private garden.
  success_conditions:
  - Navigate from a garden branch through its filtered map, note and exact evidence.
  - Save, resume, edit and clear one next action in the tab under current authority.
  - Build a cited context pack and reach the existing reviewable booklet and source views.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: prefill-unchanged-bookmark-decisions
    readiness: ready
    description: For issue 48, use linked verified fictional captures to prefill unchanged keep decisions in a new private review. Bind the prior receipt and require fresh approval for the current capture.
    references:
    - https://github.com/egohygiene/mindgarden/pull/233
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/208
    - https://github.com/egohygiene/mindgarden/issues/48
    - docs/studio-workspace.md
    - docs/bookmark-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 562d415f1ccad4ed9b9ecdc227db4417a190bcb6
    verified_at: '2026-12-26T06:32:10+00:00'
  candidate:
    branch: feature/studio-garden-workspace
    revision: ecd8f5ed5d137f513f28dfecbf4d8b76dd7539d1
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#233
      url: https://github.com/egohygiene/mindgarden/pull/233
  live:
    status: verified
    observed_at: '2026-12-26T06:32:10+00:00'
    default_branch_revision: 562d415f1ccad4ed9b9ecdc227db4417a190bcb6
    issue_state: open
    pull_request_state: draft
    notes: PR 233 combines the merged bookmark, offline experiment, and local qualification checkpoints. Issue 213 records the resulting main revision and remaining acceptance.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-26T06:32:10+00:00'
  reviewed_by: Codex with independent browser verification
  evidence:
  - command: npm --prefix web ci --offline --no-fund --audit=false
    outcome: passed
    notes: The lockfile installed 114 packages with npm 11.9.0.
    observed_at: '2026-12-26T04:39:45+00:00'
  - command: npm --prefix web run build
    outcome: passed
    notes: TypeScript and Vite 8.3.8 produced the Studio build and its local canopy asset with Node 24.19.0. The build and 12 unit tests passed again after the mobile navigation refinement.
    observed_at: '2026-12-26T04:47:00+00:00'
  - command: npm --prefix web test
    outcome: passed
    notes: All 12 web unit tests passed.
    observed_at: '2026-12-26T04:47:00+00:00'
  - command: PYTHONPATH=src python3.12 -B -m unittest tests.test_package tests.test_local_web tests.test_visit_launch -q
    outcome: passed
    notes: All 25 tests passed with Python 3.12.14.
    observed_at: '2026-12-26T04:39:45+00:00'
  - command: >-
      python3.12 -B scripts/check_studio_browser.py --chromium /usr/bin/chromium
      --axe "$axe_bundle" --webgl --screenshots "$fictional_artifacts"
    outcome: passed
    notes: Chromium 151.0.7922.173, Playwright 1.62.0 and axe-core 4.10.3 passed at 1440, 390 and 320 pixels. The replay exercised branch isolation, exact evidence, next-action lifecycle, 2D and 3D navigation, and context download.
    observed_at: '2026-12-26T04:47:00+00:00'
  - command: python3.12 -B scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: The replay verified clearing a visible next action and exact excerpt after revocation, a stale context download, and an expired diagnostics copy.
    observed_at: '2026-12-26T04:47:00+00:00'
  - command: >-
      python3.12 -B scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium
      --axe "$axe_bundle" --artifacts "$fictional_artifacts"
    outcome: passed
    notes: The desktop and mobile replay covered the booklet overview entry, authorized note selection, graph-to-chat, context fallback, and original and corrected booklet downloads.
    observed_at: '2026-12-26T04:47:00+00:00'
  - command: >-
      ruff check scripts/check_studio_browser.py scripts/check_studio_scope_browser.py
      scripts/check_studio_assistant_browser.py
    outcome: passed
    notes: Ruff 0.15.22 and git diff --check passed.
    observed_at: '2026-12-26T04:39:45+00:00'
  - command: >-
      PYTHONPATH=src python -B -m unittest -q tests.test_bookmarks
      tests.test_captured_bookmarks tests.test_captured_source tests.test_bookmark_changes
      tests.test_agent_onboarding experiments.workflow_conformance.test_run
      experiments.activity_digest.test_model experiments.resume_checkpoint.test_run
      tests.test_package tests.test_local_web tests.test_visit_launch
    outcome: passed
    notes: The combined merge candidate passed all 72 cases on Python 3.12.14 (81.375s) and 3.13.5 (79.661s). This is the focused merge suite.
    observed_at: '2026-12-26T06:32:10+00:00'
  - command: >-
      npm --prefix web ci --offline --no-fund --audit=false &&
      npm --prefix web run build && npm --prefix web test &&
      python3.12 -B scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: The combined candidate built the same hashed Studio assets. The 12 web tests and the scope browser replay passed.
    observed_at: '2026-12-26T06:32:10+00:00'
  environment_limitations:
  - The walkthrough used fictional records and the fixture provider. Owner review, the private Drive journey, and live model acceptance remain open.
  - The browser checks cover keyboard interactions and automated accessibility. Manual assistive-technology review remains under issue 213.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored Willow records and fictional approvals appear in the rehearsal.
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

## Studio workspace

[#233](https://github.com/egohygiene/mindgarden/pull/233) adds the
[Studio workspace](docs/studio-workspace.md) to the merged offline checkpoints. Its branch
and map views use existing authorized projections. The next action clears
when the session is lost and stays in the tab. The physical artwork loads
from Studio’s local Vite build.

The [local qualification](docs/local-main-qualification.md) retains the exact
Linux baseline and four-experiment checkout. The [bookmark pilot](docs/bookmark-pilot.md)
retains repeat-capture evidence and owner acceptance.

## Resume

The next independent slice is an unreviewed carry-forward of unchanged private
bookmark decisions under [#48](https://github.com/egohygiene/mindgarden/issues/48).
For Studio review, run the fictional walkthrough and try a branch, exact
evidence and one next action together. Capture observations
in [#208](https://github.com/egohygiene/mindgarden/issues/208) without drawing
conclusions about cognitive outcomes from the synthetic replay. Proof for
owner-approved private sources and signed-in models remains on
[#213](https://github.com/egohygiene/mindgarden/issues/213) and
[#163](https://github.com/egohygiene/mindgarden/issues/163).
