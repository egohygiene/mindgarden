---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-06T17:37:20Z'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Finish the offline closeout stack with the public garden reading proof.
  includes:
  - listed-criteria acceptance audit
  - bounded ready integration checkpoints and tested merges
  - synthetic fixtures and exact recovery evidence
  excludes:
  - conversation transcripts
  - duplicated architecture, roadmap, and changelog content
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - README.md
  - AI_CONSTITUTION.md
  - ARCHITECTURE.md
  - SYSTEM.md
  - ROADMAP.md
  - docs/open-issue-coverage.md
  - docs/integration-readiness.md
  - docs/bookmark-cleanup.md
  - docs/drive-capture.md
  - docs/scoped-research.md
  - docs/decisions/README.md
  - docs/acceptance-reconciliation.md
  - docs/bookmark-pilot.md
  - docs/evidence/integration-readiness-qualification.json
  - docs/local-garden-visit.md
  - docs/mindgarden-studio.md
  - experiments/next-rendering/README.md
  - docs/garden-brief.md
  - examples/mock-garden/manual-sweep.md
  - docs/studio-codex.md
  - docs/studio-assistant-pilot.md
  - docs/studio-model-connections.md
  - docs/studio-chatgpt-consent.md
  - docs/consumer-journey.md
  - docs/extraction-producers.md
  - docs/private-routing.md
  - docs/compaction-retention.md
  - docs/evidence/bookmark-incremental-replay.json
  - docs/adr-projections.md
  - docs/offline-closeout-sprint.md
  - docs/rendered-closeout-evidence.md
work:
  objective: Finish the offline closeout stack with the public garden reading proof.
  success_conditions:
  - Complete bounded synthetic checkpoints with exact evidence and explicit review authority.
  - Preserve Python/v0, original sources, live scope enforcement and proposed ADR status.
  - Keep real inputs/credentials outside the repository and report unavailable live/private contracts honestly.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#17
    url: https://github.com/egohygiene/mindgarden/issues/17
  next:
    kind: action
    id: review-offline-closeout-stack
    description: 'Review drafts #179 through #185 in order. Start with the combined test record and the original and corrected
      fictional booklet from the Studio walkthrough.'
    readiness: ready
    references:
    - docs/offline-closeout-sprint.md
    - docs/rendered-closeout-evidence.md
    - docs/studio-assistant-pilot.md
    depends_on: []
state:
  base:
    revision: 151c617e508932917e8971016ac2e429e48e6403
    ref: refs/heads/test/164-offline-studio-chat
    verified_at: '2026-12-06T17:37:20Z'
  candidate:
    branch: fix/17-public-garden-reading
    revision: 3a37a210595e0fe943e0da78a1a29a481fd22fa3
    pull_request:
      provider: github
      id: egohygiene/mindgarden#185
      url: https://github.com/egohygiene/mindgarden/pull/185
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-06T17:37:20Z'
    default_branch_revision: 410e038a693e94568c2e4e1b4c14d5d08abd5232
    issue_state: open
    pull_request_state: draft
    notes: "Offline closeout draft stack #179 \u2192 #180 \u2192 #181 \u2192 #182 \u2192 #183 \u2192 #184 \u2192 #185.\
      \ Main includes #178."
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-06T17:37:20Z'
  reviewed_by: codex
  evidence:
  - command: python3.12 scripts/site_browser_check.py --workspace <workspace> --renderer <pinned-quartz> --npm-cache <npm-cache>
      --axe-script <axe> --chromium /usr/bin/chromium --variant small --variant alternate
    outcome: passed
    notes: 26 total axe audits with zero violations/incomplete and each 60-file rendered artifact rebuilt identically
      at the final runtime revision.
    observed_at: '2026-12-06T17:37:20Z'
  - command: npm --prefix web run build && npm --prefix web test && PYTHONPATH=src python scripts/check_studio_assistant_browser.py
      --chromium /usr/bin/chromium --axe <axe> && PYTHONPATH=src python scripts/check_studio_scope_browser.py --chromium
      /usr/bin/chromium
    outcome: passed
    notes: 11 web tests and combined chat/booklet and three scope cases in Chromium passed.
    observed_at: '2026-12-06T17:37:20Z'
  - command: PYTHONPATH=src python -m unittest <combined-set-in-docs/offline-closeout-sprint.md> -q
    outcome: passed
    notes: 120 tests on Python 3.12 and 83 on 3.13 at 2968c09. The updated title CSS and derived proofs passed separate checks.
    observed_at: '2026-12-06T17:37:20Z'
  - command: python -m build --sdist --wheel --no-isolation --outdir <dist>
    outcome: passed
    notes: Fresh local --no-index wheel install, v0 CLI/library checks and source compile passed. Existing Vite missing-asset
      warning remains.
    observed_at: '2026-12-06T17:37:20Z'
  - command: PYTHONPATH=src python -m unittest tests.test_site.SiteTests.test_table_of_contents_controls_the_rendered_list
      tests.test_site.SiteTests.test_native_static_links_keep_canonical_routes_and_url_boundaries tests.test_site.SiteTests.test_tag_landmark_contains_external_renderer_listing
      tests.test_site.SiteTests.test_auxiliary_canonical_metadata_excludes_unavailable_pages_from_indexing tests.test_site.SiteTests.test_offline_demo_matches_committed_proof_and_preserves_occupied_workspaces
      tests.test_portal.PortalTests.test_clean_synthetic_proof_matches_golden_and_retains_occupied_workspace tests.test_reading_journey
      -q
    outcome: passed
    notes: Final title layout and its affected canonical and reading proofs. The sprint report includes cross-interpreter
      results.
    observed_at: '2026-12-06T17:37:20Z'
  environment_limitations:
  - Neutral-theme contrast and reflow, manual WCAG and native screen readers, hosted adoption, live account and private
    capture, and the shared Decisions presentation findings remain open.
  - Hosted workflow results are verified separately.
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

Finish the offline closeout stack with the public garden reading proof.

## Resume protocol

Refresh GitHub before acting. Review [Draft #185](https://github.com/egohygiene/mindgarden/pull/185) and its exact local evidence.

## Current objective and success conditions

Advance the approved offline closeout work for #17, preserving existing public and private authority.

## State snapshot

Main `410e038` contains the merged Studio Diagnostics panel. Draft #185 on `fix/17-public-garden-reading` has functional revision `3a37a21`.

## Completed and material changes

Repair native static links, tag result landmarks, canonical metadata, accessible controls, and branded large-text mobile reading through the pinned Quartz adapter.

## Validation and review evidence

The combined Python slice passed 120 cases on 3.12 and 83 on 3.13 before the title CSS update. Exact updated branded layouts passed 26 axe audits. The combined Studio replay, 11 web tests, fresh wheel v0 smoke checks and pinned bookmark receipt passed.

## Blockers, risks, unknowns, and deferred work

Neutral-theme contrast and reflow, manual WCAG and native screen readers, hosted adoption, live account and private capture, and the shared Decisions presentation findings remain open.

## Next dependency-ready work

Review drafts #179 through #185 in order. Start with the combined test record and the original and corrected fictional booklet from the Studio walkthrough.

## Parallel changes and reconciliation

Review the stack in order #179 → #180 → #181 → #182 → #183 → #184 → #185. The combined checkout for this checkpoint is `fix/17-public-garden-reading`.

## Privacy and redaction

The branch uses synthetic fixtures and public contract inputs. Personal and secret material stays outside the repository.

## Handoff update protocol

Record the branch, PR, functional commit, exact tests, remaining acceptance and next operation. Refresh live state before acting.

## Compaction and supersession

The [coverage ledger](docs/open-issue-coverage.md) retains the earlier evidence, open criteria and every previous draft in this batch.
