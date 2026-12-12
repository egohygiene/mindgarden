# Selected-source store resync checkpoint

This bounded synthetic checkpoint joins capabilities that already exist under
#87, #37 and the prerequisite of #205. It adds no database abstraction, production
pipeline, Google account connection or automatic relationship discovery.

The default formats remain portable reviewed JSON/Markdown, an immutable local
source/media vault, rebuildable JSON search/typed-graph/backlink views, and an
explicitly selected optional SQLite FTS5 cache. A vector service, CozoDB or RDF
store is not required by this checkpoint. #32's existing baseline is reused.

## Run the proof

Use Python 3.12 or 3.13 and a new or empty private workspace outside this public
repository:

```sh
python3 scripts/store_resync_demo.py \
  --workspace /tmp/new-synthetic-store-resync --require-source
python3 -m unittest tests.test_store_resync -v
```

The script accepts no real source path, arbitrary collection ID or credentials.
It creates only its fictional selected three-file provider and authored review
fixture. Network/HTTP/process entry points are blocked in-process; this is not a
confidential-host or sandbox-assurance claim.

## What it verifies

1. Capture one explicitly bounded fake Drive folder, import its immutable originals
   and normalized text, then separately author two reviewed knowledge records.
2. Author one typed cross-domain relation as a fixture, not an inferred fact.
3. Write/check the JSON index through the ordinary CLI; plan, build and audit the
   optional SQLite store through its existing digest-bound commands.
4. Compare search ranking, exact source references, typed graph and backlinks
   across the reference and SQLite views.
5. Change one selected source, capture a new snapshot and reuse the two unchanged
   provider files. Retain the original archive and immutable objects.
6. Explicitly author the revised fixture knowledge, create a new session, rewrite
   JSON and apply a reviewed SQLite refresh. Before rebuilding, the renewed
   session rejects the absent current JSON projection and stale SQLite cache.
   The independent business record is byte-identical.
7. Export/restore the source vault, copy canonical records without generated
   projections and build fresh JSON and SQLite views under rebound local paths.
   All JSON views and the SQLite logical backup match the refreshed state exactly.

The machine-readable report includes portable projection hashes and explicit
limits. It compares SQLite's logical contents, not physical database bytes or
performance. An unchanged report is not proof of a completed real private sync.

## Remaining milestone gates

The operator still needs to select actual private paths, source collections,
classification and runtime authority, verify acquisition credentials locally,
review knowledge and run the analogous bounded private pilot. Keep that receipt
outside this public repository. Tests do not ratify proposed ADRs or close umbrella
issues. #205 relationship discovery follows actual store setup/population and a
separate review of candidate relationships. The normal later resync milestone
must record its real scope, coverage, exclusions and refresh/recovery outcome.

## Recorded verification

The [portable source proof](evidence/store-resync-proof.json) records exact supported hashes. The [qualification receipt](evidence/store-resync-qualification.json) distinguishes the 42-case unchanged-engine baseline, final three-test Python 3.13 suite, independent Python 3.12 core case and source-only CLI run. It does not claim an actual private pilot or a fresh full UI/distribution pass.

The [remaining-issue roadmap](datastore-resync-roadmap.md) defines the selected private milestone and resync gate.
