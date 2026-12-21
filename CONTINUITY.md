---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-21T21:22:17+00:00'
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
    verified_at: '2026-12-21T21:22:17+00:00'
  candidate:
    branch: fix/oldest-issue-closeout
    revision: b108140d6d2fd29d9ce3b60c8f3b81b743798bb7
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#214
      url: https://github.com/egohygiene/mindgarden/pull/214
  live:
    status: verified
    observed_at: '2026-12-21T21:22:17+00:00'
    default_branch_revision: f6284e21c6bb4828ee1fff4271a3d5999c1f3572
    issue_state: open
    pull_request_state: draft
    notes: '#206 is merged. The oldest issue backlog is tracked in #213. #42 remains open for explicit decision
      disposition.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-21T21:22:17+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python scripts/site_browser_check.py --workspace <private-scratch> --renderer <pinned-quartz>
      --npm-cache <prepared-cache> --axe-script <axe-core> --variant small
    outcome: passed
    notes: Pinned renderer 075afd3 and Chromium 151. Branded renderer and portal replay plus independently rerun
      neutral browser case passed 13 automated axe audits each, with zero findings. Real keyboard navigation verified
      graph focus.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_documents tests.test_dependency_builds.DependencyBuildTests.test_reconciliation_validates_prior_manifest_and_compares_exact_entries
      tests.test_site tests.test_release_journey -q
    outcome: passed
    notes: 29 combined tests on functional 444f6ca, in 67.086s on Python 3.12.14 and 63.235s on Python 3.13.5.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: python -m build --sdist --wheel --no-isolation --outdir <local-dist>
    outcome: passed
    notes: A new environment installed mindgarden 0.1.0 with pip --no-index. Installed public v0 validation and
      agent verification passed.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_design tests.test_site tests.test_portal tests.test_release_journey
      tests.test_publication_conformance -q
    outcome: passed
    notes: 43 tests per interpreter on the equivalent public reading and generated fixture patch. 3.12.14 in 338.413s
      and 3.13.5 in 296.093s.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_release_journey tests.test_v1_validation tests.test_federation
      tests.test_store_resync -q
    outcome: passed
    notes: 42 tests on baseline f6284e2, 385.014s on Python 3.12.14 and 375.498s with python3.13 (3.13.5).
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_dependency_builds tests.test_context_dependencies tests.test_routing
      tests.test_routing_dispositions tests.test_routing_lifecycle tests.test_routing_incoming tests.test_routing_transfers
      tests.test_release_journey -q
    outcome: passed
    notes: 55 tests on each Python at equivalent patch 8fb465b. Python 3.12.14 in 349.187s and python3.13 in 310.569s.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_store_resync
      -q
    outcome: passed
    notes: 20 tests per interpreter on equivalent architecture patch ce62b8e. Pinned Hygiene validation and the
      owner composition receipt also passed.
    observed_at: '2026-12-21T21:22:17+00:00'
  - command: python -m compileall -q src scripts tests && git diff --check f6284e2...HEAD
    outcome: passed
    notes: Combined code and test syntax and repository changes passed.
    observed_at: '2026-12-21T21:22:17+00:00'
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

[Draft #214](https://github.com/egohygiene/mindgarden/pull/214) carries the bounded fixes and audit. The functional revision
is `b108140` on the merged `f6284e2` baseline. The deferred tests and
integrations remain alongside their specific owner issues.

The combined runtime passed 29 focused tests per Python and a clean installed-wheel smoke. The pinned Quartz neutral and branded browser paths each passed 13 automated axe audits. The branded portal replay preserved sibling outputs and recovered an interrupted receipt. The native Poppler report and pinned ADR owner report matched their committed receipts.

## Resume

Review the local closeout fixes and the #213 checklist. Continue the selected private workflow through #86, #87 and the existing #162 review. Resolve architecture dispositions in #42 with the decision owners.

Read [the audit ledger](docs/open-issue-coverage.md) for the original issue
evidence and [the datastore roadmap](docs/datastore-resync-roadmap.md) for the
selected private indexing checkpoint. The synthetic #206 proof is merged.
Keep real credentials, configuration and original sources outside this repository.
