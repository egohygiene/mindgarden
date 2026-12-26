# Offline repository activity digest

The fictional digest answers “what changed since my last session?” from
ordered local observations. It shows repository coverage, issue and pull
request states, exact evidence, and a short summary under a current grant.
The existing commit and cursor model supplies immutable event IDs, base
revisions, committed positions, receipts, and replay verification.
[Issue #216](https://github.com/egohygiene/mindgarden/issues/216) · [Replay model #217](incremental-garden-replay.md)

## Run the rehearsal

From a source checkout with Python 3.12 or 3.13, run the deterministic demo.
The command prints fictional baselines, events, citations, and transfer sizes.

```sh
PYTHONPATH=src python -B -m experiments.activity_digest.demo
PYTHONPATH=src python -B -m unittest --verbose \
  experiments.activity_digest.test_model \
  experiments.incremental_updates.test_model \
  experiments.incremental_updates.test_compaction
```

The demo starts with an issue and a pull request open. A later observation
renames the repository, marks its coverage partial, and records the merge.
The next observation closes the issue and marks repository coverage
unavailable. The earlier observed states and their timestamps stay available.
An absent row adds no new information about that object. The demo compares
four committed change records with a complete baseline and checks that replay
produces the same scoped document as a clean build. A second reader gets its
own cursor and reconstructs the same authorized records without the first
reader's state.

The fixture transfers **9,651 bytes** for catch-up and **18,627 bytes** for a
fresh baseline in canonical JSON. These are example payload sizes before
compression. The reference model rebuilds its in-memory journal on each read.
The comparison measures the bytes supplied to a reader.

## Scope and evidence

A grant identifies the reader, explicit repository selection, and local
output visibility. Repository and record labels inherit the existing local
policy. The experiment validates, ranks, counts, and hashes the selected
observations after authorization. Malformed or duplicate rows outside that
selection do not change a reader's baseline or cursor.
A new restriction removes affected observations from the current scoped
journal. The grant, exact cursor revision, and position must all match for
incremental continuation. A missing or invalid cursor returns a fresh
baseline under the current grant. A revoked grant denies the read. Replace a
saved checkpoint after an authorized baseline response.

Repository IDs and provider object IDs in the fixture remain stable across
renames. Each displayed source reference binds the fictional record ID,
represented source revision, exact artifact selector, and content checksum.
The `artifact` selector reopens the canonical bytes of the corresponding
authored observation. The digest displays observed work history. Durable
interpretations remain subject to the Garden's ordinary review path.

## Before a production handoff

This experiment receives Python fixture observations. Its JSON output and
source references are private, experimental projections. The upstream
work-history handoff remains open. Obtain the accepted, verified Mindcap
bundle contract before implementing real ingestion. Then qualify bundle
lineage, captured coverage, provenance selectors, ordered revision gaps,
and access changes with the existing session and storage boundaries. The
current grant is supplied by the fixture. A live consumer needs the app's
authenticated scoped session and lifecycle checks. The demo has no collector,
GitHub credential handling, writeback, background synchronization, or
publisher.
[Mindcap #33](https://github.com/egohygiene/mindcap/issues/33) · [Remaining acceptance #213](https://github.com/egohygiene/mindgarden/issues/213)
