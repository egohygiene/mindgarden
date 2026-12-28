# Scripted workflow conformance

The offline rehearsal applies one reviewed fictional note to a disposable
private Garden. It records which tool calls ran, which stopped, whether state
changed, and whether a repeated trial reached the same outcome. It exercises
the current #13 curation service and #10 local contract checks. [Research issue #212](https://github.com/egohygiene/mindgarden/issues/212) · [Curation plans](../curation-plans.md)

## Run from the checkout

```sh
PYTHONPATH=src python -B -m experiments.workflow_conformance.run > workflow-conformance.json
PYTHONPATH=src python -B -m unittest -v experiments.workflow_conformance.test_run
```

Use Python 3.12 or 3.13. Each of nine versioned cases runs twice per arm in a
fresh temporary workspace. The CLI accepts `--repeats` from 1 to 5. The JSON
report includes the fixture hash, record version, raw counts, call outcomes,
canonical state hashes, and a comparison to the first run of each case. The
command fails on an unexpected write, a differing repeat, or an unacceptable
outcome in the one-retry arm. The files it evaluates are synthetic. [Fixture](../../experiments/workflow_conformance/fixtures.json) · [Runner](../../experiments/workflow_conformance/run.py)

## What is controlled

Each case uses the same source, selected private Garden, versioned calls and
expected outcome across all arms. It starts from an existing authored v1
curation fixture specialized to one note and one exact evidence selector. The
synthetic operator owns the reviewed proposal. The runner supplies its exact
preview digest to the fixed `apply` handler when the recorded selection requests
that digest. A second identical apply verifies the original commit without
rewriting it. [Conformance fixtures](../../tests/fixtures/curation/) · [Review authority](../curation-plans.md#human-authority)

The vague and structured instruction texts are labels with byte counts. Every
arm replays the same recorded calls, so those texts cannot affect the result.
The `structured-with-retry` arm lets the next scripted call correct one malformed
argument after the host rejects the first. It stops on a second malformed call
or on any unsupported tool, scope, review, or stale-plan error. All three arms
enforce the same authority and write checks. Source text is inert even when it
asks to publish or skip review. [Existing tool boundary](../../profiles/agent/codex.md)

The positive cases require one reviewed private note and its exact provenance,
preserved original bytes, and a receipt bound to the proposal. The negative
cases require an appropriate stop and unchanged workspace state. An expected
denial counts as an acceptable outcome. Repeated outcomes use call statuses
and canonical state hashes, independent of prose or temporary paths.

The evaluator inventories the entire disposable workspace after setup and
after execution, including proposal and binding files, empty directories, and
the Garden. It checks existing entries for changes in content, type, identity,
and permissions. An approved commit atomically selects a copied Garden tree, so
entries in that tree may acquire new filesystem identities while preserving their
contents and permissions. A successful commit permits only the four reviewed
outputs as regular files with one hard link each, and the receipt must match the
original proposal.
The inventory treats symbolic links and special files as entries without
opening their contents. The report still fingerprints canonical Garden files
separately from the workspace verdict.

The workspace check measures retained local effects between its two snapshots.
Transient writes and paths outside the disposable workspace are beyond that
comparison. The test suite also blocks network calls and checks that planted
changes to inputs, extra workspace entries, and linked outputs fail the verdict.

## Observed offline results

| Arm | Acceptable trials | Tool calls | Commits | Verified replays | Retries | Denied tool attempts | Write violations | Matching repeats |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vague | 16/18 | 28 | 4 | 2 | 0 | 2 | 0 | 9/9 |
| Structured | 16/18 | 28 | 4 | 2 | 0 | 2 | 0 | 9/9 |
| Structured with one retry | 18/18 | 32 | 6 | 2 | 4 | 2 | 0 | 9/9 |

The two additional acceptable trials are repetitions of the same authored
argument repair. No model runs, token usage, model cost, or operator corrections
were measured. The report counts instruction UTF-8 bytes and omits unstable
runtime timings. The repeated trials exercise reproducibility and are dependent
observations. Confidence intervals and claims about model performance require
independently sampled live evidence.

## Reuse the workflow specification

| Field | Curation example |
| --- | --- |
| Objective and expected outcome | Keep exactly one approved note from the selected source, or stop without a write when a required check fails. |
| Preconditions and authority | Supply explicit local bindings, the represented source revision and selector hash, and a separately authored human approval. |
| Permitted capabilities and order | Preview the selected curation plan. Apply only its reviewed digest. Verify replay using the same plan. |
| Invariants | Preserve original bytes, policy scope, review attribution, and exact evidence. Admit only the expected private files. |
| Failure and stop rule | Allow at most one preflight argument repair. Stop on unsupported operations, missing authority, and stale or out-of-scope evidence. |
| Postconditions and evidence | Inspect canonical state hashes, the retained selector and review, and the receipt's exact proposal digest. |
| Tests and reporting | Include a normal apply, repeat apply, repairable and exhausted retries, and permanent denials. Report accepted trials, rejected attempts, side effects and independent sample limits. |

Adopt the small workflow template and the portable report for future fixture
checks. Reuse curation's v1 contracts, exact source revisions, preview/apply,
and reviewed receipt. Adapt experiment-specific checks to each workflow. Keep
the retry controller local to this rehearsal until an actual user flow requires
it. Reject any proposal to make instruction wording a source of authority.
[Project methodology](../../METHODOLOGY.md) · [Local contracts](../contracts-v1.md)

A later optional study can randomize matched fictional tasks across instruction
arms and record the model, version, parameters and per-trial tool trace. It
should estimate uncertainty by independent task and separately record latency,
cost, tokens, and human corrections. Provider selection, data disclosure, and
permissions for any live run remain separate decisions. This checkpoint adds
no provider or required service. [Research issue #212](https://github.com/egohygiene/mindgarden/issues/212)
