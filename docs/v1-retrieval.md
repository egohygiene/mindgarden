# Reviewed v1 retrieval and bounded context

This is the first practical local usability checkpoint under #12. The shared
services in `mindgarden.application.retrieval` index knowledge and claims,
construct typed graphs/backlinks, explain lexical ranking and render bounded
context. The CLI invokes those services. V0 commands and library calls retain
their existing behavior; v1 requires explicit authorized inputs.

## Explicit inputs

Supply `--local-config` with external bindings and `--scope` with a
`mindgarden.session/v1` JSON file. Readable entries pin authorized-view revisions;
`bind_session_revisions` in the application sessions module computes them without
host paths, denied records or generated caches. This refines the earlier draft's
whole-garden fingerprints; regenerate those draft sessions. Owner write plans
continue to use whole-garden fingerprints. Session policy matches `POLICY_REFERENCE` in the
domain scope module. Session IDs, scopes, projections, review states, budgets,
expiration and a nullable writable target are explicit. Never copy a real local
binding file into the public repository.

```sh
mindgarden scope --local-config /private/bindings.json \
  --session-id local-review --readable-garden private-garden \
  --writable-garden private-garden --allowed-visibility personal \
  --expires-at 2026-11-05T00:00:00Z --output /private/session.json
```

Omit `--output` to preview. Outputs are new private files (0600), with approved
review states, offline execution, personal request scope and no publication
authority by default. Readable/writable IDs are explicit; no roots are discovered.
Choose a current future expiration. Refresh into a new file after authorized
knowledge/review/policy changes. Revocation uses the external bindings' explicit
`revoked_sessions` list. This local reference authoring tool is not an identity
provider or a substitute for the unavailable Realm/Hygiene runtime contracts.

A [managed registry](local-registry.md) remains a `local-bindings/v1` document.
Use `--registry-view "focus"` instead of repeated `--readable-garden` arguments
to select an explicitly registered union. Visibility, writable target, review,
publication, execution and budget grants remain explicit. Sessions pin the
selected view's generation and membership. Changed/deleted selections fail with
`SESSION_VIEW_STALE` before root probes; refresh into a new session file.
Unrelated private labels/registrations do not enter public revisions, search
counts, backlinks, context or federation artifacts. Configuration restore
preserves explicit revocations and never revives old named-view sessions.

The session can optionally classify request/query data with `request_scope`.
Omission defaults to personal: public sources do not automatically make a private
query or its metadata public. Publication authority remains independent of review.
Public generated output requires publishable authority and only eligible reviewed
knowledge; ordinary local context is private and has no publication authority.

## Commands

V1 retrieval commands use explicit `--local-config` and `--scope` arguments.
Commands that select a repository take `--repository-root`. Search uses
`--query` and `--limit`. `--include-unreviewed` cannot
exceed the supplied session's allowed review states. Reviewed active knowledge
is the default, and raw sources never become ordinary knowledge search results.

- `mindgarden index` previews JSON; `--write` and `--check` manage the owned index.
- `mindgarden search --query "prompt"` returns exact evidence and score reasons.
- `mindgarden graph --start "garden-id/artifact-id" --max-depth 2` traverses typed links.
- `mindgarden backlinks --artifact "garden-id/artifact-id"` returns authorized incoming links.
- `mindgarden context --pack "default" --format "json"` renders bounded context.
- `mindgarden llms` renders an authorized local entrypoint.
- `mindgarden brief --local-config <bindings> --scope <session>` renders a
  short, reviewed human map alongside the entrypoint. See the
  [brief guide](garden-brief.md) for freshness rules.
- `mindgarden verify` independently rebuilds and compares authorized indexes.
- `mindgarden evidence` resolves an exact `sources` selection returned by search,
  with source identity, original selector, attribution and review authority.

New gardens include a reviewed `default` context profile. Existing gardens can
add a conforming `mindgarden.context-profile/v1` record through reviewed authoring;
there is no silent in-place template upgrade. `build_index(root,
query_context=context)` and `search_payload(..., query_context=context)` extend
the existing library functions. Shared v1 services are also directly importable.

## Evidence and deterministic output

Indexes carry knowledge/claim identities, represented content revisions, source
selectors, review and sensitivity. Edges retain their types and review boundaries.
Ranking has fixed body/title/heading/tag weights plus explicit domain/topic
contributions, with stable identity tie-breaking. Search snippets contain only
selected authorized records; physical vault paths are never output.

Context profiles bound item count, candidate count and serialized UTF-8 bytes.
JSON and Markdown retain a selection ledger, source hashes, review, scope and
score contributions. The builder reserves exclusion metadata, considers a
bounded candidate window and includes whole items only. Too-small mandatory
metadata budgets fail explicitly. Markdown fences cannot be closed by embedded
source backticks. Enclosed text is structurally untrusted evidence.

Projection writes require the explicit writable target and a compatible output
scope including all contributing evidence restrictions. They remain under
`<first-generated-root>/scopes/<session-sha256>/` and refuse
unowned nonempty directories. V1 `context --output` is a relative filename under
that scope directory; v0 retains its existing output argument semantics. Indexes and
entrypoints are rebuilt, not promoted into canonical knowledge.

## Checkpoint verification and remaining boundary

```bash
.venv/bin/python -m unittest tests.test_v1_retrieval --verbose
```

The synthetic test initializes a private v1 garden, imports text into a separate
vault, authors reviewed knowledge/claims/relationships, searches exact evidence,
renders bounded context and rebuilds through both CLI and library services.
Moving the garden root without changing records produces identical projections.
Networking and model services are unnecessary.

The [scoped retrieval checkpoint](scoped-retrieval.md) adds adversarial per-record,
generated-metadata and cache isolation checks for #31. This bounded result does
not claim federation, consumer publication, broad scale acceptance or runtime
isolation assurance.

## Public discovery and publication boundaries

The [#16 public discovery draft](federation.md) reuses these application services
and requires a public-only approved publication session plus an explicitly
reviewed projection profile. Public output filters review-required and
never-exportable contributions before body reads, inheritance and public
revision calculation. Public visibility alone never supplies export authority.
Descriptors/catalogs do not grant session or tool authority, and retrieval still
requires explicit authorized canonical inputs. No remote query API is advertised.

## What connects two domains?

Use an existing scoped session with both `graph` and `evidence` grants. For
example, a fictional expense and a lighting project may both cite one receipt.

```sh
mindgarden graph --local-config "$bindings" --scope "$session" \
  --between-domains finance projects --max-depth 2 --limit 10
```

`links` contains direct active, approved synapses in either direction. At
depth two, `shared_support` can also show one example per common supporter.
Follow the two directed `supports` links from the same reviewed record to
distinct targets. They explain the connection without asserting that the
targets are related in any other way. Direct links come first. Each pair
uses two places in the result budget and an incomplete pair is omitted.
Higher depths have the same meaning as two. The session can cap both depth
and results. Use `--start` separately for ordinary graph traversal.

The [response contract](../contracts/v1/domain-links.schema.json) keeps the
canonical direction, revision-pinned endpoints and relationship, review time,
confidence, effective scope and the synapse's own exact source locators and
digests. Only links with nonempty SHA-256-pinned evidence qualify. The
optional synapse field `x-relationship-origin` distinguishes `explicit`,
`curated` and `inferred`. Approval of an inference preserves its origin.
Treat it as a reviewed interpretation. Use `x-relationship-observed-at`
for the time of observation with an explicit time zone. If those fields
are missing, the result reports `unspecified` for origin and `null` for
observation time. The separate review timestamp stays in `review`.

The command filters the current authorized graph in memory. It never
generates a candidate, opens unselected stores, or changes canonical records
or caches. A missing result means no match in this bounded view. An expired,
revoked or stale session requires renewed authority. Existing `graph` and
SQLite formats stay unchanged. The [store resync proof](store-resync-checkpoint.md)
uses a separate citation for the reviewed link and verifies the same answer
after clean recovery. [#205](https://github.com/egohygiene/mindgarden/issues/205)
keeps discovery, observation history, and live ingestion behind the private
setup and review steps.
