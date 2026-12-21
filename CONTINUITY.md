---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-21T21:20:30+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Reconcile the oldest issue queue and verify bounded local fixes for public reading, PDF ingestion and
    projection freshness.
  includes:
  - old issue dispositions
  - local regression verification
  - the remaining acceptance checklist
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
  objective: Reconcile the oldest issue queue and verify bounded local fixes for public reading, PDF ingestion
    and projection freshness.
  success_conditions:
  - 'Preserve all remaining criteria and owners in #213.'
  - Use only synthetic local verification.
  - 'Keep architecture decisions under #42 and distinguish local evidence from hosted qualification.'
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-oldest-issue-closeout
    description: 'Review the local closeout fixes and the #213 checklist. Continue the selected private workflow
      through #86, #87 and the existing #162 review. Resolve architecture dispositions in #42 with the decision
      owners.'
    readiness: ready
    references:
    - https://github.com/egohygiene/mindgarden/issues/213
    - ROADMAP.md
    - docs/open-issue-coverage.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: f6284e21c6bb4828ee1fff4271a3d5999c1f3572
    verified_at: '2026-12-21T21:20:30+00:00'
  candidate:
    branch: fix/oldest-issue-closeout
    revision: 444f6ca0b5f98fdea4d58a6a8fa2d15ca2927e66
    handoff_state: ready-for-review
    pull_request: null
  live:
    status: verified
    observed_at: '2026-12-21T21:20:30+00:00'
    default_branch_revision: f6284e21c6bb4828ee1fff4271a3d5999c1f3572
    issue_state: open
    pull_request_state: not-applicable
    notes: '#206 is merged. The oldest issue backlog is tracked in #213. #42 remains open for explicit decision
      disposition.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-21T21:20:30+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_release_journey tests.test_v1_validation tests.test_federation
      tests.test_store_resync -q
    outcome: passed
    notes: 42 tests on baseline f6284e2, 385.014s on Python 3.12.14 and 375.498s with python3.13 (3.13.5).
    observed_at: '2026-12-21T21:20:30+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_dependency_builds tests.test_context_dependencies tests.test_routing
      tests.test_routing_dispositions tests.test_routing_lifecycle tests.test_routing_incoming tests.test_routing_transfers
      tests.test_release_journey -q
    outcome: passed
    notes: 55 tests on each Python at equivalent patch 8fb465b. Python 3.12.14 in 349.187s and python3.13 in 310.569s.
    observed_at: '2026-12-21T21:20:30+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_store_resync
      -q
    outcome: passed
    notes: 20 tests per interpreter on equivalent architecture patch ce62b8e. Pinned Hygiene validation and the
      owner composition receipt also passed.
    observed_at: '2026-12-21T21:20:30+00:00'
  - command: python -m compileall -q src scripts tests && git diff --check f6284e2...HEAD
    outcome: passed
    notes: Combined code and test syntax and repository changes passed.
    observed_at: '2026-12-21T21:20:30+00:00'
  environment_limitations:
  - 'Focused local checks. Full native/hosted coverage and remaining operator and owner approvals are tracked
    in #213.'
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

## Oldest issue closeout

The [remaining acceptance checklist](https://github.com/egohygiene/mindgarden/issues/213) tracks residual work from
#5, #14, #17, #18, #29, #35, #37, #41. Those issues are closed as consolidated. #42 remains open for
human architecture disposition. The approval statuses of ADRs follow the
existing decision policy.

## Local implementation evidence

`fix/oldest-issue-closeout` carries the bounded fixes and audit. The functional revision
is `444f6ca` on the merged `f6284e2` baseline. The deferred tests and
integrations remain alongside their specific owner issues.

On the baseline, 42 synthetic tests passed on Python 3.12 and 3.13. The routing and projection patch passed 55 tests per interpreter. The PDF regression passed on both interpreters and the native Poppler proof matched its golden. The pinned browser reproduced and then verified the corrected neutral viewport and contrast cases. The final combined check and clean wheel smoke are in progress.

## Resume

Review the local closeout fixes and the #213 checklist. Continue the selected private workflow through #86, #87 and the existing #162 review. Resolve architecture dispositions in #42 with the decision owners.

Read [the audit ledger](docs/open-issue-coverage.md) for the original issue
evidence and [the datastore roadmap](docs/datastore-resync-roadmap.md) for the
selected private indexing checkpoint. The synthetic #206 proof is merged.
Keep real credentials, configuration and original sources outside this repository.
