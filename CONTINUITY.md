---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-23T18:39:24+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the fictional scoped Studio chat and context-pack fallback from issue 164.
  includes:
  - note and garden chat under reviewed context and current session authority
  - exact citation navigation, cancellation, and same-tab recovery
  - response reset on composer changes and a local fallback for unusable provider replies
  excludes:
  - supported live Codex account and runtime qualification
  - actual private Drive capture, refresh, and disclosure
  - approval of durable proposals outside the ordinary curation workflow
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
  - docs/studio-assistant-pilot.md
  - docs/studio-codex.md
  - docs/curation-plans.md
work:
  objective: Verify issue 164's local Studio flow and carry signed-in Codex acceptance through issue 213.
  success_conditions:
  - Approve exact context for the fictional Garden and Finance lenses.
  - Reopen only the authorized cited excerpt and resume the same chat.
  - Clear previous answers after changing input and offer context packs for an unavailable provider.
  - Reject stale, expired, or revoked authority and keep the fictional chat in memory.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-scoped-studio-closeout
    readiness: ready
    description: Review draft 226 and verify its merged tree on approval. Qualify the supported live Codex Studio replay under issue 163 when the owner approves the account, host, and synthetic disclosure.
    references:
    - https://github.com/egohygiene/mindgarden/pull/226
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/163
    - docs/studio-assistant-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: a817a8afaeca413cdb86c8b5ea308cce66fb728d
    verified_at: '2026-12-23T18:39:24+00:00'
  candidate:
    branch: fix/164-studio-scoped-closeout
    revision: 61a83ea2f6d8054a5589f3804bad56e3b964976f
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#226
      url: https://github.com/egohygiene/mindgarden/pull/226
  live:
    status: verified
    observed_at: '2026-12-23T18:39:24+00:00'
    default_branch_revision: a817a8afaeca413cdb86c8b5ea308cce66fb728d
    issue_state: open
    pull_request_state: draft
    notes: Signed-in Codex acceptance stays under issue 163. GitHub reported zero Actions runs for the candidate branch.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-23T18:39:24+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest tests.test_studio_assistant tests.test_assistant_provider_contract
      tests.test_monthly_booklet tests.test_visit_launch tests.test_codex_app_server_probe
      tests.test_local_web tests.test_package tests.test_scope_bundle_outputs -q
    outcome: passed
    notes: All 54 tests passed on each of Python 3.12.14 (220.261s) and 3.13.5 (219.501s), with zero skips.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: npm --prefix web ci --offline --no-fund --audit=false
    outcome: passed
    notes: The lockfile installed locally with npm 11.9.0.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: npm --prefix web run build
    outcome: passed
    notes: TypeScript and Vite 8.3.8 built the locally served Studio package.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: npm --prefix web test
    outcome: passed
    notes: All 12 web unit tests passed.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: >-
      python3.12 -B scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium
      --axe "$axe_bundle" --artifacts "$fictional_artifacts"
    outcome: passed
    notes: Chromium 151.0.7922.173 with Playwright 1.62.0 and axe-core 4.10.3 passed at 1440 and 390 pixels. The replay covered exact evidence, tab-only history, context fallback, and both synthetic booklet editions.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: python3.12 scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
    outcome: passed
    notes: Verified revoked excerpts, stale context downloads, and expired diagnostics copies.
    observed_at: '2026-12-23T18:39:24+00:00'
  - command: >-
      ruff check src/mindgarden/application/studio_assistant.py tests/test_studio_assistant.py
      scripts/check_studio_assistant_browser.py
    outcome: passed
    notes: Ruff 0.15.22 and git diff --check passed.
    observed_at: '2026-12-23T18:39:24+00:00'
  environment_limitations:
  - The local browser used the fictional fixture provider. All content and receipts were synthetic.
  - Signed-in Codex use requires explicit owner permission and supported host and account evidence.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored Willow fixture data and simulated approvals were used.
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

## Scoped Studio chat

[Draft #226](https://github.com/egohygiene/mindgarden/pull/226) builds on
[merged #225](https://github.com/egohygiene/mindgarden/pull/225).
The [scoped chat rehearsal](docs/studio-assistant-pilot.md#scoped-chat-checkpoint)
covers exact context approval, citation navigation, cancellation, and recovery.
Composer edits clear the previous reply. A blank provider reply opens a choice
to build a fresh authorized context pack. The query starts blank.

## Resume

Review the draft, then verify the merged tree on approval. Use
[#213](https://github.com/egohygiene/mindgarden/issues/213) for the remaining
[#163](https://github.com/egohygiene/mindgarden/issues/163) browser replay with a
supported signed-in adapter, isolated runtime, and explicitly approved
fictional data. Selected private Drive capture remains under
[#87's follow-up in #213](https://github.com/egohygiene/mindgarden/issues/213).
