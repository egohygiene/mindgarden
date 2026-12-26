---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T14:22:06+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify Gemini Developer API and ChatGPT plan connector setup for issue 166.
  includes:
  - official API setup, plan and project boundaries, and supported disconnect behavior
  - actual adapter payloads through simulated local HTTP and per-connection approval isolation
  - Studio Models and provider-free retrieval and booklet regression checks
  excludes:
  - owner credentials, private Garden disclosure, and live model calls
  - the signed-in Codex prerequisite and live exact-citation provider switch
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
  - docs/studio-model-connections.md
  - docs/studio-chatgpt-consent.md
work:
  objective: Leave the supported connector paths ready for a later owner-account session.
  success_conditions:
  - Verify both HTTP adapters transmit the same approved fictional prompt using independent
    credentials and approval.
  - Discard in-flight replies from a reset connection without invalidating another provider's
    approvals.
  - Keep provider-free exact retrieval and the reviewed booklet available.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#213
    url: https://github.com/egohygiene/mindgarden/issues/213
  next:
    kind: action
    id: review-provider-conformance
    readiness: ready
    description: Review draft 238. At the later owner session, qualify the selected Gemini
      Developer API project and eligible ChatGPT plan on the Willow fixture. After the signed-in
      Codex prerequisite, qualify the scoped live switch and interruption.
    references:
    - https://github.com/egohygiene/mindgarden/pull/238
    - https://github.com/egohygiene/mindgarden/issues/166
    - https://github.com/egohygiene/mindgarden/issues/213#selected-source-and-context-workflow
    - docs/studio-model-connections.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: acf2c87c857f66376db76ae1ab3ee0b73d306ec9
    verified_at: '2026-12-26T14:22:06+00:00'
  candidate:
    branch: feature/166-provider-conformance
    revision: e706e98c3f79ab0b540c49b5a0fd95d1462ac14f
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#238
      url: https://github.com/egohygiene/mindgarden/pull/238
  live:
    status: verified
    observed_at: '2026-12-26T14:22:06+00:00'
    default_branch_revision: acf2c87c857f66376db76ae1ab3ee0b73d306ec9
    issue_state: open
    pull_request_state: draft
    notes: 'Reconciled with main after #237. This draft retains its original scoped verification
      evidence. Issue #213 tracks live acceptance.'
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-26T11:35:30+00:00'
  reviewed_by: Codex with independent provider reference and loopback verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q tests.test_model_lab tests.test_studio_model_routes
      tests.test_studio_model_http tests.test_studio_chatgpt tests.test_studio_provider_conformance
      tests.test_studio_chatgpt_login tests.test_studio_chatgpt_visit tests.test_assistant_provider_contract
      tests.test_studio_private_booklet
    outcome: passed
    notes: All 67 cases passed on Python 3.12.14 (137.832s) and 3.13.5 (130.369s). The loopback
      proof exercises both actual request serializers and response parsers, switch and reauthorization.
      The fixture assistant and private booklet cases verify the provider-free boundary.
    observed_at: '2026-12-26T11:35:30+00:00'
  - command: npm --prefix web ci --offline --no-fund --audit=false && npm --prefix web run
      build && npm --prefix web test
    outcome: passed
    notes: The locked Studio build and all 12 frontend tests passed.
    observed_at: '2026-12-26T11:35:30+00:00'
  - command: python3.12 -B scripts/check_studio_model_browser.py --chromium /usr/bin/chromium
      --axe "$axe_bundle"
    outcome: passed
    notes: The offline Models and Diagnostics browser proof with axe passed at 1440 and 390
      pixels.
    observed_at: '2026-12-26T11:35:30+00:00'
  - command: ruff check src/mindgarden/application/model_lab.py tests/test_model_lab.py tests/test_studio_provider_conformance.py
      && git diff --check
    outcome: passed
    notes: Scoped Ruff 0.15.22 and diff checks passed.
    observed_at: '2026-12-26T11:35:30+00:00'
  environment_limitations:
  - The proof uses fictional inputs, synthetic account tokens, and loopback transport. Gemini
    returns finished JSON and the ChatGPT plan adapter collects a completed stream.
  - The Stop waiting control ends the browser wait. The owner-session provider checks and
    the composed live interruption and citation acceptance remain in issue 213.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fictional prompts, synthetic provider responses, and public verification
    metadata.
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

## Gemini and ChatGPT connector qualification

[Draft #238](https://github.com/egohygiene/mindgarden/pull/238) exercises both
existing cloud adapters with the same fictional approval and validates
connection resets. The [operator guide](docs/studio-model-connections.md)
records the official setup, account limits, and disconnect controls.

## Resume

Review the draft. Use the [rolling checklist](https://github.com/egohygiene/mindgarden/issues/213#selected-source-and-context-workflow)
for the owner-selected Gemini project and ChatGPT plan tests. The composed
streaming and exact citation switch follows the qualified signed-in Codex
journey. The previous [bookmark checkpoint](https://github.com/egohygiene/mindgarden/blob/2c7b1adfd1ccb935e164c5191011ec9b35026017/CONTINUITY.md)
retains its original evidence.

The integrated base includes [the private import boundary (#235)](https://github.com/egohygiene/mindgarden/pull/235), [the mapped Drive and Studio replay (#236)](https://github.com/egohygiene/mindgarden/pull/236), [the isolated Codex probe (#237)](https://github.com/egohygiene/mindgarden/pull/237). See [issue coverage](docs/open-issue-coverage.md) for remaining live checks. No account access or publication is implied.
