# Basic Memory and gbrain comparison

This is the synthetic evaluation for [#207](https://github.com/egohygiene/mindgarden/issues/207). Mindgarden remains the owner of reviewed knowledge, exact provenance, and the rules that govern which records can be exported. An external index, if qualified later, would consume a disposable copy under those rules. This report informs [#42](https://github.com/egohygiene/mindgarden/issues/42) without selecting a production adapter or accepting an ADR.

## Workload

The fixed [corpus and queries](../../experiments/reviewed_memory/corpus.json) use 12 invented notes, ten retrieval cases and seven lifecycle cases. Atlas represents a project garden, Willow a personal garden, and Board a separate garden outside both ordinary readers’ authority. Atlas and Willow use the same title for different review preferences. The fixture includes a positive within-garden link, an out-of-scope link, a superseded item, a correction with the same ID and a new revision, a temporary item, and a question with no source. It does not model several principals sharing one garden.

Mindgarden runs its ordinary reviewed, scoped, local services with exact evidence references and a bounded one-result retrieval. The simple keyword comparator scans eligible file contents using a literal phrase. If an eligibility rule is applied by the harness, it is not attributed to the candidate. A matching ID is separate from evidence that its revision and bytes are current. Historical results can be useful when clearly labeled. The obsolete case probes eligibility for current assistant memory, not the ability to search an archive.

No generated answers were evaluated. Ranking counts have the ten predefined queries as their denominator. Timing is descriptive for this single machine and fixture. In-process lookups and a native CLI invocation measure different costs. Provider synthesis, broad semantic recall, licenses for downstream distribution, and cross-platform behavior need separate evidence.

## Mindgarden and literal file results

Mindgarden matched nine of ten expected result sets and resolved all eight returned citations to exact source evidence. The obsolete-cadence query matched words in the current briefing and returned that current briefing. The actual obsolete record stayed excluded. The literal scan matched all ten chosen phrases, with no exact-evidence contract. This fixture supports a targeted review of intent and abstention on historical requests. It does not establish that a literal scan performs better on broader language.

All seven expected Mindgarden lifecycle result sets matched. The restart and rebuild checks recovered the same scoped index. Correction changed the exact reviewed revision from r1 to r2 and invalidated the old memory plan. Removing synthetic knowledge kept its garden-local source and made stale evidence unavailable through the old reference. Revocation and expiry denied reuse, and deleting an owned memory bundle left canonical retrieval working. The allowed graph included the explicit Atlas link, excluded the Board link, and did not infer an unasserted link. The baseline outcomes were identical on both Python versions when local timing fields were removed.

The synthetic garden records and garden-local sources used 75,949 bytes. The rebuilt Atlas index was 14,376 bytes, and its refreshed managed memory bundle was 5,990 bytes. Across the ten queries, Mindgarden returned 22,703 serialized bytes including metadata and exact citations. The literal scan returned 901 bytes with no verified citation envelope. These are sizes of the measured serialized forms, with different authority and provenance information.

## Pinned candidates

| System | Pin | License and tested boundary |
| --- | --- | --- |
| Mindgarden | `a2d86918d9fe6c86a99a068463a626bfe144a8bd` | Existing reviewed-memory and scoped retrieval services, no extra runtime dependency |
| Basic Memory | `1dfd148a4aca198cfb3e1c0808fe82ca7315bc29` | AGPL-3.0-or-later. Local installed CLI and SQLite using its pinned upstream dependencies |
| gbrain | `7c282ddbb4b39385e309843ff27ce6856cb811a0` | MIT. Package manifest `0.60.851.0`. Source and documentation review only |

The pinned gbrain README documents keyless local keyword and typed-graph retrieval on PGLite, Bun 1.4.4 or later, and optional remote, vector, or synthesis integrations. It also describes separate settings for background update checks and telemetry. No gbrain runtime, migration, or numerical benchmark was measured here. It can be evaluated with the same fixture if a named consumer needs a demonstrated gap filled. [Pinned gbrain README](https://github.com/garrytan/gbrain/blob/7c282ddbb4b39385e309843ff27ce6856cb811a0/README.md) · [Pinned license](https://github.com/garrytan/gbrain/blob/7c282ddbb4b39385e309843ff27ce6856cb811a0/LICENSE)

## Basic Memory runtime results

The [native receipt](../../experiments/reviewed_memory/observed-basic-memory.json) records distribution `0.0.1.dev1+1dfd148`, 148 installed distributions on Python 3.12.14, and the pinned upstream lock digest. Basic Memory indexed three disposable local Markdown projects into SQLite, then ran text search, native reads and context in a filesystem and network namespace. The dependency environment occupied 323,617,201 logical bytes before the run. The owned index, config and logs occupied 466,818 bytes before removal. Setup fetched public dependencies. The 30 traced runtime commands had zero INET connect or send calls, no model calls, and no service cost. Socket and bind activity is recorded separately.

| Check | Result |
| --- | --- |
| Fixed ranking | Nine of ten expected top-one result sets matched. The obsolete query returned the historical note. That note also appeared as an additional hit for the broad briefing query. The result is a current-memory mismatch on this fixture, and the historical note remains useful for a historical lookup. |
| Citation | Nine returned search locators addressed the staged copies. None carried a verified Mindgarden source revision. Direct read returned the supplied r1 or r2 frontmatter and a checksum of the indexed copy. The read checksum differed from the staged pre-index bytes after reindex added frontmatter. |
| Scope | With the Atlas project selected, the direct Board query returned zero. The same trusted caller could expand the search to all projects and retrieve the Board note. Atlas context carried the authored Board identifier in its text and unresolved relation metadata. It did not resolve the Board note or emit its title or body. Other native graph controls were outside this bounded comparison. |
| Restart, edit and deletion | A fresh CLI invocation repeated the expected result. After a human edit and explicit reindex, the same ID returned the copied r2 Friday value without the Wednesday text. Deleting a disposable Markdown input and reindexing removed it from results. |
| Revocation and expiry | Reindex preserved both copies and continued returning the note marked `revoked` and the note whose expiry marker was in 2000. These are authored fixture markers. No native mapping from Mindgarden session revocation or TTL was established, and the native system clock was not advanced to the future fixture boundary. |
| Rebuild and removal | One SQLite database was removed and rebuilt, and the new search retained the corrected result. Filesystem removal cleared the owned copy and its index without modifying the canonical fixture. This does not recall copies already delivered elsewhere. |
| Write behavior | The explicit index command changed all 12 staged Markdown files. Subsequent search and read commands changed none of those files. |

Basic Memory returned 1,102 bytes of result bodies across the fixed searches, including the additional historical hit. This is not the complete JSON exchange. Its median invocation was 9,630 ms, including process startup and tracing. Mindgarden’s median search was 355 ms in process and the literal scan took 0.57 ms. These samples describe the replay paths and cannot rank warmed service latency.

## Recommendation

Keep Mindgarden’s reviewed-memory baseline. Basic Memory showed useful local lexical retrieval and index recovery. It did not improve the fixed ranking result and could not stand in for exact reviewed source references, scoped session revocation or expiry. The additional index, its writes, and the work of checking and replacing each exported copy do not solve a demonstrated problem for this workload. Stop candidate adoption here. Preserve the native receipts so a later evaluation can reproduce the boundary failures and distinguish them from unsupported features.

The smallest improvement suggested by the experiment is to exercise more current-versus-historical queries against the existing retrieval policy before changing providers. If a later consumer needs external retrieval, qualify an optional disposable projection from authorized reviewed snippets, with exact source manifests, restricted link metadata, explicit refresh and removal, and a separate license review. Future exports can be blocked after revocation. Copies already handed to another tool still need that tool’s own removal policy.

## Reproduce the evidence

The qualification consumes only the checked-in synthetic fixture. Keep the upstream checkout and candidate runtime outside the Mindgarden repository. Fetch pinned public source and dependencies before running the comparison. No live provider credentials, personal exports, or hosted jobs are involved.

```bash
git diff --exit-code a2d86918d9fe6c86a99a068463a626bfe144a8bd -- \
  src contracts tests/support_v1.py tests/fixtures/compaction/retention-policy.json
PYTHONPATH=src python3.12 experiments/reviewed_memory/baseline.py \
  --workspace-parent "$MINDGARDEN_MEMORY_SCRATCH" > "$MINDGARDEN_MEMORY_SCRATCH/mindgarden.json"

git init "$BASIC_MEMORY_CHECKOUT"
git -C "$BASIC_MEMORY_CHECKOUT" fetch --depth 1 \
  https://github.com/basicmachines-co/basic-memory.git 1dfd148a4aca198cfb3e1c0808fe82ca7315bc29
git -C "$BASIC_MEMORY_CHECKOUT" checkout --detach FETCH_HEAD
uv sync --project "$BASIC_MEMORY_CHECKOUT" --frozen --no-dev --python python3.12
python3.12 experiments/reviewed_memory/basic_memory_probe.py \
  --upstream "$BASIC_MEMORY_CHECKOUT" \
  --corpus experiments/reviewed_memory/corpus.json \
  --scratch-directory "$MINDGARDEN_MEMORY_SCRATCH" > "$MINDGARDEN_MEMORY_SCRATCH/basic-memory.json"

python -m experiments.reviewed_memory.check_comparison
```

`MINDGARDEN_MEMORY_SCRATCH` is an existing disposable directory outside the repository. `BASIC_MEMORY_CHECKOUT` is a new directory for a shallow upstream checkout. The Basic Memory probe needs Linux with user namespaces, Bubblewrap, and `strace`. The checker reads the committed baseline and Basic Memory receipts by default. To summarize a fresh run, add `--baseline "$MINDGARDEN_MEMORY_SCRATCH/mindgarden.json" --candidate "$MINDGARDEN_MEMORY_SCRATCH/basic-memory.json"`. It verifies the fixture digest, query and lifecycle inventories, and exact result memberships. The raw receipts carry the evidence authority and limits.

The [Mindgarden receipt](../../experiments/reviewed_memory/observed-mindgarden.json) records the Python 3.12 timings. The Python 3.13 replay has the same non-timing SHA-256 `8dd015a8b3ccb295d9c2618cf8721fe7d2b254d98cdb67f9d473c5cfe5e2e025` after removing `elapsed_ns` from each query lane and serializing sorted compact JSON. The fixed corpus checksum is shared by both observation files.
