---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-22T01:31:58+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Consolidate the remaining Decisions, private vault, and compaction acceptance while preserving local
    evidence.
  includes:
  - caller-owned Decisions preview
  - typed public ADR identity checks
  - vault interruption recovery
  - source-only compaction authorization
  excludes:
  - real private corpus or credentials
  - production publication and hosted workflows
  - ADR ratification and destructive retention
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/43-46-closeout.md
  - docs/adr-projections.md
  - docs/source-vault.md
  - docs/compaction-retention.md
  - docs/open-issue-coverage.md
work:
  objective: 'Finish locally verifiable fixes and carry forward each outstanding owner or private-pilot acceptance
    to #213.'
  success_conditions:
  - Keep exact reviewed source and publication boundaries.
  - Record independent local tests, the browser findings and each live acceptance gate.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-decisions-vault-retention-closeout
    readiness: ready
    description: 'Review draft #220 and verify the merged revision after approval. Resolve the owner-specific issues
      in #213. The selected private pilot remains under #20 and architecture dispositions under #42.'
    references:
    - https://github.com/egohygiene/mindgarden/pull/220
    - https://github.com/egohygiene/mindgarden/issues/213
    - https://github.com/egohygiene/mindgarden/issues/20
    - https://github.com/egohygiene/mindgarden/issues/42
    - docs/43-46-closeout.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 92bb9739c8c84e6f3179d00f809e3535e950e819
    verified_at: '2026-12-22T01:31:58+00:00'
  candidate:
    branch: fix/43-46-closeout
    revision: 47bf0322e72f8f11617fb066b100e6edd7a44f9b
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#220
      url: https://github.com/egohygiene/mindgarden/pull/220
  live:
    status: verified
    observed_at: '2026-12-22T01:31:58+00:00'
    default_branch_revision: 92bb9739c8c84e6f3179d00f809e3535e950e819
    issue_state: open
    pull_request_state: draft
    notes: "The #43\u2013#46 closure is a consolidation. #213 retains all remaining approval, live consumer, platform,\
      \ and private-pilot evidence."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-22T01:31:58+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python3.12 -m unittest tests.test_decisions tests.test_decision_relationships tests.test_portal
      tests.test_local_vault tests.test_vault_recovery tests.test_vault_migration tests.test_storage_adapters tests.test_mixed_vault_workflow
      tests.test_assets tests.test_archive_diagrams tests.test_compaction tests.test_compaction_refresh tests.test_source_compaction
      -q
    outcome: passed
    notes: 122 tests in 278.213s on Python 3.12.14. Same command with python3.13 passed 122 tests in 269.560s.
    observed_at: '2026-12-22T01:31:58+00:00'
  - command: python3.12 scripts/verify_decision_relationships.py --owner-sources <pinned-owner-checkouts> --require-source
      | cmp - tests/fixtures/decisions/owner-proof.json
    outcome: passed
    notes: Byte-for-byte agreement with the native owner receipt. The same command passed with Python 3.13.5.
    observed_at: '2026-12-22T01:31:58+00:00'
  - command: python3.12 scripts/check_decisions_preview_browser.py --owner-sources <pinned-owner-checkouts> --chromium
      /usr/bin/chromium --axe-script <axe-core>/axe.min.js --output-directory <new-private-preview>
    outcome: failed
    notes: Exit 1 for the shared inherited revision label, inferred edge label and three axe landmark rules. 22
      files rebuilt identically. Sibling routes remained byte-exact. No horizontal overflow. Filter, deep link,
      comparison, keyboard and print checks ran locally.
    observed_at: '2026-12-22T01:31:58+00:00'
  - command: python3.12 -m compileall -q src scripts tests && git diff --check 92bb973...HEAD
    outcome: passed
    notes: Integrated syntax and patch checks. No paid or hosted jobs ran.
    observed_at: '2026-12-22T01:31:58+00:00'
  environment_limitations:
  - 'Synthetic local proof only. Authorized publication, private pilot, native-platform/power-loss tests and shared
    runtime acceptance remain in #213.'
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

## Decisions, vault, and retention closeout

[Draft #220](https://github.com/egohygiene/mindgarden/pull/220) includes the bounded local fixes and [acceptance map](docs/43-46-closeout.md) for #43, #44, #45 and #46. Their outstanding requirements are in [#213](https://github.com/egohygiene/mindgarden/issues/213). This is a consolidation and leaves #20 and #42 open for actual pilot and policy acceptance.

The combined local suite passed 122 tests on both supported Python versions. The pinned shared Decisions input proof matched byte-for-byte. The Chromium preview retained 22 identical files, detected no overflow, and reproduced the shared revision, inferred link and landmark findings recorded in #213. Local source vault tests exercised interrupted writes during staging and before and after publishing an immutable object. Source-only compaction now authorizes all exact spans and the aggregate request before opening evidence.

## Resume

Review draft #220, verify the reviewed merge when authorized, and use the [consolidated checklist](https://github.com/egohygiene/mindgarden/issues/213) for owner gates. Keep the pending private pilot and public deployment in their separate approval paths. [Merged #219](https://github.com/egohygiene/mindgarden/pull/219) closed #209 and remains the baseline of this checkpoint.
