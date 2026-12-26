---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T10:01:27+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify private prefill for unchanged bookmark keeps under issue 48.
  includes:
  - verified linked captures and the exact finalized earlier private export
  - bounded unreviewed suggestions in current inventory order
  - new human review, local import file, and pinned fictional format replay
  excludes:
  - selected real Chrome profile, native browser import, and account synchronization
  - producer or reviewer authentication from local integrity evidence
  - Akashic contract adoption and public publication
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
  - docs/bookmark-cleanup.md
  - docs/evidence/bookmark-incremental-replay.json
work:
  objective: Prefill unchanged private keep decisions in a fresh review without carrying earlier approval.
  success_conditions:
  - Use two exact verified captures of the same profile and an approved finalized earlier export.
  - Suggest only unchanged safe private keeps and defer duplicate or changed records to human review.
  - Bind paging to the exact captures, catalog, policy, and earlier receipt.
  - Require fresh approval for the new export and retain both originals.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#48
    url: https://github.com/egohygiene/mindgarden/issues/48
  next:
    kind: action
    id: review-bookmark-prefill
    readiness: ready
    description: Review draft 234 and its fictional prefill receipt. When a selected real capture is available, follow the pinned local operator procedure and qualify manual import in a disposable profile.
    references:
    - https://github.com/egohygiene/mindgarden/pull/234
    - https://github.com/egohygiene/mindgarden/issues/213#bookmark-review-and-akashic-handoff
    - docs/bookmark-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: c8c290d13c88cda2737014188cd766106dbdb144
    verified_at: '2026-12-26T10:01:27+00:00'
  candidate:
    branch: feature/48-unchanged-bookmark-review
    revision: 13f40332cfe7e90812c5430739b09f71d8368c77
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#234
      url: https://github.com/egohygiene/mindgarden/pull/234
  live:
    status: verified
    observed_at: '2026-12-26T10:01:27+00:00'
    default_branch_revision: c8c290d13c88cda2737014188cd766106dbdb144
    issue_state: open
    pull_request_state: draft
    notes: Draft 234 targets main directly. GitHub reported zero Actions runs for the candidate branch.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-26T10:01:27+00:00'
  reviewed_by: Codex with independent application and command review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest -q tests.test_bookmarks
      tests.test_captured_bookmarks tests.test_captured_source tests.test_bookmark_changes
    outcome: passed
    notes: Clean source archives passed all 35 cases on Python 3.12.14 (30.773s) and 3.13.5 (30.324s). Five new cases cover approval, receipt and paging integrity, duplicate handling, and output parity.
    observed_at: '2026-12-26T10:01:27+00:00'
  - command: >-
      PYTHONPATH=src "$MINDCAP_PYTHON" -B experiments/capture_handoff/incremental_replay.py
      --mindcap-checkout "$MINDCAP_CHECKOUT" --akashic-checkout "$AKASHIC_CHECKOUT"
      > "$producer_receipt" && cmp docs/evidence/bookmark-incremental-replay.json "$producer_receipt"
    outcome: passed
    notes: The pinned fictional copies produced the committed receipt byte for byte. One keep was suggested and three records needed a decision. Fresh approved HTML passed the pinned offline re-import. Both capture originals were byte-identical.
    observed_at: '2026-12-26T10:01:27+00:00'
  - command: >-
      python3.12 -B -m build --wheel --no-isolation --outdir ../dist &&
      uv venv --offline --python python3.12 ../installed &&
      uv pip install --offline --no-index --no-deps --python ../installed/bin/python
      ../dist/mindgarden-0.1.0-py3-none-any.whl
    outcome: passed
    notes: A fresh offline install contains both CLI flags and resolves Mindgarden from site-packages. The wheel was built for this CLI check without an optional Studio build.
    observed_at: '2026-12-26T10:01:27+00:00'
  - command: >-
      env -u PYTHONPATH ../installed/bin/python -B -m unittest -q tests.test_bookmark_changes
    outcome: passed
    notes: The installed-wheel run passed 13 cases in 10.199s from a separate directory containing only the test fixtures and test modules.
    observed_at: '2026-12-26T10:01:27+00:00'
  - command: >-
      ruff check --per-file-ignores 'src/mindgarden/interfaces/cli.py:E702'
      src/mindgarden/application/bookmarks.py src/mindgarden/application/bookmark_carry_forward.py
      src/mindgarden/interfaces/cli.py tests/test_bookmark_changes.py
      experiments/capture_handoff/incremental_replay.py && git diff --check
    outcome: passed
    notes: Ruff 0.15.22 reports the existing E702 at cli.py line 721 without the targeted ignore. The application, tests, and replay also pass Ruff format check.
    observed_at: '2026-12-26T10:01:27+00:00'
  environment_limitations:
  - The CLI and pinned producer use authored fictional captures. The consumer proof parses offline HTML in a pinned Akashic checkout.
  - A selected owner-run native Chrome import and Akashic 174 through 176 acceptance remain open.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fictional bookmarks and public fixture receipts appear in the repository.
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

## Private repeat bookmark review

[Draft #234](https://github.com/egohygiene/mindgarden/pull/234) builds on
[merged #227](https://github.com/egohygiene/mindgarden/pull/227). The
[prefill walkthrough](docs/bookmark-pilot.md#prefill-unchanged-keep-decisions)
uses an earlier finalized receipt and verifies current record evidence.
Suggestions contain only private keep decisions. The existing request,
plan and explicit human approval govern every new export.

## Resume

Review the draft's pinned fictional replay before merging. The native pilot
requires the owner's selected profile and a disposable browser import.
[Issue #213](https://github.com/egohygiene/mindgarden/issues/213#bookmark-review-and-akashic-handoff)
retains these gates and the separate Akashic publication handoff. The preceding
[Studio checkpoint](https://github.com/egohygiene/mindgarden/blob/c8c290d13c88cda2737014188cd766106dbdb144/CONTINUITY.md)
records the combined workspace verification.
