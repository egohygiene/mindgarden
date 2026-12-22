# Public ADR metadata projection

`mindgarden decisions` consumes an explicitly supplied
`egohygiene.observatory.repository-intelligence-read-model/v1` with an exact input
SHA-256 and represented Git commit. It emits `mindgarden.adr-projection/v1` JSON
to stdout. It reads no repository history, garden registry, HTML, source body or
private decision. Canonical ADR bodies remain in their owning repositories.

```bash
mindgarden decisions --input "/explicit/public/read-model.json" \
  --input-sha256 "<reviewed-exact-input-sha256>" \
  --represented-commit "<represented-full-git-commit>" --max-bytes 65536
```

Nodes preserve canonical source URLs, exact revision, owner/date when supplied,
lifecycle, implementation status and upstream human disposition independently.
Missing non-proposed approval, unknown/inferred lifecycle, private evidence and
stale records are withheld before edges, backlinks and context are generated.
Superseded/rejected history remains metadata when its disposition is supplied.
Context selects accepted records; `--include-proposed` explicitly includes labeled
proposals as untrusted context. It never changes their status or review authority.

The adapter supports supersedes, superseded-by, amends, depends-on, conflicts-with
and related-to between authorized nodes. Authoritative and inferred edges remain
distinct. Unknown relationship kinds are not projected. Byte overflow rejects the
whole output instead of silently omitting decisions. Identical inputs rebuild
identically and contain no machine paths or denied-record counts.

This is a public-only metadata adapter, not an alternative ADR validator or a
private session interface. The producer must run the pinned Hygiene/EgoLint/Relay
validation; caller-supplied JSON cannot establish real approval merely by carrying
an assertion. The output explicitly preserves upstream assertions only. Existing
source citations expose the full context, constraints, alternatives and
consequences; those narratives are not extracted or copied into `.garden` here.
Private/inherited cross-garden projections, federation composition and accepted
UI integration remain parent #44 scope. #41 backfill is still gated.

Synthetic input provenance is recorded beside the fixture. Six focused tests cover
repeatability, provenance, lifecycle, lineage/inference, private canaries, changed
commits, budgets and CLI digest binding. ADR impact: this read-only adapter applies
existing ownership; it does not ratify any Mindgarden proposal.

## Explicit public artifact relationships

Add `--include-related` to include one-hop artifacts around the admitted decision
nodes. This opt-in extends the same v1 output with `artifacts`, typed `edges`,
backlinks and explained context entries; ordinary existing output stays compact.
Supported artifact kinds are repository, roadmap step, issue, pull request, commit,
check, release and deployment. Relationships use the actual Hygiene vocabulary
subset: blocks, depends-on, evidences, implements, informs, tracks and verifies.
Existing decision lineage types remain supported. Inferred links remain labeled.

Only current, public, source-backed targets enter the graph. Immutable Git evidence
may explicitly have `not_applicable` freshness. Context adds artifacts only when
linked directly to an explicitly selected accepted decision (or an explicitly
included proposal). Provider state such as merged/closed/success is an observation,
not knowledge approval. Related context stays untrusted and identifies the selected
decision, relationship and assertion. Whole-output byte overflow rejects the result.

Every artifact preserves its canonical owner URL, repository, source revision when
available, observation time and the snapshot commit in which it was represented.
An issue observation with no immutable revision stays null; a commit keeps its own
commit hash instead of being relabeled with the snapshot's commit. Cross-repository
decisions retain their own exact canonical blob/revision. Organization-scoped
references are labeled `organization-scope-reference`; this is **not** a grant of
inherited policy or a conclusion that a decision applies to this consumer.

Private/stale/unknown/unavailable targets are withheld before generated identities,
titles, context, backlinks or counts. Coverage always says
`selected-current-public-inputs-only`; raw producer counts are never copied. Unknown
source revisions, mutable Git source URLs, credential/query URLs, duplicate eligible
source IDs, unsupported read-model versions and malformed metadata fail closed or
are withheld. The adapter does not fetch targets or infer new canonical nodes.

Claims, architecture-component/projection kinds and a private/inherited authority
interface need actual owning contracts; this checkpoint does not invent those
Repository Intelligence kinds. Full ADR narratives stay in canonical source files.
Private federation and real consumer acceptance remain parent #44 scope.

## Supported owner composition proof

The refreshed Relay #115 tracker is closed/delivered, with its real Identity
collector evidence; the earlier blanket missing-collector assumption is superseded.
The existing #41 historical/human disposition gate remains independent. This batch
uses current supported public source contracts, not another renderer or normalizer.

The synthetic `relationships-projection.json` passes the pinned Hygiene schema and
semantic validator; Observatory normalizes it byte-equivalently into
`relationships-snapshot.json`; Mindgarden emits the exact relationship golden;
Relay's native snapshot validator and Decisions renderer consume **the same**
machine-readable snapshot with all three decision source URLs preserved. No
rendered HTML is reverse-parsed into knowledge. No consumer site is deployed.

[Owner revisions and file hashes](../tests/fixtures/decisions/owner-inputs.json) bind
Hygiene `d51043f`, Observatory `7f399a0` and Relay `5de7083`. The
[receipt](../tests/fixtures/decisions/owner-proof.json) records three decision nodes,
six related artifacts, eight typed edges/context entries and exact input/output
digests. All disposition/collection claims in this fixture are synthetic, not
proof of human acceptance or complete canonical ADR-source conformance.

Acquire these recorded **public** revisions separately and unpack the manifest's
paths under `hygiene/`, `observatory/` and `relay/` in an explicit owner-source
folder. Then, with development test dependencies available:

```bash
python3 scripts/verify_decision_relationships.py \
  --owner-sources /explicit/pinned-owner-sources --require-source
```

The executable proof verifies every pinned source file before import and blocks
network/process calls during processing. Its engine-origin guard supports an
installed engine with `--require-installed`. This is process-level test evidence,
not a confidential-host isolation certificate. The ordinary engine remains
standard-library-only and does not install owner runtimes or development tools.

The supported **Observatory read-model envelope is exactly `1.0.0-alpha.2`**.
Hygiene alpha.1/alpha.2 are upstream projection versions which Observatory can
normalize; they are not interchangeable read-model envelope versions. The final
owner-contract comparison tightened this guard and adds explicit alpha.1-envelope
rejection, matching the pinned native consumer instead of inventing support.

## Bounded local Decisions preview and provenance check

Mindgarden checks that each GitHub evidence URL names the source's declared
repository before emitting decisions, related artifacts, backlinks or context.
A regression against the pinned synthetic snapshot covers a mismatched inherited
decision and a mismatched issue link. Both were accepted at `410e038`. The fix
withholds both sources and their dependent links. The original owner golden
rebuilds byte-for-byte on Python 3.12.14 and 3.13.5. All 26 focused decision and
portal tests pass on each interpreter, in 185.001 s and 194.003 s respectively.

GitHub evidence binds the revision at the route immediately after the owning
repository. A decision requires a pinned `/blob/<commit>/<file>` link. Pinned
commit and tree links can supply related provenance. Synthetic cases verify
that a revision-like file or directory name under a branch or tree cannot
substitute for the actual decision pin. Dot segments and escaped separators in
GitHub Git paths are withheld because URL normalization can change their route.
Ordinary quoted filenames and exact source line anchors are retained.

The browser check reuses the same pinned Relay renderer and assets. It builds
the synthetic snapshot under `/intelligence/` in a disposable portal. The 22
files rebuild identically and the existing `/garden/`, `/decisions/`, and
`/history/` siblings retain their exact bytes. The check exercised keyboard skip
and supersession links, all three exact canonical ADR URLs, authority filtering
with a reloadable URL, and a comparison whose swapped order survives reload.
Canonical links remain visible with JavaScript disabled and with print CSS
applied. Empty, unavailable, stale and partial states render separately, and a
mismatched commit fails before rendering. The Decisions page SHA-256 is
`86fc8ca6ab7a196ae860a50b1a725b515fac6ed698e8dd7796d067be6be9ff79`.

Relay's decision card uses the enclosing snapshot commit for its visible
revision label. The inherited ADR still links to its correct owning repository
and pinned commit.
[Relay decision card](https://github.com/egohygiene/relay/blob/5de708368b42601e140c58f4ab8f305fe2dc5c82/actions/repository-intelligence/scripts/generate_repository_intelligence_site.py#L1732)

Observatory's Decisions view expands a tracked issue into an entity reference,
dropping the relationship's inferred assertion. Relay consequently shows the
issue's authoritative state assertion for the row. Mindgarden's typed
projection preserves the inferred edge.
[Observatory Decisions projection](https://github.com/egohygiene/observatory/blob/7f399a0b32a1abdd1283ef8bf06b8c3cda703636/src/observatory/intelligence.py#L532)

Chromium 151.0.7922.173 with Playwright 1.62.0 and axe-core 4.10.3 found the same
three landmark violations at 1440, 390, and 320 px. Relay's shell exposes two
banner landmarks (`landmark-no-duplicate-banner` and `landmark-unique`), and its
command-bar controls sit outside the page landmarks (`region`). All widths had
zero horizontal overflow. `aria-prohibited-attr` and `color-contrast` require
manual review. The report includes the failing node selectors and both
provenance results for each viewport.
[Relay page shell](https://github.com/egohygiene/relay/blob/5de708368b42601e140c58f4ab8f305fe2dc5c82/actions/repository-intelligence/scripts/generate_repository_intelligence_site.py#L2417)

Run the focused checks with the owner sources prepared as above. The Chromium
command reports the observed gaps and exits 1. It uses an installed Playwright
package, a local Chromium executable, and a local axe-core bundle. Browser
requests stay on loopback. The optional output directory must be a new path
under an existing directory without symlinks. The check saves the byte-verified
static preview before the browser audit, so `decisions/index.html` remains
available for local inspection even when browser checks fail.

```bash
export DECISIONS_OWNER_SOURCES="/path/to/pinned/owner-sources"
export DECISIONS_AXE_SCRIPT="/path/to/axe.min.js"
export DECISIONS_PREVIEW="/path/to/existing/scratch/new-decisions-preview"
PYTHONPATH=src python -m unittest tests.test_decisions tests.test_decision_relationships tests.test_portal -q
set -o pipefail
python scripts/verify_decision_relationships.py \
  --owner-sources "$DECISIONS_OWNER_SOURCES" --require-source \
  | cmp - tests/fixtures/decisions/owner-proof.json
python scripts/check_decisions_preview_browser.py \
  --owner-sources "$DECISIONS_OWNER_SOURCES" --chromium /usr/bin/chromium \
  --axe-script "$DECISIONS_AXE_SCRIPT" --output-directory "$DECISIONS_PREVIEW"
```

The local proof uses a pinned synthetic read-model fixture. The pull-request
workflow uses its own Relay revision. Its historical successful run has no
retained artifact available for inspection. Live `/decisions/` composition,
current pull-request artifact evidence and manual accessibility acceptance
remain with #43. Historical migration now lives in #213, and human decision
dispositions remain with #42. #44 tracks broader narrative, relationship and
private/inherited authority criteria.
[Historical preview run](https://github.com/egohygiene/mindgarden/actions/runs/43345132986)
