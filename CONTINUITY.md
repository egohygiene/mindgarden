---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-23T23:36:38+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Verify private repeat-capture bookmark review for issue 48.
  includes:
  - bounded inspection of two linked verified Mindcap bookmark ZIPs
  - exact before and after evidence, private pages, and stale continuation rejection
  - proof against synthetic upstream captures and an installed Mindgarden CLI
  excludes:
  - owner-selected Chrome profile capture or browser changes
  - reuse of prior cleanup approvals across snapshots
  - Akashic intake, publication, and public deployment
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
  objective: Present only changed bookmark records for repeat inspection while preserving original captures and review authority.
  success_conditions:
  - Verify and bind the exact prior and current snapshots, catalog, and policy.
  - Show additions, revisions, and missing observations with exact evidence in a bounded queue.
  - Reject ambiguous identities, changed coverage, stale continuations, and attempted review or publication via the queue.
  - Reproduce the queue with the pinned upstream producer and keep both originals byte-identical.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#48
    url: https://github.com/egohygiene/mindgarden/issues/48
  next:
    kind: action
    id: review-bookmark-change-queue
    readiness: ready
    description: Review draft 227 and verify the merged tree on approval. Qualify one owner-selected private capture and manual import when authorized. Record remaining public contracts and review reuse in issue 213.
    references:
    - https://github.com/egohygiene/mindgarden/pull/227
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/bookmark-pilot.md
    - docs/evidence/bookmark-incremental-replay.json
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89
    verified_at: '2026-12-23T23:36:38+00:00'
  candidate:
    branch: feature/48-incremental-bookmark-review
    revision: 209bfeed5b40bbb4de5b9f8d44064645e4de624b
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#227
      url: https://github.com/egohygiene/mindgarden/pull/227
  live:
    status: verified
    observed_at: '2026-12-23T23:36:38+00:00'
    default_branch_revision: 8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89
    issue_state: open
    pull_request_state: draft
    notes: GitHub reported zero Actions runs. Issue 48 remains open for native local acceptance and external contracts.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-23T23:36:38+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      PYTHONPATH=src python -B -m unittest tests.test_bookmark_changes
      tests.test_bookmarks tests.test_captured_bookmarks tests.test_captured_source
      tests.test_package -q
    outcome: passed
    notes: From clean source archives of 209bfee, 37 tests passed on Python 3.12.14 (21.800s) and on Python 3.13.5 (21.628s), with zero skips.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: >-
      python -B experiments/capture_handoff/incremental_replay.py
      --mindcap-checkout "$MINDCAP_CHECKOUT" --akashic-checkout "$AKASHIC_CHECKOUT"
    outcome: passed
    notes: Python 3.12.14 and Node 24.19.0 reproduced the committed JSON receipt byte-for-byte. The synthetic pair showed one addition, one title change, one missing row, and two unchanged records.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: >-
      PYTHONPATH=src python -B -m pytest -q -p no:cacheprovider
      tests/test_chrome_bookmark_incremental.py tests/test_source_bundle.py
    outcome: passed
    notes: Mindcap 4c1b3e7 passed 36 tests on Python 3.12.14.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: node --test test/bookmark-intake.test.mjs test/bookmark-freshness.test.mjs
    outcome: passed
    notes: Akashic 37c0573 passed 18 offline parser and freshness tests on Node 24.19.0.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: python -B -m build --wheel --no-isolation --outdir ../wheels
    outcome: passed
    notes: The clean 209bfee checkout built with Python 3.12.14, build 1.3.0, and setuptools 80.9.0. A fresh environment installed the wheel using uv pip install --offline --no-deps.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: >-
      mindgarden bookmarks --classification personal --input-format captured-source-bundle
      --input "$fixture/current.zip" --compare-to "$fixture/previous.zip"
      --catalog "$fixture/catalog.json" --inspect --plan-file "$fixture/changes.json"
    outcome: passed
    notes: The offline installed CLI ran with PYTHONPATH unset and returned exactly one title change and one unchanged row. The page had mode 0600.
    observed_at: '2026-12-23T23:36:38+00:00'
  - command: >-
      ruff check src/mindgarden/adapters/captured_source.py src/mindgarden/application/bookmark_changes.py
      src/mindgarden/application/bookmarks.py experiments/capture_handoff/incremental_replay.py
      tests/test_bookmark_changes.py
    outcome: passed
    notes: Ruff 0.15.22, continuity schema validation, and git diff --check passed.
    observed_at: '2026-12-23T23:36:38+00:00'
  environment_limitations:
  - Synthetic inputs and offline tests. A native Chrome import and the real selected profile still need explicit owner approval.
  - Snapshot v1 has observed profile coverage only. A missing row carries earlier evidence and leaves source and review decisions intact.
  - Akashic issues 174, 175, and 176 own the public handoff contracts.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fixtures and synthetic evidence receipts were used.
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

[Draft #227](https://github.com/egohygiene/mindgarden/pull/227) follows
[merged #226](https://github.com/egohygiene/mindgarden/pull/226).
[Repeat review](docs/bookmark-pilot.md#review-a-repeat-capture) shows how to
inspect a later capture against its verified predecessor. A page shows changed
rows and exact before/after evidence. The continuation digest binds the pair,
catalog, and policy. The pinned upstream replay retains both captures and
reproduces the exact inspected and reviewed output.

## Resume

Review #227 and verify the merged tree on approval. The existing approved
cleanup workflow still owns new exports. Use [#48](https://github.com/egohygiene/mindgarden/issues/48)
and [#213](https://github.com/egohygiene/mindgarden/issues/213) for the
owner-selected private browser proof, reuse of unchanged dispositions,
and the accepted Akashic intake and projection.
