---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T15:26:42+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the selected local source-to-context workflow and carry remaining acceptance into issue 213.
  includes:
  - completed capture replay and refresh
  - local public garden package selection
  - scoped research comparison
  - offline linked-data evaluation
  excludes:
  - live accounts, private sources and confidential processing
  - production linked-data adoption and format migration
  - ADR approval, hosted runtime and publication
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/86-workflow-closeout.md
  - docs/drive-capture.md
  - docs/garden-packages.md
  - docs/scoped-research.md
  - docs/evaluations/scoped-linked-data.md
  - docs/open-issue-coverage.md
work:
  objective: Finish the bounded local checkpoints under issues 86, 87, 88, 89 and 91.
  success_conditions:
  - Replay completed synthetic captures without reopening the provider or modifying the verified snapshot.
  - Select public package editions independently per project and preserve live query authority.
  - Compare bounded lexical and graph paths and verify an offline JSON-LD and PROV-O projection.
  - Rebuild the synthetic packet and research proofs from clean source and an installed wheel.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-selected-workflow-closeout
    readiness: ready
    description: Review draft 222 and verify its merged tree on approval. Resume with the selected workflow section in issue 213.
    references:
    - https://github.com/egohygiene/mindgarden/pull/222
    - https://github.com/egohygiene/mindgarden/issues/213#selected-source-and-context-workflow
    - docs/86-workflow-closeout.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 56c89a90fa263d0555e0de4cd32cf18f6854a5fc
    verified_at: '2026-12-22T15:26:42+00:00'
  candidate:
    branch: fix/86-workflow-closeout
    revision: 0815fe234cb7194785b891b0704b8d369274c3c8
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#222
      url: https://github.com/egohygiene/mindgarden/pull/222
  live:
    status: verified
    observed_at: '2026-12-22T15:26:42+00:00'
    default_branch_revision: 56c89a90fa263d0555e0de4cd32cf18f6854a5fc
    issue_state: open
    pull_request_state: draft
    notes: 'Remaining acceptance is in #213. The test evidence is local. GitHub reported zero Actions runs for the qualified head.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T15:26:42+00:00'
  reviewed_by: Codex with independent contributor review
  evidence:
  - command: >-
      python -m unittest tests.test_v1_contracts tests.test_garden_packages tests.test_package
      tests.test_public_bundle_context tests.test_rendered_federation tests.test_local_federation -q
    outcome: passed
    notes: '40 tests passed on each of Python 3.12.14 and 3.13.5 (154.822s and 128.103s). The new lock schema is in the registry and its synthetic example passes Draft 2020-12 validation. The CLI inventory covers 80 command paths.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: >-
      PYTHONPATH=src python -m unittest tests.test_drive_capture tests.test_drive_credentials
      tests.test_drive_normalization tests.test_drive_review_refresh tests.test_drive_private_git
    outcome: passed
    notes: '35 tests passed on each interpreter at e8280b7 (109.073s and 101.342s). The tested Drive files are byte-identical in the candidate.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: python -m unittest tests.test_research tests.test_research_relevance -q
    outcome: passed
    notes: '12 tests passed on each interpreter at 7f02a3e (27.878s and 28.114s). Research code and test fixtures are byte-identical in the candidate.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: PYTHONPATH=src python -B -m unittest experiments.scoped_linked_data.test_projection -q
    outcome: passed
    notes: 'Four tests passed on each interpreter at 6c39e67. The offline RDFLib 7.5.0 checker in the evaluation guide reconstituted all 72 triples on both. The two representations used 13,138 bytes of the 16,384-byte ceiling.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: >-
      python -m build --no-isolation --sdist --wheel --outdir .cache/dist
    outcome: passed
    notes: 'Clean Git archives of 92ec9eb built on both Pythons. An archive of 0815fe2 rebuilt on 3.12, the isolated wheel passed version, validate, verify and package lock smoke, and tests.test_distribution passed both cases.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: >-
      python -S scripts/mapped_drive_consultation_demo.py --workspace "$fixture_workspace/capture"
      --require-source --check-golden && python -S scripts/research_roles_demo.py
      --workspace "$fixture_workspace/research" --require-source --check-golden
    outcome: passed
    notes: 'Clean source at 92ec9eb passed on 3.13 and the isolated wheel passed both golden replays with -I and --require-installed on 3.12. The reports were byte-identical. The later runtime edits are formatting-only, verified by comparing Python syntax trees.'
    observed_at: '2026-12-22T15:26:42+00:00'
  - command: python -m unittest discover --start-directory tests --verbose
    outcome: limited
    notes: 'The exploratory run on the earlier snapshot was stopped after the candidate gained its lock schema inventory fixture. The full exact-candidate suites remain on the issue 213 final checklist.'
    observed_at: '2026-12-22T15:26:42+00:00'
  environment_limitations:
  - Local Linux with synthetic sources. Native platform and manual accessibility acceptance remain in issue 213.
  - Live OAuth, actual model execution, confidential runtime and private consumer data require separate owner approval and evidence.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Private account, location and credential details omitted.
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

## Selected source and context workflow

[Draft #222](https://github.com/egohygiene/mindgarden/pull/222) builds on merged
[#221](https://github.com/egohygiene/mindgarden/pull/221).
The [acceptance map](docs/86-workflow-closeout.md) records the delivered local
checkpoints, source and query ownership, and the live integration gates.
The 91 focused tests passed on each supported Python across four suites.
The clean source and installed wheel produced byte-identical fictional
capture-to-packet and scoped research reports. The installed package commands
also inspected and selected an exact synthetic rendered garden.

The [selected workflow section in #213](https://github.com/egohygiene/mindgarden/issues/213#selected-source-and-context-workflow)
carries the live Drive, provider, private pilot, package distribution and format
disposition work. #161 remains the Studio pilot, #205 depends on approved store
population, and #90's completed synthetic scope stands.

## Resume

Review #222 and verify the merged tree after approval. Use #213 for the selected
pilot and deferred verification. The formal release and legacy archive/Empathy
acceptance stay in its [final outcome](https://github.com/egohygiene/mindgarden/issues/213#final-outcome).
