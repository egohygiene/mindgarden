# Selected source and context workflow closeout

[Draft #222](https://github.com/egohygiene/mindgarden/pull/222) qualifies the
bounded local work selected under #86. The maintainer opened this batch for
#87, #88, #89, and #91, including a local package lifecycle and a small offline
graph-format evaluation. The [planning record](deferred-context-package-roadmap.md)
preserves the earlier scheduling. [#213](https://github.com/egohygiene/mindgarden/issues/213)
carries remaining acceptance. Architecture proposals retain their recorded
dispositions.

## Run the existing journey

Choose a fresh workspace outside the checkout. These commands use fictional
sources and the normal application entry points.

```sh
fixture_workspace="$(mktemp -d)"
python -S scripts/mapped_drive_consultation_demo.py \
  --workspace "$fixture_workspace/capture" --require-source --check-golden
python -S scripts/research_roles_demo.py \
  --workspace "$fixture_workspace/research" --require-source --check-golden
```

The first rehearsal composes selected capture, reviewed CSV mapping, immutable
originals, exact normalization and duplicate reconciliation. Reviewed records
feed search and a bounded context pack. An explicitly reviewed preparation
packet preserves the selected amounts, gaps, and evidence. Vault relocation,
restore, and a clean rebuild reproduce the evidence. The second rehearsal runs
the ordinary research CLI in separate accounting and career task scopes. Follow
the returned citation with the supported exact evidence tool. Direct CLI search
and packet generation work with models disabled.

Capture is a separate step from normalization. A model can draft a curation
plan through existing #13 infrastructure. Applying changed proposals requires
fresh review. Search, graph, context, brief and packet output are projections of
approved records. The completed #90 proof already covers the synthetic report.
Studio’s integrated live-provider experience remains with #161 and its
children. The [earlier delivery map](local-consultation-workflow.md) records the
concrete implementation of each stage.

## Where the files live

| Layer | Local placement | Ownership |
| --- | --- | --- |
| Software | Mindgarden checkout or installed wheel | This public software repository ships code and synthetic fixtures. |
| Garden | Operator-selected local directory containing `.garden/` | The consumer owns the portable reviewed records. A private Git repository can version the same records. A test using a local bare remote proves the handoff and clean rebuild. |
| Originals | Separate filesystem vault and optional explicitly selected Drive collection | Capture pins provider identity, observed revision and checksum. The vault retains the exact captured bytes. Original provider revisions may become unavailable. |
| Control | Machine-local binding, session, checkpoint and credential paths | Fresh grants and local locations are required after recovery. The OAuth client and token stay in private local storage outside Git. |
| Views and output | Rebuildable index/graph, per-task context and reviewed report destination | Apply scope, retention and review appropriate to each output. Choose publication separately. |

A project can choose a versioned public package as an additional read input.
Canonical records, project package selections, generated projections, and
bounded task context have distinct lifecycles. A selected package supplies data
and provenance. Execution and access remain with the existing session authority.

## Acceptance and ownership

| Issue | Local evidence | Remaining acceptance and owner |
| --- | --- | --- |
| [#89](https://github.com/egohygiene/mindgarden/issues/89) | [Research guide](scoped-research.md) covers bounded caller plans, seven scoped tools, two scripted planners, denial, expired/revoked authority, and direct search. A fresh graph follow-up finds one additional labeled relevant record and opens its exact citation. | Compare optional semantic retrieval on the same authorized fixture. Qualify a separately authorized live/local model, measured limits, revocation and policy. Aether #69 owns agent capability, Realm #20/#34 own runtime assurance, and #163/#164 own actual Studio provider operation. |
| [#91](https://github.com/egohygiene/mindgarden/issues/91) | [Scoped linked-data evaluation](evaluations/scoped-linked-data.md) exercises an optional, disposable projection of reviewed records and evidence. | Decide whether to adopt, adapt or retire the evaluation after reviewing interoperability, coverage and policy. The #42 architecture and #29/#31 policy dispositions still apply. |
| [#87](https://github.com/egohygiene/mindgarden/issues/87) | [Capture and refresh](drive-capture.md), [reviewed normalization](drive-normalization.md), separate vault restore and private Git-style handoff, plus replay isolation for a completed capture. | Operator-approved small live Drive/OAuth capture and refresh, provider/export support, platform and confidential-runtime qualification. Hosted Git privacy and multi-writer behavior require a separate proof. |
| [#88](https://github.com/egohygiene/mindgarden/issues/88) | [Package lifecycle](garden-packages.md) composes the existing #16 verified public package with project selection and bounded session reads. | Authenticated distribution, private packages, remote registries, signature/trust policy and external consumers. Preserve canonical homes and separate human conflict review if a consumer authors derivatives. |
| [#86](https://github.com/egohygiene/mindgarden/issues/86) | The source-to-packet stages above, the [coverage ledger](open-issue-coverage.md), and the native child dispositions. Closed #90 owns the completed fictional packet. | One small owner-approved real local pilot with selected source and output controls, review, exact evidence, update impact, recovery and gaps. #161, its live-provider children and #205 retain their scope. The #20 legacy archive/Empathy journey remains separate in #213. |

## Next action

Review #222. After the merge, resume from the selected workflow section in
#213. Use the existing [metadata-only preflight](private-pilot.md) before any
approved private input, and the [Studio pilot](studio-assistant-pilot.md) for
the independent live-provider proof. Exact local verification is recorded in
[CONTINUITY.md](../CONTINUITY.md).
