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

Start at the authorized garden entry point. Use subjects and open questions in
the brief to choose one domain or concern. Open only the reviewed references
needed for that task through scoped search, a bounded context pack, or a graph
read. Use a separate exact evidence request when the original wording matters.
Recent and historical questions can use those same tools with their explicit
selections and current grants. A brief is a reading map for this progression.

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

For a task already recorded in local work state, an explicitly granted session
can use `work-state resume` to read the next action and a one-record version of
the same entry point. The task remains in the private work store. The ordinary
garden brief and `llms.txt` retain their existing content and review scope.
[Resume with exact evidence](work-state.md#resume-one-task-with-the-agent-entry-point)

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

## Rehearse the optional linked-data companion

The portable garden records and source vault own the reviewed entries and
original evidence. The [#91 evaluation](evaluations/scoped-linked-data.md)
projects a selected RDF graph as JSON-LD with a pinned inline context and
PROV-O lineage. The source-only companion takes an exact approved record
present in the current brief and `llms.txt` ledger, reopens its selected
citation under current authority, and projects that same record and provenance.

```bash
fixture_workspace="$(mktemp -d)/willow"
python -S scripts/garden_brief_demo.py --workspace "$fixture_workspace" --require-source
PYTHONPATH=src python -B -m experiments.scoped_linked_data.brief_handoff \
  --workspace "$fixture_workspace"
```

Open `linked-data-companion/from-brief.md` for the relative graph link and its
exact byte checksum. The companion identifies the authorized source and record
revisions. Rebuild or verify it with current graph, context and evidence grants.
A matching checksum identifies the bytes, while permissions still come from the
live session. Keep the Markdown brief, versioned entry point, and ordinary JSON
context pack as available entry points. Production delivery and interoperability
review stay with [#213](https://github.com/egohygiene/mindgarden/issues/213).

## Review the fictional proposal

The checked-in ChatGPT-attributed first pass contains a proposed procedure and
two candidate links. The offline rehearsal verifies their evidence and keeps
the proposal pending. The operator can approve, reject, or defer those items
individually. After an explicit decision, work from a separate copy of the plan
and run a fresh preview before any apply. Record both disputed delivery dates
and the missing agreement. A reviewed copy changes only its designated local
garden, and its approved records and links drive the rebuilt brief through the
existing [curation flow](curation-plans.md#human-authority).

The [review rehearsal](../tests/test_garden_brief_review.py) makes that transition
in a disposable copy with a fictional test reviewer. It reopens three cited
excerpts, checks both exact link targets, and verifies that the checked-in
proposal and original evidence retain their original bytes.

This is the fictional first-pass checkpoint for
[#162](https://github.com/egohygiene/mindgarden/issues/162). The operator's
disposition stays in #213. Model automation, a live provider connection and the
private Drive pilot have their own roadmap checkpoints. [Roadmap #161](https://github.com/egohygiene/mindgarden/issues/161)
