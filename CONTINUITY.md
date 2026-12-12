---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-12T20:04:26.313817Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify selected-source JSON/SQLite refresh and clean rebuild, then reconcile remaining issues
    before a bounded private resync.
  includes:
  - composed synthetic source-to-JSON/SQLite resync
  - current issue acceptance and dependency roadmap
  - retained originals and clean rebuild evidence
  excludes:
  - real private corpus or credentials
  - production provisioning or deployment
  - automatic relationship discovery
  - new polish issues
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - README.md
  - ROADMAP.md
  - docs/datastore-resync-roadmap.md
  - docs/store-resync-checkpoint.md
  - docs/query-stores.md
  - docs/private-pilot.md
  - docs/open-issue-coverage.md
  - docs/evidence/store-resync-qualification.json
work:
  objective: Qualify selected-source JSON/SQLite refresh and clean rebuild, then reconcile remaining issues
    before a bounded private resync.
  success_conditions:
  - Reuse existing source-vault, JSON and optional SQLite; no new engines.
  - Prove changed capture, renewed authority, stale-view refusal, parity and clean recovery.
  - Map actual remaining acceptance without inventing private-pilot gates for finite fictional children.
  - Keep operator review and actual private configuration separate.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#87
    url: https://github.com/egohygiene/mindgarden/issues/87
  next:
    kind: action
    id: review-indexing-resync-checkpoint
    description: 'Review draft #206 and the roadmap. Decide the existing #162 fictional proposal and links,
      then select bounded authorized private inputs for the local pilot.'
    readiness: ready
    references:
    - docs/store-resync-checkpoint.md
    - docs/datastore-resync-roadmap.md
    - examples/mock-garden/manual-sweep.md
    - https://github.com/egohygiene/mindgarden/pull/206
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 1a2cc33193e9987813a185e61bf1b64f150bc7e6
    verified_at: '2026-12-12T19:59:04.388915+00:00'
  candidate:
    branch: codex/indexing-resync-milestone
    revision: 0aa00a78cc1d5672fe2800be95918504f343cb5c
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#206
      url: https://github.com/egohygiene/mindgarden/pull/206
  live:
    status: verified
    observed_at: '2026-12-12T20:04:26.313817Z'
    default_branch_revision: 1a2cc33193e9987813a185e61bf1b64f150bc7e6
    issue_state: open
    pull_request_state: draft
    notes: 'Initial audit: 34 open issues. #165 closed against its original fictional acceptance; 33 remain.
      Draft #206 contains the composed datastore checkpoint and roadmap. #32 is already closed; #202–#204
      are merged. This candidate is not merged.'
  parallel_changes: []
review:
  status: passed
  reviewed_at: '2026-12-12T19:59:04.388915+00:00'
  reviewed_by: codex with independent review
  evidence:
  - command: PYTHONPATH=src python3.12 -m unittest tests.test_query_store tests.test_query_store_evolution
      tests.test_drive_capture tests.test_drive_review_refresh -q
    outcome: passed
    notes: unchanged-engine baseline; 42 tests in 34.291s
    observed_at: '2026-12-12T19:59:04.388915+00:00'
  - command: python3.13 -m unittest tests.test_store_resync -v
    outcome: passed
    notes: final candidate proof; 3 tests in 88.776s
    observed_at: '2026-12-12T19:59:04.388915+00:00'
  - command: python3.12 -m unittest tests.test_store_resync.StoreResyncTests.test_selected_capture_refresh_and_clean_rebuild_agree
      -v
    outcome: passed
    notes: independent final core proof; 1 tests in 43.989s
    observed_at: '2026-12-12T19:59:04.388915+00:00'
  - command: python3.12 scripts/store_resync_demo.py --workspace <new-synthetic-workspace> --require-source
      --report <new-report.json>
    outcome: passed
    notes: root source-only portable report; portable report reproduced
    observed_at: '2026-12-12T19:59:04.388915+00:00'
  environment_limitations:
  - Fictional selected text sources only; no actual Google account, private corpus or credentials.
  - In-process network/process guards are not host isolation assurance.
  - Logical SQLite backup equality, not physical SQLite bytes or a performance claim.
  - No automatic relationship discovery, new database dependency, policy ratification, release or deployment.
  - Full UI/distribution CI is separate from these targeted local checks.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Private specification locations and personal routing metadata omitted.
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

## Purpose and precedence

Finish the selected source-to-store checkpoint and reconcile the remaining work before adding polish. Current user authority, repository policy and live issue/source evidence precede historical snapshots.

## Completed checkpoint

The synthetic fixture captures three selected text sources, authors two reviewed records and one typed relation, writes/checks JSON, builds/audits SQLite and compares search, graph, backlink and exact citation results. A source revision produces a second capture and renewed session. Stale projections are refused, unchanged inputs reused, originals retained, and restored-vault clean JSON/SQLite logical rebuild matches.

No production API or database dependency changed. The [operator guide](docs/store-resync-checkpoint.md), [portable proof](docs/evidence/store-resync-proof.json) and [qualification](docs/evidence/store-resync-qualification.json) record scope, hashes, commands and actual results.

## Issue reconciliation

The [roadmap](docs/datastore-resync-roadmap.md) maps 34 initially open issues and 33 remaining after closure of [#165](https://github.com/egohygiene/mindgarden/issues/165). Its original fictional booklet scope has merged browser/PDF evidence plus five fresh current-main engine/API tests. No fresh full browser replay or real private pilot is claimed.

[#162](https://github.com/egohygiene/mindgarden/issues/162) still needs operator disposition of the existing fictional proposal and two links. The generator, four tests and relocation demo pass; its receipt correctly remains awaiting human review. A private corpus or RDF engine is not an added gate for that finite child.

## Next dependency-ready work

Review [draft #206](https://github.com/egohygiene/mindgarden/pull/206), then resolve the existing #162 proposal and select private source/configuration scope under #87. Use the supported ordinary personal/offline baseline and the actual policy boundary of the selected corpus. This proof is not configured or populated private stores.

#37 owns consumer freshness and missed-event reconciliation. #205 relationship discovery follows actual store setup/population. Optional vectors, CozoDB, RDF, OpenViking and Studio/provider journeys are not prerequisites for the first selected index milestone.

## Validation and limitations

The final new three-test suite passes on Python 3.13; the final core case passed independently on Python 3.12. The source-only CLI proof reproduces exact portable hashes. The unchanged-engine baseline passes 42 targeted query/Drive cases. Full UI/distribution and hosted checks are separate.

## Privacy and handoff

Use synthetic sources in this public repository. Real originals, credentials, private configuration and corpus receipts stay outside Git. No private data, provider, hosted surface, source move, release or policy ratification was performed.

Update this file and the [coverage ledger](docs/open-issue-coverage.md) after each bounded checkpoint. Use Refs for partial issue work; do not close broad parents from fixture success. Resync actual criterion evidence before another functional batch or new polish.
