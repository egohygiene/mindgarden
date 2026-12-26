---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-26T14:12:23+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the local Codex turn protocol and record the remaining Studio and bookmark
    acceptance.
  includes:
  - isolated native version, schema, handshake, and ephemeral thread preflight
  - freshly approved fictional disclosure, bounded stdio stream, interruption, and recovery
  - independent bookmark import and reviewed Drive Studio proofs
  excludes:
  - signed-in Codex account, live model submission, and host credential handling
  - private Google or Chrome sources and Akashic publication
  - new production provider enablement or ratification of proposed decisions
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
  - docs/studio-codex.md
  - docs/studio-assistant-pilot.md
  - docs/bookmark-pilot.md
work:
  objective: Verify the supported protocol shape and the isolated fictional execution boundary
    before a live Studio qualification.
  success_conditions:
  - Check the pinned native runtime without exposing a real account or introducing model egress.
  - Bind the fictional payload to fresh review, correlate text and terminal events, and replay
    cancellation.
  - Keep exact citations local and stop after revocation, unsupported requests, or exceeded
    limits.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#163
    url: https://github.com/egohygiene/mindgarden/issues/163
  next:
    kind: action
    id: qualify-signed-in-codex-host
    readiness: blocked
    description: Select a supported and isolated signed-in host, confirm eligible account
      and billing, and approve exact fictional disclosure. Integrate the qualified turn runner
      and browser cancellation, then exercise live stream, citation, interruption and recovery.
    references:
    - https://github.com/egohygiene/mindgarden/pull/237
    - https://github.com/egohygiene/mindgarden/issues/163
    - https://github.com/egohygiene/mindgarden/issues/213
    - docs/studio-codex.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: 11aa6fbe2c62268208cd9cdaeb2385fc2f574526
    verified_at: '2026-12-26T14:12:23+00:00'
  candidate:
    branch: feature/163-codex-runtime-preflight
    revision: 1778eb54eeb31b097b184a6e39436a9727db6052
    handoff_state: ready-for-review
    pull_request:
      provider: github
      id: egohygiene/mindgarden#237
      url: https://github.com/egohygiene/mindgarden/pull/237
  live:
    status: verified
    observed_at: '2026-12-26T14:12:23+00:00'
    default_branch_revision: 11aa6fbe2c62268208cd9cdaeb2385fc2f574526
    issue_state: open
    pull_request_state: draft
    notes: 'Reconciled with main after #236. This draft retains its original scoped verification
      evidence. Issue #213 tracks live acceptance.'
  parallel_changes:
  - provider: github
    id: egohygiene/mindgarden#238
    url: https://github.com/egohygiene/mindgarden/pull/238
review:
  status: partial
  reviewed_at: '2026-12-26T10:19:54+00:00'
  reviewed_by: Codex with independent native replay verification
  evidence:
  - command: PYTHONPATH=src python -B -m unittest -q experiments.codex_turn.test_protocol
      tests.test_codex_app_server_probe tests.test_studio_codex tests.test_assistant_provider_contract
      tests.test_studio_assistant
    outcome: passed
    notes: All 35 focused cases passed on Python 3.12.14 (241.101s) and Python 3.13.5 (230.271s).
      An initial wire-budget replay exceeded a short test deadline. The final run separated
      timeout from size-limit checks.
    observed_at: '2026-12-26T10:19:54+00:00'
  - command: python -B -S scripts/check_codex_app_server.py --codex /opt/codex/bin/codex --expected-version
      0.159.0-alpha.3 --turn-preflight
    outcome: passed
    notes: Both interpreters produced the same native proof, with the schema SHA-256 d862dc8a6fdcda2f386c43d246b05c5007f3bbfc16400ff3cac3780300833041,
      empty ephemeral thread, no account check, no connection, and zero model calls.
    observed_at: '2026-12-26T10:19:54+00:00'
  - command: ruff check experiments/codex_turn scripts/check_codex_app_server.py tests/test_codex_app_server_probe.py
      && git diff --check
    outcome: passed
    notes: Ruff 0.15.22 and diff checks passed locally.
    observed_at: '2026-12-26T10:19:54+00:00'
  environment_limitations:
  - The native probe used a network-disabled Linux namespace. The pinned read-only schema
    has no explicit restricted read-root field. The tool stream uses a scripted child and
    fictional content.
  - Studio still requires a qualified signed-in runtime and an approved exact source disclosure.
    Private Drive and Chrome profile selection and accepted Akashic contracts have separate
    owners.
privacy:
  classification: public-repository
  contains_sensitive_data: false
  redactions:
  - Only authored fictional records, synthetic process frames, and public verification metadata.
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

## Codex turn protocol and Studio acceptance

[Draft #237](https://github.com/egohygiene/mindgarden/pull/237) checks the
pinned native Linux runtime without credentials and rehearses bounded text
and interruption over a fictional stdio process. The runtime's read-only
schema lacks the explicit read-root field used by the newer documentation.

[Draft #236](https://github.com/egohygiene/mindgarden/pull/236) verifies
the selected fictional Drive capture and refresh through Studio's reviewed
evidence, context and PDF. [Merged #235](https://github.com/egohygiene/mindgarden/pull/235)
tightens private bookmark import screening after [merged #234](https://github.com/egohygiene/mindgarden/pull/234).
Each draft can be reviewed against main independently.

## Resume

Review the three local proofs through [#213](https://github.com/egohygiene/mindgarden/issues/213).
The [Codex guide](docs/studio-codex.md) records host and account qualification
for the live turn. The actual selected Drive and native Chrome gates stay
in the owner workspace. Akashic owns the accepted public handoff.

The integrated base includes [the private import boundary (#235)](https://github.com/egohygiene/mindgarden/pull/235), [the mapped Drive and Studio replay (#236)](https://github.com/egohygiene/mindgarden/pull/236). See [issue coverage](docs/open-issue-coverage.md) for remaining live checks. No account access or publication is implied.
