# Offline closeout sprint

The review stack began at main `410e038` and used the order below. The combined
branch is `fix/17-public-garden-reading`. The checks use fictional and public
fixtures. GitHub's automatic checks run separately from local checks.

| Issue | Draft | Bounded result | Remaining acceptance |
| --- | --- | --- | --- |
| #48 bookmarks | [#179](https://github.com/egohygiene/mindgarden/pull/179) | The pinned Mindcap delta expires the old review and preserves both originals. The cleaned HTML re-imports with exact titles, URLs, and folders through Akashic's pinned parser. | Native bookmark import, recurring private adoption, and per-item public Akashic approvals. The managed test browser disabled native import. [Bookmark pilot](bookmark-pilot.md) |
| #162 garden brief | [#180](https://github.com/egohygiene/mindgarden/pull/180) | The private review packet rebuilds from the existing fictional proposal, reopens three exact evidence spans, and verifies two reviewed target revisions. | Human review of the proposal, operator workspace acceptance, and the separate optional #91 graph-format evaluation. [Garden brief](garden-brief.md) |
| #43 and #44 Decisions | [#181](https://github.com/egohygiene/mindgarden/pull/181) | The public projection rejects evidence with mismatched repository ownership. The pinned shared renderer rebuilds identically and preserves sibling routes. | Hosted approval, inherited revision and inferred relation labels, shared landmark corrections, and broader narrative and private authority. [ADR projections](adr-projections.md#bounded-local-decisions-preview-and-provenance-check) |
| #165 booklet | [#182](https://github.com/egohygiene/mindgarden/pull/182) | Studio reviews the fixture period, timezone and accounts, then traces a correction through a separate approval, PDF and evidence manifest. Both saved editions are verifiable. | Operator-selected private inputs and separately authorized provider-assisted authoring. [Assistant pilot](studio-assistant-pilot.md) |
| #31 scope | [#183](https://github.com/egohygiene/mindgarden/pull/183) | Studio clears stale private views and checks current authority when downloading context or copying diagnostics. | Host assurance and cross-organization declassification. Copies already saved remain under operator control. [Studio](mindgarden-studio.md) |
| #164 chat | [#184](https://github.com/egohygiene/mindgarden/pull/184) | A real browser exercises graph-selected scope, exact citations, cancel and resume, conflicting evidence, and bounded fallback on simulated provider failure. | The qualified live Codex flow under #163 and selected private capture under #87. [Assistant pilot](studio-assistant-pilot.md) |
| #17 public garden | [#185](https://github.com/egohygiene/mindgarden/pull/185) | Static-host tag links, public metadata, keyboard reading, and large text on a narrow branded mount work through the pinned Quartz adapter. | Neutral-theme contrast, native screen-reader checks, full manual WCAG coverage, and hosted consumer qualification. [Rendered garden proof](rendered-closeout-evidence.md#public-reading-qualification--2026-12-06) |

## Reproduce the combined Studio checkpoint

Use Node 24, Python 3.12, Playwright, local Chromium, and a prepared axe-core
4.10.3 file. The browser probes run against loopback.

```sh
npm --prefix web ci --no-fund --audit=false
npm --prefix web run build
npm --prefix web test
PYTHONPATH=src python scripts/check_studio_assistant_browser.py \
  --chromium /usr/bin/chromium --axe "$MINDGARDEN_AXE" \
  --artifacts "$MINDGARDEN_STUDIO_ARTIFACTS"
PYTHONPATH=src python scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
```

The production build and 11 web tests passed. Chromium passed both the 1440 px
and 390 px chat and booklet checks with axe enabled. The scope check reproduced
the stale download on the main baseline, then verified revoked excerpt removal,
denied context download, and denied diagnostics copy in the fixed build. Studio
has one inherited Vite asset-resolution warning for `garden-cover.webp`.

Independent PDF extraction verified the original USD 2,259.76 net movement and
the corrected USD 2,159.76 and EUR 79.50 totals. The original and corrected
reports carry eight and eleven exact citations respectively. Their PDF SHA-256
digests are `e55fa030c9b9c468eb69fc78f43555c9f148e26665342d185aa9c05f98d81415`
and `3dff113c8796798fd99fe8d2d63eb3711cbaad7b92d72481d20292ad30f1ef2a`.

## Engine and compatibility checks

The combined Python 3.12 suite passed 120 cases on functional revision
`2968c09`, before the mobile title correction at `3a37a21`:

```sh
PYTHONPATH=src python3.12 -m unittest tests.test_garden_brief tests.test_curation \
  tests.test_studio_assistant tests.test_assistant_provider_contract \
  tests.test_monthly_booklet tests.test_visit_launch tests.test_local_web \
  tests.test_studio_model_routes tests.test_studio_diagnostics \
  tests.test_captured_bookmarks tests.test_decisions tests.test_decision_relationships \
  tests.test_site tests.test_portal tests.test_federation tests.test_reading_journey -q
```

The Python 3.13 compatibility slice passed 83 deterministic engine cases on
`2968c09`:

```sh
PYTHONPATH=src python3.13 -m unittest tests.test_garden_brief tests.test_curation \
  tests.test_monthly_booklet tests.test_captured_bookmarks tests.test_decisions \
  tests.test_decision_relationships tests.test_site tests.test_portal \
  tests.test_federation tests.test_reading_journey -q
```

The source distribution and wheel built locally with
`python -m build --sdist --wheel --no-isolation --outdir <distribution-directory>`.
A fresh virtual environment installed the wheel with a local `--no-index`
install. Installed `mindgarden --version`, `version`, `init --help`, and
`migrate --help` passed. Installed `validate`, `verify`, and `publish verify`
passed against `tests/fixtures/public-garden`. The isolated library verified
the same three-note v0 fixture. `python -m compileall -q src scripts tests
experiments/capture_handoff` and `git diff --check 410e038...HEAD` passed.
Ruff E7/E9/F found zero added diagnostics in the changed Python files and
retained 13 inherited line-style findings.

The pinned bookmark replay matched the committed receipt on the combined
branch. The exact command and source revisions are in the [bookmark
pilot](bookmark-pilot.md). The shared Decisions browser check intentionally
returns a nonzero result when the upstream findings are reproduced. The
[Decisions guide](adr-projections.md#bounded-local-decisions-preview-and-provenance-check)
records the passing owner proof and the upstream defects individually.

## Public garden rendering

The mobile title correction changes the shared CSS and only derived proof
hashes. The [public reading qualification](rendered-closeout-evidence.md#public-reading-qualification--2026-12-06)
records the prepared Quartz command. Pass `--variant small --variant alternate`
to reproduce the two exact branded layouts on `3a37a21`. Each pinned real
render emits 60 files and 11 sitemap URLs, rebuilds byte-for-byte, and passes
13 axe audits at 320 and 1280 px with zero violations and zero incomplete
findings. Browser checks include 200% text, a keyboard-first skip link,
graph focus, absence of remote requests, no-JavaScript tags and 404 recovery,
and exact public citations. A separate neutral theme rehearsal exposed
mobile overflow and two contrast failures. The rendered guide preserves those
findings and the manual and hosted acceptance boundaries.

Eight focused site, portal, and reading-journey tests passed on Python 3.12
after stacking the CSS change. Six corresponding site and portal tests passed
on Python 3.13. The exact garden-reference and reading-journey source proofs
rebuilt to the checked-in hashes. See the final command in the
[continuity handoff](../CONTINUITY.md).

The same browser command with `--variant empty --variant large` passed at
the preceding renderer revision `2968c09`. The empty build emitted 52 files.
The 205-record build emitted 262 files and retained the complete textual
relationship list above the interactive graph's 200-node limit. Those two
checks add ten axe audits with zero violations and zero incomplete findings.
The local 205-record build and durable output checks took 692.607 seconds
while other checks ran. The exact final CSS revision was exercised with the
two branded three-record layouts.

## Ordered merge and release-journey verification

On December 8, #179 through #184 merged in order after their exact-head Test
and release-preparation workflows passed. The merge at `42862ac` contains
all six qualified trees. Each PR targeted `main` after its predecessor merged.

The original #185 Linux workflow failed its standalone tests. Local discovery
at `014b525` reproduced a stale `site.revision` in the release journey fixture.
That revision includes the updated Quartz CSS and JavaScript. A fresh source
rebuild changed only that field. The fixture now pins the reproduced revision.

```sh
python3.12 -m unittest discover --start-directory tests --pattern test_release_journey.py --verbose
python3.13 -m unittest discover --start-directory tests --pattern test_release_journey.py --verbose
```

Two cases passed on each interpreter. The corrected #185 reruns the automatic
workflows. The prior failure stays in the [original Test run](https://github.com/egohygiene/mindgarden/actions/runs/47680460565).
