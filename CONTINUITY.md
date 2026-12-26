---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T10:17:56+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify repeat bookmark cleanup and private host screening with fictional
    data.
  includes:
  - offline host admission in cleaned HTML, JSON and carry-forward suggestions
  - exact original capture bytes and private quarantine
  excludes:
  - selected Chrome account or native profile import
  - Akashic public publication and acceptance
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
  - docs/bookmark-pilot.md
work:
  objective: Qualify repeat bookmark cleanup and private host screening with fictional
    data.
  success_conditions:
  - Keep private or ambiguous hosts out of the cleaned import.
  - Preserve the original selected links in quarantine and the source capture.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#48
    url: https://github.com/egohygiene/mindgarden/issues/48
  next:
    kind: action
    id: review-checkpoint-235
    readiness: ready
    description: Review draft 235. Qualify native import on the owner-selected profile
      and complete the accepted Akashic candidate and consumer contracts.
    references:
    - https://github.com/egohygiene/mindgarden/pull/235
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/bookmark-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 2c7b1adfd1ccb935e164c5191011ec9b35026017
    verified_at: '2026-12-26T10:17:56+00:00'
  candidate:
    branch: feature/48-private-import-boundary
    revision: 531e42f0c378b9cc7c7acff868fd86c223ccb208
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#235
      url: https://github.com/egohygiene/mindgarden/pull/235
  live:
    status: verified
    observed_at: '2026-12-26T10:17:56+00:00'
    default_branch_revision: 2c7b1adfd1ccb935e164c5191011ec9b35026017
    issue_state: open
    pull_request_state: draft
    notes: Independent draft against main after the verified merge of pull request
      234.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-26T10:17:56+00:00'
  reviewed_by: Codex with independent local verification
  evidence:
  - command: PYTHONPYCACHEPREFIX=/tmp/mindgarden-48-host-pycache python -m unittest
      tests.test_bookmarks tests.test_captured_bookmarks tests.test_bookmark_changes
      -q
    outcome: passed
    notes: 30 focused cases passed on Python 3.12.14 and 3.13.5.
    observed_at: '2026-12-26T10:17:56+00:00'
  - command: python -m unittest tests.test_captured_source -q
    outcome: passed
    notes: Six additional capture tests passed on each interpreter.
    observed_at: '2026-12-26T10:17:56+00:00'
  - command: python experiments/capture_handoff/incremental_replay.py --mindcap-checkout
      "$MINDCAP_CHECKOUT" --akashic-checkout "$AKASHIC_CHECKOUT"
    outcome: passed
    notes: The pinned offline producer and import matched the committed receipt byte
      for byte. The bundle and private review stayed local.
    observed_at: '2026-12-26T10:17:56+00:00'
  environment_limitations:
  - Managed Chromium 151.0.7922.173 disables bookmark editing. Firefox is unavailable
    in this environment. Akashic 174 through 176 remain open.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fictional fixtures and public verification metadata.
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

## Private bookmark import boundary

[Draft #235](https://github.com/egohygiene/mindgarden/pull/235) qualifies private host admission for the cleaned import and repeated keep suggestions. The selected Chrome profile, native import, and accepted Akashic publication path remain under #48 and #213.

## Resume

Review draft 235. Qualify native import on the owner-selected profile and complete the accepted Akashic candidate and consumer contracts.

[Operator guide](docs/bookmark-pilot.md) · [Acceptance checklist](https://github.com/egohygiene/mindgarden/issues/213) · [Merged bookmark prefill proof](https://github.com/egohygiene/mindgarden/blob/2c7b1adfd1ccb935e164c5191011ec9b35026017/CONTINUITY.md)
