# Build a reviewed garden brief

A first sweep is a curation pass. Start with a small collection and choose
the observations worth keeping, their exact evidence, unresolved questions,
and useful links to existing notes. Willow Garden provides a fictional
example with reviewed career, studio, household and financial notes.

## Where the work belongs

```mermaid
flowchart LR
    A["Selected source files"] --> B["Capture and normalize"]
    B --> C["Propose notes and links"]
    C --> D["Review"]
    D --> E["Portable garden records"]
    E --> F["Garden brief and assistant entry point"]
    B --> V["Private source vault"]
    F --> V
```

| Step | Output |
| --- | --- |
| Capture and ingest | Immutable originals, normalized artifacts, hashes and exact evidence locators. |
| Curation | An evidence-bound proposal for a durable note, summary, claim, or link. The proposal can come from a reader or an assistant. |
| Review | The operator decides what to keep. Approved entries record their reviewer, uncertainty and provenance. |
| Build | Mindgarden projects the approved, authorized view into a compact brief and the existing versioned assistant entry point. |

During the first sweep, compare each proposed entry with the knowledge already
in the garden. Keep notes that answer a recurring question. Link them to the
sources and to the related notes the reader can actually use. Preserve
competing accounts and leave unsupported questions open. The
[existing gardenize plan](curation-plans.md) records the evidence references and
review decision. Capturing a file supplies evidence for the proposal.

## See the fictional result

From the source checkout, use Python 3.12 or 3.13 and choose a new owned
directory outside Git. On the earlier macOS setup,
the Homebrew interpreter is `"$(brew --prefix python@3.13)/bin/python3.13"`.

```bash
python3.13 -S scripts/garden_brief_demo.py --workspace "$HOME/mindgarden-brief-demo" --require-source
```

Open `GARDEN-BRIEF.md` for a reading map, `llms.txt` for the
`mindgarden.agent-entrypoint/v1` JSON ledger, and `CURATION-REVIEW.md` for a
human review checklist. The review packet shows the proposed note and both
reported dates, three verified line excerpts, and two proposed links to exact
reviewed note revisions. It identifies ChatGPT as the author and leaves the
review decision open. [Fictional sweep proposal](../examples/mock-garden/manual-sweep.md)

The rehearsal previews the plan twice, reopens the selected text through the
existing evidence authority, and verifies the excerpt checksums. It checks
that the preview leaves the garden, brief, and entry point unchanged, then
prints a receipt with each output checksum. Two fresh workspaces and a repeat
in an existing owned workspace produced identical receipts and files. The
rehearsal blocks network access, uses zero model calls, and writes owner-only
files. Review is required before the candidate can contribute to the brief.

## Use a current authorized view

From an installed environment, pass explicit local bindings and the current
session.

```bash
mindgarden brief --local-config "/private/bindings.json" --scope "/private/session.json"
mindgarden brief --local-config "/private/bindings.json" --scope "/private/session.json" \
  --check "/private/GARDEN-BRIEF.md"
mindgarden llms --repository-root "/private/garden" \
  --local-config "/private/bindings.json" --scope "/private/session.json"
```

The brief is read-only and prints Markdown to stdout. Its selection fits the
session's result and byte limits. Typed relationships are included when the
session grants graph access and both endpoints fit. The heading and notes
describe only the authorized bounded view. Use an evidence-enabled session
to reopen the exact source references. The entry point lists stable records
and sources; a caller uses the existing scoped retrieval commands with an
explicit session and request budget. See [research](scoped-research.md) and
[reviewed retrieval](v1-retrieval.md).

Keep saved copies in their authorized workspace. `brief --check` rebuilds the
human view and compares the exact bytes. After a reviewed change, create a
fresh authorized session and rebuild. Revoked, expired, or revision-stale
authority fails before the projection returns bytes. The focused tests also
check that unreviewed and restricted records change neither the brief nor the
entry point, including their represented revisions.

## Rehearse the same request after a local move

Use `--prove-relocation` with a private fictional workspace. The normal brief,
entry point, and review packet stay available in that workspace. The proof
also saves an owner-only `RESEARCH-REQUEST.json` built from the entry point.
It selects one reviewed note by exact reference and reopens one exact source
citation, with a two-step budget and zero model calls.

```bash
fictional_workspace="$HOME/mindgarden-relocation-demo"
python3.13 -S scripts/garden_brief_demo.py --workspace "$fictional_workspace" \
  --require-source --prove-relocation
PYTHONPATH=src python3.13 -m mindgarden research \
  --local-config "$fictional_workspace/.mindgarden-visit/bindings.json" \
  --scope "$fictional_workspace/.mindgarden-visit/scope.json" \
  --input "$fictional_workspace/RESEARCH-REQUEST.json" --diagnostic-format json
```

The rehearsal uses an independent disposable copy. It previews and applies
the vault's digest-bound relocation, moves the copied garden, and makes both
previous paths unavailable while retaining the original vault for the check.
After rebinding, the brief, versioned entry point, research result, and
verified evidence still match byte for byte. Direct lexical search finds the
same reviewed note and citation using the default local query engine.

Changing reviewed metadata then changes the authorized garden revision.
The old session fails before reading evidence or producing output. A fresh
session still refuses the old request until its selected garden revision is
updated. The rebuilt brief and fresh request preserve the unchanged note
body and source revisions. The printed receipt identifies these checks by
portable checksums. [Vault recovery](source-vault.md#portable-backup-and-relocation) · [Scoped research](scoped-research.md)

## How a future graph format would fit

The portable garden records and source vault own the reviewed entries and
original evidence. RDF models relationships. JSON-LD can serialize that RDF
graph, and PROV-O describes the lineage of source revisions, transformations,
and review activities. The brief can later point to the matching authorized
projection by represented revision. Its exact garden, record, and evidence
identities would come from the current contracts. A small, locally pinned
projection is the proposed evaluation in
[#91](https://github.com/egohygiene/mindgarden/issues/91). The Markdown brief and
current JSON ledger are usable on their own.

This is the fictional first-pass checkpoint for
[#162](https://github.com/egohygiene/mindgarden/issues/162). Model automation,
a live provider connection and the private Drive pilot have their own
roadmap checkpoints. [Roadmap #161](https://github.com/egohygiene/mindgarden/issues/161)
