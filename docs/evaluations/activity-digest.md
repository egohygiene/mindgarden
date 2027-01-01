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

## Read a verified Mindcap chain

[Mindcap #50](https://github.com/egohygiene/mindcap/pull/50) produced
[three synthetic packages](../../tests/fixtures/captured-source/README.md#github-activity-chain)
with the existing v1 handoff. The source-checkout command below uses
Mindgarden's vault, scoped session and exact source grants. Run the offline
integration test with no GitHub credentials or Mindcap installation.

```sh
PYTHONPATH=src python -B -m unittest -v tests.test_activity_bundles
```

The test imports each package through the normal reviewed ingestion
path, opens two reader sessions, verifies replay in separate processes
and resolves each citation to its granted normalized bytes. It checks
missing parents, a modified ZIP, lost grants, invalid cursor
state, revocation during output, changed receipts and budget limits.

### Operator inputs

1. Review each `source.zip` and its producer independently. Use an
   explicitly personal Garden and private vault. Use the existing v1
   `ingest` plan and apply flow, with `--adapter captured-source-bundle`,
   `--media-type application/vnd.mindcap.captured-source+zip` and
   `--manifest-version 1`. Preserve the originals and the ordered
   `capture-…` IDs from the plan's `files` entries under `sources/`.
2. For the selected repository, review the plan's `inputs.normalized_sources`.
   Copy each unique `source` reference for repository, issue and pull-request
   members into a private `{"source_grants": [...]}` file. Include every
   observed version in the chain. The reader checks the full source
   identity and exact revision before showing a row. Commit, release and
   tag units remain in the archive outside this projection.
3. Issue an expiring read-only `mindgarden scope` session for this Garden.
   Select `--projection assets --projection source-evidence`, personal
   visibility, offline execution, never-exportable publication,
   `--allowed-review-state unreviewed` for the original captures and
   `--source-grants` for the reviewed reference file. Use distinct session
   IDs for each reader. Refresh session revisions and grants after ingest.
   The current session contract permits 128 exact grants. The experiment
   accepts up to 64 ordered captures and caps output at 256,000 bytes
   subject to any smaller session limits.

Use a private directory for the responses. Set `config`, `session`, `garden`,
`repository` (the stable `github-<id>`) and the capture IDs locally.
Keep the previous baseline until verification succeeds.

```sh
umask 077
work="$(cd "$(mktemp -d)" && pwd -P)"
read_activity() {
  PYTHONPATH=src python -B -m experiments.activity_digest.bundles \
    --local-config "$config" --scope "$session" --garden-id "$garden" \
    --repository "$repository" --capture "$first" "$@"
}
read_activity > "$work/initial.json"
read_activity --capture "$second" --previous "$work/initial.json" \
  > "$work/response.json"
read_activity --capture "$second" --previous "$work/initial.json" \
  --response "$work/response.json" > "$work/next.json"
read_activity --capture "$second" > "$work/clean.json"
cmp "$work/clean.json" "$work/next.json"
```

Repeat `--repository` and `--capture` to select additional chains in the
same Garden. Supply the full lineage for each repository, oldest first.
A missing parent requires restoring the chain or selecting a fresh
authorized root. A changed or foreign cursor gets a current baseline.
The consumer recomputes the response under current authority and compares
replay with a fresh build before returning any bytes. The source ID,
revision, locator and checksum on each row reopen the normalized artifact
through `resolve_source_evidence` in the selected Garden. The response also records
the latest capture ID, SHA-256, coverage, freshness and default branch head.

### Measured reader transfer

| Three-record fixture at capture 3 | Events | Canonical JSON bytes |
| --- | ---: | ---: |
| Fresh baseline | — | 3,429 |
| From capture 1 | 5 | 12,318 |
| From capture 2 | 2 | 5,673 |
| Already current | 0 | 1,245 |

Full receipts cost more than this small baseline when several rows
change. Pass `--prefer-smaller` on both emission and verification to choose
the smaller valid response automatically. The measurement excludes local
vault reads. Each request verifies and rebuilds the selected journal.

The profile remains a draft. The digest reports observations and never
treats missing rows as deletions. No GitHub access, writeback, scheduling
or publication occurs. Hosted identity, private downstream qualification,
larger selections and final client adoption remain open in
[Mindcap #33](https://github.com/egohygiene/mindcap/issues/33) and
[Mindgarden #213](https://github.com/egohygiene/mindgarden/issues/213).

## Replay across two local reader processes

The handoff command uses the **existing fictional digest format** and
fixture observations. Start in the source checkout. The commands below
create private files outside the checkout and reopen them in separate
processes.

```sh
umask 077
activity_root="$(cd "$(mktemp -d)" && pwd -P)"
export PYTHONPATH=src
handoff() { python -B -m experiments.activity_digest.handoff "$@"; }

handoff emit --reader reader-a --captures 1 > "$activity_root/a-baseline.json"
handoff emit --reader reader-b --captures 2 --previous "$activity_root/a-baseline.json" \
  > "$activity_root/b-baseline.json"
handoff emit --reader reader-b --captures 3 --previous "$activity_root/b-baseline.json" \
  > "$activity_root/b-changes.json"
handoff consume --reader reader-b --previous "$activity_root/b-baseline.json" \
  --input "$activity_root/b-changes.json" > "$activity_root/b-continued.json"
handoff emit --reader reader-b --captures 3 > "$activity_root/b-clean.json"
cmp "$activity_root/b-continued.json" "$activity_root/b-clean.json"
```

Reader B receives a fresh baseline when it presents reader A's cursor,
then continues from its own checkpoint. Each reader checks the selected
scope, record identities, evidence reference shape, and baseline checksum.
Replay recomputes each event and checks the entire receipt chain and final
state. Incomplete changes, a cursor from another history, and
another reader's payload have distinct recovery paths. An invalid cursor
sent to the fictional producer receives an authorized replacement
baseline. A rejected response yields a single shareable diagnostic and
zero output bytes. Keep any earlier checkpoint until a replacement
succeeds.

The two process roles in this older demo are fixture grants. Use the
verified chain above for local sessions and live revocation. File
checks establish an owner-local boundary. Serialized digests carry
consistency checks for the sample and depend on a trusted local source.
The receiver's evidence references have exact locators and checksums. The
verified chain above adds a session-backed reader for the draft profile.

```sh
PYTHONPATH=src python -B -m unittest -v experiments.activity_digest.test_handoff
```
