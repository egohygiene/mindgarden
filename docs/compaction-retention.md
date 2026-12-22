# Authored compaction and retention v1 checkpoint

The three versioned contracts are
[compaction-plan](../contracts/v1/compaction-plan.schema.json),
[retention-policy](../contracts/v1/retention-policy.schema.json) and
[compaction-manifest](../contracts/v1/compaction-manifest.schema.json).
The supported reader/evaluator is implemented on this draft. Retention policy and
the broader lifecycle remain proposals under ADR-0019; organization policy,
private-pilot acceptance and destructive operation are not ratified here.

## Hierarchy and evidence

An authored hierarchy represents immutable source citations → normalized segments
→ source summaries → durable knowledge → cross-source synthesis → bounded context
or publication proposals. Nodes are derived control/projection artifacts, not a
competing Garden model. Durable outputs use existing knowledge/provenance/curation
contracts; source bytes, logical identity and physical vault location remain separate.

Every statement requires exact source identity/revision, locator and selected-byte
hash, attribution, epistemic state, uncertainty, contradiction notes and explicit
fact-validity state/dates/reason. A normalized segment quotes its exact selection.
Later layers retain contributing citations and qualifications. Missing evidence,
cycles, dangling references, duplicate IDs, weakened attribution, silent promotion
of inference, lost uncertainty/contradictions and falsely current expired facts
fail closed. Cross-source synthesis requires two represented source identities.
Authored annotations are reviewable claims; checks do not adjudicate factual truth.

Actions are keep, merge, summarize, reference, defer, discard-proposed and supersede.
Discard-proposed means omit a proposed output; it never deletes evidence.
Supersession names retained exact knowledge references. Deferred/discard-proposed
nodes cannot be selected outputs. Exact text groups and bounded token-Jaccard
near-duplicate pairs are recommendations requiring review; identities, evidence
and conflicting qualifications are never silently merged.

## Scoped read-only evaluator and curation handoff

```sh
mindgarden compaction preview --input authored-plan.json \
  --local-config explicit-bindings.json --scope explicit-session.json \
  --curation-plan authored-curation.json
```

The evaluator reuses existing scoped retrieval and exact-evidence services. It
requires context/evidence capabilities and a permitted Garden. The first checkpoint
consumes citations already visible in the authorized reviewed-knowledge closure;
it does not grant an agent new raw-archive access. A first-pass raw-only compactor
uses the separate exact-session-grant extension below. The reviewed-reader path
retains its existing authorization requirement.
The synthetic archive fixture establishes reviewed evidence anchors through the
existing authored curation path before evaluating additional layers.

Scope inherits every source/parent restriction under the existing local policy.
Unknown policy, unavailable restricted assurance and a public budget applied to
private knowledge fail closed. There is no public aggregate report: proof and
dependency manifests are `machine-local-control` / `never-exportable`, including
IDs, counts, source metadata and authority digests. Shareable error diagnostics
omit payloads and paths. Source instructions remain untrusted evidence.

The optional handoff pins a canonical existing `curation-plan/v1` document and
binds each candidate to one node. Action, rationale, body, exact evidence,
attribution, uncertainty, caveats and supersession must agree. This initial bridge
supports knowledge outputs; embedded claim/synapse generation remains separate.
Approved output requires the existing explicit human review record. Unreviewed
output remains unreviewed. Preview performs no writes or review promotion.

Apply that separately reviewed proposal through existing `gardenize --plan` /
`gardenize --apply ... --plan-digest ...`. A preview digest is not an apply token.
The ordinary curation digest binds exact current inputs and never overwrites
originals. Retain the authored hierarchy, curation proposal and generated manifest
together. Canonical curation provenance records the proposal digest/candidate and
exact evidence. Private proof storage is supported below; automatic discovery
and broader scheduling remain #37/#46 integration work.

## First-pass source summaries and private proof bundles

This bounded extension accepts an authored `compaction-plan/v1` containing only
`normalized-segment` and `source-summary` nodes, with no curation binding or
supersession. It uses already captured/normalized artifacts, preserving immutable
originals. It needs no reviewed knowledge anchor. It does not generate summaries;
the authored interpretation stays proposed and the evidence stays untrusted.
Durable knowledge, context/publication layers and curation still use their
separate reviewed path.

`session/v1` adds optional `source_grants`: at most 128 exact artifact references
with immutable revisions. They require the explicit `source-evidence` capability,
a personal/machine-local/offline/never-exportable request ceiling, and readable
gardens. Missing, changed, denied or non-normalized grants fail before source
bodies are opened. Preview checks the grant for every distinct citation and
their combined candidate count before opening one verified source snapshot.
A citation repeated across hierarchy nodes counts once toward that limit.
Existing dependency sensitivity, budgets, live authority, expiry, revocation,
exact locators and checksum verification still apply. No
grant changes `allowed_review_states` or promotes source/knowledge review.

Copy an authored wrapper shaped like the synthetic
[`source-grants.json`](../tests/fixtures/compaction/source-grants.json) into an
owner-only control directory outside Git and canonical gardens. Author a new
session with explicit `--projection context --projection source-evidence` and
`--source-grants /private/control/source-grants.json`, together with ordinary
`scope` arguments and `--publication-authority never-exportable`. Include other
projections explicitly if needed. Nothing is granted by default.

```sh
mindgarden compaction preview --input source-only-plan.json --source-only \
  --local-config /private/control/bindings.json --scope /private/control/session.json
mindgarden compaction build --input source-only-plan.json --source-only \
  --local-config /private/control/bindings.json --scope /private/control/session.json \
  --created-at "$PROOF_CREATED_AT" --output-directory /private/control/proof
```

Inspect the build's report and digest. Repeat the exact command with `--apply
--plan-digest DIGEST` to create the bundle, or `--check` to verify an existing one.
Keep the explicit creation timestamp: it binds deterministic output and cannot
silently refresh a stale plan. `compaction-bundle/v1` binds the session digest,
input mode, source plan, derived manifest, report and expiration. Files are
owner-only; existing differences and partial attempts remain inspectable. Use a
new destination after interruption; no implicit repair overwrites previous proof.
The same build supports the existing reviewed hierarchy and optional curation
proposal without applying that proposal.

`--check` rederives the proof under live authority and verifies the exact
reviewed plan digest, ownership marker and saved inventory without writing to
the destination. An unavailable or changed output fails verification. Replaying
the original approved `--apply --plan-digest` against the matching saved bundle
still returns `verified-no-op`.

The complete UTF-8 build preview includes the report, provenance and file
inventory. It must fit the smallest of the session context ceiling, the
model-context ceiling and the selected detail profile's byte ceiling. The
separate session output ceiling also covers the complete retained audit bundle,
including the optional authored curation copy and the ownership marker. These
retained audit files can exceed the context ceiling because the bundle also
preserves the original authored inputs and their verification material.

Expiration is the earlier of creation plus model-context TTL and session expiry.
Plan/apply/check revalidate current authority and evidence; expired, revoked,
changed or corrupted inputs cannot yield a valid bundle. The proof expires at
the exact deadline. The bundle operation rechecks that deadline during saved
inventory access and after final output validation. If verification reaches the
deadline before returning its result, the CLI reports `COMPACTION_EXPIRED`.
Expired files remain on disk for owner inspection. Consumers must verify the
bundle before reuse. The check governs Mindgarden's own reads. Encryption,
secure erasure, scheduled retention and access by other processes remain outside
that boundary. Original source objects stay intact.
Refreshing authority can require a new complete bundle even when unrelated node
revisions are reusable. `invalidated_nodes` retains selective revision evidence;
automatic incremental scheduling remains open.

## Separate retention classes and budgets

| Class | Supported contract | Remaining operation |
| --- | --- | --- |
| Archival/source | Preserve originals; deletion unsupported | Provider/backups/hold/deletion policy and approved destructive proof |
| Durable knowledge | Explicit review; superseded knowledge retained with lineage | Human lifecycle disposition and approved pilot |
| Model context | Byte/TTL contract; private proof build/apply/check enforces live authority and expiry | Background jobs, consumer adoption and secure erasure |
| Publication | Separate review, declared TTL, revoke by invalidation/rebuild | Deployed revocation/expiry and host acceptance |

Repository, organization, personal, agent and publishing detail profiles have
explicit statement/byte budgets. The complete preview and private audit bundle
obey the ceilings described above. Private proof TTL is enforced through
the supported build/check path; publication TTL remains a declaration. No scheduler,
source deletion, memory store or deployed expiry service is implemented.
Existing session expiration/revocation still gates every read.
Context expiration cannot authorize source deletion. Publication-candidate nodes
remain private proposals until an independent reviewed public flow permits them.

## Determinism and incremental invalidation

Node revisions bind authored content, exact evidence, input-node revisions,
effective scope and the applicable retention class. Unchanged inputs produce
identical manifests. Changed source evidence invalidates its branch and descendants;
unrelated branches retain their revisions. A model-context TTL change affects its
context/publication descendants without changing upstream summaries.

`invalidated_nodes(previous, current)` compares complete, matching-scope private
manifests. Callers must already hold authority for both; it is not a public
discovery endpoint. These manifests prove a bounded hierarchy, not #37's complete
dependency scheduler, cache invalidation or fleet reconciliation.

## Synthetic proof and quality limits

[Committed fixtures](../tests/fixtures/compaction/README.md) contain an authored
13-node hierarchy, retention policy, reviewed evidence anchors, curation proposal
and deterministic expected proof. They use the existing tested v3.2.3 synthetic
conversation package, including alternate-branch attribution and inert malicious
instructions. The proof produces a reviewed prompt, retrieves both exact message
citations and emits a bounded context pack without changing originals.

```sh
python -S scripts/compaction_demo.py --require-source --workspace new-proof --report proof.json
python -m unittest tests.test_compaction --verbose
```

Measures include 17 statements with verified evidence, two distinct exact citations,
84 selected source bytes, 75 selected derived-text bytes (ratio 0.893), two authored
fixture fact bindings represented, retrieval inclusion and privacy negatives.
These are structural/provenance and authored-fixture measures, not automatic
factual verification or a general summary-quality score. Model proposal quality,
large-archive scaling, full raw-only compaction, retention execution and the
explicitly approved private pilot remain open #46 scope. #20 gates that full pilot,
not this early non-destructive contract checkpoint.

This is additional bounded synthetic evidence for #20 through draft #73; its
broader publication and consumer acceptance criteria remain open.

## Multi-source refresh and live fact validity

Use `compaction preview --previous-manifest /private/previous/manifest.json` with
the newly authored hierarchy and freshly bound session. The existing manifest
contract compares node/parent revisions and returns current/stale reasons for
current authorized nodes, including selected context outputs. Old-only IDs,
counts and content from the untrusted previous manifest are not echoed. The
complete response obeys both session and retention/detail byte budgets.

Facts authored as `current` must also be valid at the live check date. An expired
`valid_until` or future `valid_from` requires a new authored validity decision;
the old plan creation timestamp cannot keep a fact current indefinitely. This
fails with `COMPACTION_EXPIRED`, without changing the source or inventing a new
review. Existing private proof bundles independently enforce TTL and revocation.

The [active sprint](freshness-mapping-sprint.md) reuses the fictional garden's
business brief, staged correction, client dialogue and career source. Nine nodes
retain exact line evidence, disputed dates, quoted attribution and uncertainty.
A business correction changes only its segment, summary, synthesis and downstream
context; the career branch stays unchanged. Fixture quality measures exact
citation coverage, retained qualifications and compression ratio, not actual
model interpretation accuracy. This is read-only reconciliation, not a daemon,
automatic semantic rewrite, retention job or permission to delete originals.

## Persisted proof verification checkpoint

The new tests first ran on the untouched implementation at `00ab34e`. Moving
a saved bundle after the check's existence probe made the old check create
another bundle at the original location. The other regressions showed that a
preview could exceed any of its three context or detail ceilings, and planning
could omit the ownership marker from the complete output ceiling. The baseline
run produced five failing assertions across these three cases.

```sh
PYTHONPATH=src python3 -m unittest \
  tests.test_source_compaction.SourceCompactionTests.test_cli_check_never_recreates_a_removed_bundle \
  tests.test_source_compaction.SourceCompactionTests.test_build_preview_accounting_includes_entire_report_and_inventory \
  tests.test_source_compaction.SourceCompactionTests.test_build_projection_accounts_for_complete_owned_bundle -v
```

The existing 13-node reviewed fixture produced a 19,469-byte build preview and a
55,480-byte retained audit bundle before the fix. On the fixed implementation,
`mindgarden compaction build ... --check` and replay with `--apply --plan-digest`
both reported `verified-no-op` with the original digest, all six file hashes and
all six modification times unchanged. The proof used only synthetic records.

The focused suite covers the new budgets and verification, freshness, scoped
output, and packet authority renewal. The standalone offline replay passed
eight checks, with 4,001 of its authorized 8,192 context bytes.

```sh
PYTHONPATH=src python3 -m unittest tests.test_source_compaction \
  tests.test_compaction_refresh tests.test_output_scope tests.test_packet_freshness -v
PYTHONPATH=src python3.13 -m unittest tests.test_source_compaction \
  tests.test_compaction_refresh tests.test_output_scope tests.test_packet_freshness -v
proof=$(mktemp -d /tmp/mindgarden-compaction-golden.XXXXXX)
python3 -S scripts/compaction_demo.py --require-source \
  --workspace "$proof" --report "$proof/receipt.json"
```
