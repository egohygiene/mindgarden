# Document/PDF checkpoint (#35)

This draft implements an optional local PDF source adapter over the existing
captured-byte ingestion/plan/apply service. The Python engine still has no runtime
dependencies. [ADR-0023](decisions/ADR-0023-document-classification-and-local-reader.md)
is proposed, with null approval. It does not supply Hygiene or Realm assurance.

## Classification and authority

A document defaults to restricted. With no classification review, the service
returns `RUNTIME_UNVERIFIED` before reading the input, running a parser or creating
temporary files. Restricted/encrypted and mixed organization/personal inputs are
also unavailable in this ordinary filesystem runtime. Normative Hygiene #39/#40,
Realm #25/#60, encryption/key broker and confidential runtime evidence remain
external dependencies.

For a **new ordinary or wholly synthetic input**, supply a
`mindgarden.document-classification/v1` document: `kind: initial-classification`,
exact `source_sha256`, complete supported `scope`, human `authority` and approved
`review` with reviewers, timestamp and rationale. This is a trusted local operator
assertion, not authenticated organizational authority. It never changes an
existing restricted record. Derived knowledge remains unreviewed until separately
curated. Source records stay excluded from publication. The shared ingestion
service joins declared source scope with garden scope before normalization; a
custom adapter cannot weaken it.

## Optional adapter and evidence

Select an absolute `--tool-directory` containing regular `pdfinfo` and
`pdftotext` executables. No PATH lookup, tool installation or remote acquisition
occurs. The verified local implementation is Linux/Poppler **25.03.0**, using
`pdfinfo -` and `pdftotext -bbox-layout -enc UTF-8 - -`. Executable versions,
SHA-256 values, normalization and bounds enter the portable document bundle and
plan digest. Changed input, review, configuration, tool bytes or target invalidates
application before persistent blob writes.

The adapter matches the initial-classification digest against the exact captured
bytes it will give the reader. An input that changes before capture fails with
`DOCUMENT_CHANGED` before parsing. If the file changes after capture, the plan
still describes the reviewed bytes and application checks the file again before
writing any blob.

Temporary stdout, stderr, working directories and HOME/cache/temp variables stay
inside the selected initialized vault; owned scratch is removed on normal errors
and completion. Each process receives source bytes over stdin, a small clean
environment, a 15-second timeout, CPU/memory/file/core limits and bounded output.
Original filenames and raw parser errors are not returned in diagnostics. This
is resource containment, not a confidential or network isolation attestation.
Host libraries, crash/power-loss cleanup and OS-level isolation remain limitations.

Immutable original PDFs, embedded assets and active content are preserved as
untrusted bytes. They are never executed or fetched. Each normalized page is
`mindgarden.document-page/v1`: page number, geometry, text, ordered words, bounding
boxes and exact UTF-8 byte spans. Text joins words with spaces and lines with LF;
its offsets do **not** claim to address PDF byte positions. `json:/text` addresses
the exact page evidence; `json:/words/N/text` addresses an individual word through
the ordinary evidence service. Source metadata links the original hash and page.
A separate `mindgarden.document-bundle/v1` records page hashes, parser profile,
classification review, attachment preservation and explicit extraction losses.
Complete output has consecutive original page numbers starting at one. The
adapter owns the original hash on each page and rejects any reader-supplied
replacement. Complete reader output requires nonblank text on every page. Each
non-separator byte in normalized text must fall within a
recorded word span. Inconsistent page or parser metadata returns a fixed
`DOCUMENT_MALFORMED` diagnostic.

Reading order is estimated. Semantic sections, tables, complex layout fidelity,
OCR, office formats and attachment extraction are deferred. A complete bundle is
required: `DOCUMENT_OCR_NEEDED`, `DOCUMENT_PARTIAL`, `DOCUMENT_ENCRYPTED`,
`DOCUMENT_MALFORMED`, `DOCUMENT_UNSUPPORTED`, `DOCUMENT_UNAVAILABLE` and
`DOCUMENT_LIMIT` are explicit failures with no successful partial ingestion.

## CLI and verification

`mindgarden document` accepts `--local-config`, `--garden-id`, `--vault-id`,
`--input`, `--source-id`, `--title`, `--origin`, `--owner`, `--rights`, `--captured`,
`--classification-review` and `--tool-directory`. First use `--plan`; inspect its
private result, then repeat the inputs with `--apply --plan-digest SHA256`.
`--diagnostic-format json` emits sanitized stable diagnostics. No model is needed.

```bash
.venv/bin/python -m unittest tests.test_documents tests.test_source_adapters tests.test_v1_contracts -q
.cache/python313/bin/python -m unittest tests.test_documents -q
.venv/bin/python scripts/document_demo.py --workspace .cache/pdf-proof \
  --tool-directory /usr/bin --require-source --report .cache/pdf-proof.json
```

The first two commands pass 20 and 8 tests respectively. Unit tests use a recorded
synthetic reader port, explicitly independent of installed PDF tools. The third
command proves the real optional tools here against six committed synthetic
states, page/layout golden, duplicate imports, immutable originals, removed
scratch and a valid garden. It records actual parser versions/hashes; no other
Poppler version, native platform or confidential consumer is claimed tested.
The exact command/workspace used at this checkpoint is in the sprint handoff.

The local evidence covers ordinary synthetic files. Verified confidential
storage and execution remain the open #35 dependencies. OCR, office adapters
and any real private consumer work are separate follow-ups. See [#45](https://github.com/egohygiene/mindgarden/issues/45)
for the ordinary mixed-source recovery proof.


## Managed parser processes

The Linux local runner cleans its started process group after timeout and normal parent completion, uses owner-only file creation defaults and points standard child temporary/cache/config/data/state paths at the supplied vault workspace. Synthetic descendant, permission and diagnostic regressions and the actual six-state Poppler receipt are in [the privacy follow-through](privacy-storage-followthrough.md). This is bounded resource/lifetime management, not containment of an executable that escapes its process group or host/network/encryption assurance. Restricted inputs still fail before parsing.

## Reviewed input and page provenance checkpoint

On the preceding implementation, two focused tests produced five failing
assertions. Replacing a synthetic file between the classification and parser
reads produced a plan under the old approval. Reader fixtures could also
substitute the original hash, reorder or skip pages, and append text outside
the word spans. The hardened adapter rejects each case. A multibyte fixture
proves that page and word selectors return the expected UTF-8 bytes and that
changing the input during parsing leaves no new vault objects on apply.

```bash
python3 -m unittest tests.test_documents tests.test_pdf_process_lifecycle tests.test_source_adapters tests.test_v1_contracts -q
python3.13 -m unittest tests.test_documents tests.test_pdf_process_lifecycle tests.test_source_adapters tests.test_v1_contracts -q
python3 -m unittest tests.test_mixed_vault_workflow -q
proof=$(mktemp -d /tmp/mindgarden35-poppler.XXXXXX)
python3 -S scripts/document_demo.py --workspace "$proof/work" \
  --tool-directory /usr/bin --require-source --report "$proof/report.json"
cmp "$proof/report.json" docs/evidence/privacy-pdf-native.json
```

The focused suites passed 29 cases each on Python 3.12.14 and 3.13.5. The
mixed-vault recovery test passed on Python 3.12.14. Poppler 25.03.0
reproduced all six states and the existing native receipt byte for byte,
including the original, normalized page and tool hashes.
