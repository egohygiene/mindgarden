# Try the local Studio assistant pilot

The pilot connects one reviewed garden view to a context preview, a
fictional assistant reply, and a cited January 2026 finance booklet.
Use Willow Garden from the source checkout to rehearse the flow before
selecting real sources. [Workflow #161](https://github.com/egohygiene/mindgarden/issues/161)

## Start the fictional pilot

From a clean checkout, use Node 24 for the build and Python 3.12 or 3.13 for the visit.

```bash
npm --prefix web ci
npm --prefix web run build
PYTHONPATH="$PWD/src" python3.13 -m mindgarden visit \
  --interface studio --demo --assistant fixture \
  --workspace "$HOME/mindgarden-assistant-demo"
```

On the earlier Homebrew setup, use
`"$(brew --prefix python@3.13)/bin/python3.13"` for the interpreter if
`python3.13` is outside your PATH. Open the full terminal link. Keep the
same workspace for another visit or choose a new empty private directory.

## Take the tour

1. Open **Chat** in Studio or start from a reviewed note. On the garden
   lens, ask about accessibility. Review the selected note text and
   exact citations before running the fictional reply.
2. Choose **Open cited source** to open the matching excerpt in the note reader.
   Return to **Chat**,
   choose the **Finance** lens, and select **Entire permitted garden**
   to leave the career note. Ask what the spending notes say about
   monthly finances. Review the context and run the fictional reply,
   then choose **Open consultation booklet**.
3. In the **Finance** lens, ask “Make me a simple booklet for last month.”
   Run the fictional reply and open **Consultation booklet**. The
   rehearsal treats January 2026 as last month. Confirm the month,
   UTC timezone, and the three named accounts. Preview the packet.
   Review the coverage, totals by currency, unresolved items and open
   questions. Expand the transactions and exact source citations.
   Approve the preview and download the PDF and its evidence manifest.
4. Select **Open fictional correction**. The correction replaces the
   reviewed USD payroll and adds two EUR rows. The original preview is
   superseded for this visit. Approve the corrected draft and download
   its separate PDF and manifest. An already downloaded original
   stays available at its original path.

The assistant is fictional and runs offline. This visit uses the same
reviewed source boundaries as search and context, plus the existing
ledger and packet services for the booklet. Launching the ordinary
Studio visit keeps its existing graph, library, Sources and context
features.

## Authority and ownership

```mermaid
flowchart LR
    S["Studio chat"] --> P["Scoped context preview"]
    P --> A["Digest-bound dispatch"]
    A --> F["Fictional provider"]
    F --> R["Cited reply"]
    S --> C["Reviewed ledger packet"]
    C --> V["Booklet preview"]
    V --> D["Approved PDF and evidence"]
    P --> Q["Existing QueryContext and evidence"]
    C --> Q
```

- Studio keeps chat state in the tab. The local broker rechecks its
  pinned session, evidence, context limits and approval digest before
  sending the prepared input to the fixture. The browser can stop the
  stream. Navigating to a citation and back keeps the completed reply for
  the same turn. Editing the question, lens or focus clears the old reply and
  preview, so a new selection starts with a fresh review.
- The local visit uses its existing per-launch capability. Assistant
  and booklet calls use small JSON POSTs with the exact loopback
  origin. Prompt content stays in the request body. Replies and
  downloads inherit the session boundary.
- The fixture sends text and citations from the approved context. It
  reports gaps and qualifications. The UI treats its text as data. If a
  provider returns no usable reply, Studio offers the deterministic Context
  packs view under the existing session authority.
- The booklet uses the reviewed January request and the exact scope
  for the corresponding bundled edition. It binds the month, UTC
  timezone, accounts, calculation, source revisions and rendered PDF
  to the approval digest. The correction verifies the prior plan and
  switches the active edition for the running visit. The corrected
  manifest records the superseded plan digest. The renderer remains
  offline and performs no automatic sharing.
- A newly initialized demo workspace includes both editions. An
  existing demo workspace from before this change still supports
  its original booklet. Start another visit in an empty workspace to
  add the correction rehearsal without editing the old workspace.
- Fictional assistant mode uses a separately pinned source grant for
  the exact booklet inputs. The ordinary demo scope and other users'
  local scopes remain independently configured.

## Reproduce the rehearsal

The browser check needs Playwright and a local Chromium. Pass an
installed axe-core bundle with `--axe` to repeat the accessibility
check. `--artifacts` saves the fictional downloads and screenshots.

```bash
PYTHONPATH=src python -B -m unittest tests.test_studio_assistant \
  tests.test_assistant_provider_contract tests.test_monthly_booklet \
  tests.test_visit_launch tests.test_codex_app_server_probe \
  tests.test_local_web tests.test_package tests.test_scope_bundle_outputs -q
npm --prefix web run build
npm --prefix web test
python scripts/check_studio_assistant_browser.py --chromium /usr/bin/chromium
python scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
```

The browser rehearsal starts in **Connections**, opens the focused note, and
checks that **Ask about this note** selects the same exact reference in Chat.
It stops a streamed answer, starts a new response with the same reviewed
preview, then opens the exact cited excerpt in the note reader. A note with two
sources opens the selected second excerpt, and a changed note revision stops
before requesting evidence. The local reader verifies the authorized note
revision and exact source excerpt checksum before showing the text.
**Back to chat** returns to the completed answer. Changing the lens clears
its citations, and reloading the tab clears the chat and approval. The
rehearsal also checks that the two disputed dates and their uncertainty stay
visible, an unreviewed note looks the same as a missing one, and a question
without evidence returns an explicit gap. **Open context packs** starts
with a blank query if the provider is unavailable. A deliberate search can
reopen the same reviewed citation within the pack's byte budget.

The suites cover stale context and financial inputs, revocation,
stream interruption, a second offline adapter, and the classic
launcher. A fresh Git checkout reproduced the two-page Letter PDF
and evidence manifest byte for byte. The original worksheet
reconciles eight USD movements to a net of 2,259.76. The corrected
edition reconciles USD 2,159.76 and EUR 79.50 separately. The original
and corrected editions both identify the missing account, the partial
January coverage, the refund, paired transfers, and the unresolved
movement. Source IDs, represented revisions, locators and SHA-256
checksums accompany both editions.

## Scoped chat checkpoint

| #164 acceptance | Local evidence |
| --- | --- |
| Ask from the note or permitted garden | The fictional browser starts from the focused note, previews under its exact reference, then changes to the permitted garden and Finance lens. Each turn visibly carries its reviewed selection. |
| Authorize inputs before provider use | The local broker checks the exact live session, approved records, citations, available projections, provider identity and capabilities, and bounded preview digest. Tests exercise stale and revoked scope, conflicting dates, insufficient evidence, untrusted source text, unavailable adapters, and invalid response events. |
| Reopen the selected source | The note viewer verifies the reviewed note revision, exact locator and checksum. It opens only the chosen excerpt. The booklet uses its own reviewed preview, approval digest and evidence manifest. Durable proposals use the ordinary curation review. |
| Rehearse interruption, navigation and fallback | The fixture can cancel and rerun the unchanged approved preview. A completed reply can reopen its citation and resume in the same tab. Changes to the composer require another preview. Unusable or disconnected provider replies offer the local context path. |

The local evidence builds on the [fictional assistant](https://github.com/egohygiene/mindgarden/pull/169),
[browser rehearsal](https://github.com/egohygiene/mindgarden/pull/184),
[scope refresh](https://github.com/egohygiene/mindgarden/pull/183), and
[exact citation reader](https://github.com/egohygiene/mindgarden/pull/201).
The [#213 closeout](https://github.com/egohygiene/mindgarden/issues/213)
retains qualification of the signed-in #163 adapter in this exact Studio journey.

### Rehearse reviewed Drive evidence through the private Studio visit

From a source checkout with Studio already built, run the mapped Drive
rehearsal. The optional flag uses a local Playwright installation and verifies
the **Captured evidence** badge and exact source excerpt in Chromium.

```bash
python scripts/check_mapped_drive_studio_booklet.py
python scripts/check_mapped_drive_studio_booklet.py --chromium /usr/bin/chromium
```

The selected fictional folder is captured, renamed, and refreshed with a
fixture provider. The reviewed note, bounded context pack, and approved booklet
carry the same eight exact citations. Studio's connector reports their reviewed
capture evidence. The unchanged row keeps its original captured revision across
the refresh. A stale booklet request blocks downloads and excerpt reads under
that request. Revoking the session blocks connector status, note evidence, and
context at the loopback boundary. The regular private Studio launch uses no
model, and the rehearsal uses no Google account.

## Move from the rehearsal to the real pilot

Select one folder and complete the existing owner-side capture and
review. Studio can show **Captured evidence** for only the reviewed
snapshot available to the session. [Drive #87](https://github.com/egohygiene/mindgarden/issues/87)

The first signed-in Codex turn has its own provider qualification.
Sign-in, allowed disclosure, and isolated runtime proof belong to that
checkpoint. See the [local Codex protocol guide](studio-codex.md).
[#163](https://github.com/egohygiene/mindgarden/issues/163)

An explicitly selected approved calendar month can also open in
[the private Studio booklet](mindgarden-studio.md#open-a-reviewed-private-booklet).
A live provider turn on private inputs and any disclosure require separate
authorization and qualification. A second live provider follows the first
qualified Codex workflow. [#166](https://github.com/egohygiene/mindgarden/issues/166)
