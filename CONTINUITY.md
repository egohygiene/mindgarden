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
  purpose: Connect mapped fictional capture and refresh with Studio citations and
    a reviewed booklet.
  includes:
  - reviewed connector status and exact source evidence
  - eight matched citations across local note, context and booklet
  - stale booklet and revoked session denial
  excludes:
  - live Google account capture and owner-selected private records
  - signed-in Codex and second-provider qualification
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
work:
  objective: Connect mapped fictional capture and refresh with Studio citations and
    a reviewed booklet.
  success_conditions:
  - Retain exact reviewed evidence across the fictional capture refresh.
  - Match the note, context package and reviewed booklet citations.
  - Deny stale booklet outputs and revoked connector or evidence access.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#161
    url: https://github.com/egohygiene/mindgarden/issues/161
  next:
    kind: action
    id: review-checkpoint-236
    readiness: ready
    description: Review draft 236. Use the scoped fictional replay alongside the isolated
      Codex preflight, then qualify the separately authorized selected Drive capture
      and signed-in Studio turn.
    references:
    - https://github.com/egohygiene/mindgarden/pull/236
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/studio-assistant-pilot.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 2c7b1adfd1ccb935e164c5191011ec9b35026017
    verified_at: '2026-12-26T10:17:56+00:00'
  candidate:
    branch: feature/161-mapped-studio-journey
    revision: f7f7541d8c65a511d2abd2bdb2e4ba8d0c471543
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#236
      url: https://github.com/egohygiene/mindgarden/pull/236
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
  - command: npm --prefix web ci --offline --no-fund --audit=false && npm --prefix
      web run build
    outcome: passed
    notes: Rebuilt Studio from the locked npm dependencies.
    observed_at: '2026-12-26T10:17:56+00:00'
  - command: python3.12 -B scripts/check_mapped_drive_studio_booklet.py --chromium
      /usr/bin/chromium
    outcome: passed
    notes: The synthetic capture and refresh passed the local Studio API and Chromium
      source status, exact excerpt and booklet journey.
    observed_at: '2026-12-26T10:17:56+00:00'
  - command: python3.13 -B scripts/check_mapped_drive_studio_booklet.py
    outcome: passed
    notes: The ordinary loopback CLI/API path passed without Chromium on Python 3.13.
    observed_at: '2026-12-26T10:17:56+00:00'
  - command: PYTHONPATH=src python3.12 -B -m unittest tests.test_local_web.LocalWebTests.test_connector_status_replays_synthetic_drive_lineage_within_overview_budget
      tests.test_local_web.LocalWebTests.test_authorized_search_detail_context_graph_and_exact_evidence
      tests.test_local_web.LocalWebTests.test_scope_changes_and_revocation_fail_closed
      -q
    outcome: passed
    notes: Three local connector, provenance and revocation regressions passed in
      10.763 seconds.
    observed_at: '2026-12-26T10:17:56+00:00'
  environment_limitations:
  - The fresh capture and rename use an offline fixture provider. Connector status
    reflects the represented cited capture. Owner-approved Google and Codex acceptance
    remains separate.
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

## Reviewed Drive evidence through Studio

[Draft #236](https://github.com/egohygiene/mindgarden/pull/236) proves the fictional mapped Drive capture, refresh, exact Studio citation, bounded context and reviewed booklet with AI off. The selected private capture and the signed-in Codex turn remain #161 acceptance gates.

## Resume

Review draft 236. Use the scoped fictional replay alongside the isolated Codex preflight, then qualify the separately authorized selected Drive capture and signed-in Studio turn.

[Operator guide](docs/studio-assistant-pilot.md) · [Acceptance checklist](https://github.com/egohygiene/mindgarden/issues/213) · [Merged bookmark prefill proof](https://github.com/egohygiene/mindgarden/blob/2c7b1adfd1ccb935e164c5191011ec9b35026017/CONTINUITY.md)
