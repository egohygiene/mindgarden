---
schema_version: aether.repository-continuity/v1
repository:
  id: egohygiene/mindgarden
  visibility: public
  default_branch: main
  continuity_path: CONTINUITY.md
document:
  status: active
  updated_at: '2026-12-21T23:42:46+00:00'
  max_bytes: 16384
  max_lines: 240
  stale_reason: null
  superseded_by: null
scope:
  purpose: Qualify the optional reviewed-memory candidate comparison and preserve local recovery as the next engineering
    checkpoint.
  includes:
  - reviewed memory evaluation
  - disposable lexical retrieval evidence
  - local lifecycle and provenance checks
  excludes:
  - real private corpus or credentials
  - hosted workflow execution
  - production memory provider adoption
  precedence:
  - user-and-runtime-instructions
  - scoped-repository-instructions
  - live-repository-and-work-tracker-state
  - canonical-repository-sources
  - continuity-checkpoint
  canonical_sources:
  - AGENTS.md
  - ROADMAP.md
  - docs/assistant-memory.md
  - docs/evaluations/reviewed-memory.md
  - docs/open-issue-coverage.md
work:
  objective: 'Finish the bounded #207 comparison with actual Basic Memory runtime observations, preserved Mindgarden
    authority, and a keep recommendation.'
  success_conditions:
  - Reproduce the versioned synthetic comparison.
  - Record verified and unverified candidate capabilities without adopting an external backend.
  active_issue:
    provider: github
    id: egohygiene/mindgarden#207
    url: https://github.com/egohygiene/mindgarden/issues/207
  next:
    kind: action
    id: review-memory-comparison
    readiness: ready
    description: 'Review the completed #207 evaluation. Continue with #45 process-interruption recovery for the
      local vault staging path, followed by #46 and #47 as their gates allow.'
    references:
    - https://github.com/egohygiene/mindgarden/issues/207
    - https://github.com/egohygiene/mindgarden/issues/45
    - docs/evaluations/reviewed-memory.md
    depends_on: []
state:
  base:
    ref: refs/heads/main
    revision: a2d86918d9fe6c86a99a068463a626bfe144a8bd
    verified_at: '2026-12-21T23:42:46+00:00'
  candidate:
    branch: experiment/207-reviewed-memory
    revision: 623154bd792f276ce41f63b95b49ff8ab9a5c10b
    pull_request:
      provider: github
      id: egohygiene/mindgarden#218
      url: https://github.com/egohygiene/mindgarden/pull/218
    handoff_state: ready-for-review
  live:
    status: verified
    observed_at: '2026-12-21T23:42:46+00:00'
    default_branch_revision: a2d86918d9fe6c86a99a068463a626bfe144a8bd
    issue_state: open
    pull_request_state: draft
    notes: The comparison is complete for review. No canonical store or ADR status was changed.
  parallel_changes: []
review:
  status: partial
  reviewed_at: '2026-12-21T23:42:46+00:00'
  reviewed_by: Codex with independent review
  evidence:
  - command: PYTHONPATH=src python -m unittest tests.test_memory tests.test_memory_validity -q
    outcome: passed
    observed_at: '2026-12-21T23:42:46+00:00'
    notes: 17 tests passed on 3.12.14 in 57.315s and 17 on Python 3.13.5 in 61.841s.
  - command: PYTHONPATH=src python3.12 experiments/reviewed_memory/baseline.py --workspace-parent <synthetic-scratch>
    outcome: passed
    observed_at: '2026-12-21T23:42:46+00:00'
    notes: Python 3.12 and 3.13 produced identical decisions and references after excluding timings. Eight exact
      citations and seven lifecycle cases.
  - command: python3.12 experiments/reviewed_memory/basic_memory_probe.py --upstream <pinned-upstream> --corpus
      experiments/reviewed_memory/corpus.json --scratch-directory <synthetic-scratch>
    outcome: passed
    observed_at: '2026-12-21T23:42:46+00:00'
    notes: Native isolated CLI replay. The exported copy and search reference did not satisfy Mindgarden adoption
      requirements. Raw case results are preserved in the receipt.
  - command: python -m experiments.reviewed_memory.check_comparison
    outcome: passed
    observed_at: '2026-12-21T23:42:46+00:00'
    notes: Verified both receipts against the exact fixture, complete query/lifecycle inventories, and published
      result memberships.
  - command: ruff check experiments/reviewed_memory && ruff format --check experiments/reviewed_memory && git diff
      --check
    outcome: passed
    observed_at: '2026-12-21T23:42:46+00:00'
    notes: Evaluation source lint, format and diff checks passed locally.
  environment_limitations:
  - One bounded Linux fixture. gbrain was inspected at its pinned source revision. No generated answers, hosted
    workflows, or private corpus were evaluated.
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

## Reviewed-memory evaluation

[Draft #218](https://github.com/egohygiene/mindgarden/pull/218) carries the full bounded evaluation for [#207](https://github.com/egohygiene/mindgarden/issues/207). The fixed corpus has 12 synthetic notes, ten retrieval cases and seven lifecycle cases. The evaluation retains Mindgarden's reviewed-memory workflow and uses the native Basic Memory CLI only on disposable copies. gbrain remains a source review without a runtime claim. See the [comparison, receipts and reproduction commands](docs/evaluations/reviewed-memory.md).

The tests and runtime probes ran locally. No private archive, model provider, or production store was used. [#42](https://github.com/egohygiene/mindgarden/issues/42) retains architectural authority. [#213](https://github.com/egohygiene/mindgarden/issues/213) retains the other owner and verification gates.

## Resume

Review the #207 comparison, then take [#45](https://github.com/egohygiene/mindgarden/issues/45) through a synthetic separate-process interrupted write and same-digest recovery. Keep the private pilot under #20 and the retention and shared surface gates under #46 and #47.
