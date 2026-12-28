# Rehearse a private bookmark cleanup

Start with one explicitly selected Chrome profile. Mindcap snapshots the
bookmarks and packages the exact evidence. Mindgarden writes a private inventory
and produces an HTML import after you review the contents. Akashic's public
handoff is tracked separately. [Bookmark workflow #48](https://github.com/egohygiene/mindgarden/issues/48)

## Try the synthetic path first

Use the pinned Mindcap checkout `7ee766c1c34adad239fc602499f624979a2d9cac` and
its Python environment. Run this from the Mindgarden checkout with
`MINDCAP_CHECKOUT` and `MINDCAP_PYTHON` set to those locations.

```sh
PYTHONPATH="$MINDCAP_CHECKOUT/src" "$MINDCAP_PYTHON" \
  experiments/capture_handoff/check.py --rehearse-private-cleanup \
  --fixture-directory "$MINDCAP_CHECKOUT/tests/fixtures/chrome_bookmarks/multiple_profiles/User Data"
```

The rehearsal runs Mindcap's actual producer against two committed fixture
profiles. It inspects the verified ZIP in the normal Mindgarden CLI, plans and
applies two one-item batches, and replays the plans. The resumed HTML, JSON and
quarantine files match a single-batch run byte for byte. It retains and renames
the HTTPS bookmark and preserves the app-specific bookmark in quarantine. Each
export retains its original ZIP, and the later capture invalidates the earlier
approval. Networking is blocked in the rehearsal process, which prints only
the summary. [Verification receipt](evidence/bookmark-pilot-rehearsal.json)

The repeat-capture rehearsal uses the current pinned owner checkpoints. It
generates two disposable Chrome-shaped profiles, takes both snapshots through
Mindcap, binds change evidence to both original ZIPs, and matches the stable,
edited, new and removed rows to Mindgarden's exact bookmark evidence. The first
approval is stale against the second capture. A fresh reviewed plan produces
the second HTML export, which the pinned Akashic offline importer reads back
with identical titles, URLs and folders, including escaped characters.
The CLI change queue contains the addition, title change, and missing row with
exact before/after evidence. It counts the two unchanged bookmarks without
including their metadata, and writes the same bytes when replayed. The prefill
suggests one private keep and leaves three current bookmarks for a decision.
The replay adopts that suggestion in the fresh reviewed plan.

```sh
"$MINDCAP_PYTHON" experiments/capture_handoff/incremental_replay.py \
  --mindcap-checkout "$MINDCAP_CHECKOUT" \
  --akashic-checkout "$AKASHIC_CHECKOUT"
```

Use clean Git checkouts at Mindcap `4c1b3e7436723fb87ca185a04e6c97855ef04725`
and Akashic `37c05735a6b0bd05e2064dcb8fae1553777412ac`, a Python environment
with Mindcap's dependencies, and Node.js 20 or later. No actual profiles or
provider accounts are used. [Repeat-capture and re-import receipt](evidence/bookmark-incremental-replay.json)

The focused engine regression ran 20 tests on each of Python 3.12.14 and
3.13.5. The pinned owner checkpoints passed 36 Mindcap and 18 Akashic tests.

```sh
PYTHONPATH="$PWD/src" python -m unittest tests.test_bookmarks \
  tests.test_captured_bookmarks tests.test_captured_source -v
# Repeat the Mindgarden command with each supported Python.
(cd "$MINDCAP_CHECKOUT" && PYTHONPATH="$PWD/src" "$MINDCAP_PYTHON" -m pytest -q \
  tests/test_chrome_bookmark_incremental.py tests/test_source_bundle.py)
(cd "$AKASHIC_CHECKOUT" && node --test test/bookmark-intake.test.mjs \
  test/bookmark-freshness.test.mjs)
```

## Prepare a selected local capture

This is the operator procedure for a future approved personal pilot. Store the
workspace under an owner-only directory outside Git and outside the canonical
garden. On macOS, verify the Chrome profile directory you want in
`chrome://version`. Aim for a small first profile or rehearsal copy. The
verified ZIP and generated bundle have size limits. A source over the bundle
limit needs a smaller input rather than a trimmed or altered original.

```sh
umask 077
PILOT="$(mktemp -d "$(cd "$HOME" && pwd -P)/bookmark-pilot.XXXXXX")"
CHROME_ROOT="$HOME/Library/Application Support/Google/Chrome"
PROFILE_DIRECTORY="Default" # Replace with your selected profile directory.
mindcap capture chrome-bookmarks --strategy filesystem \
  --user-data-dir "$CHROME_ROOT" --profile "$PROFILE_DIRECTORY" \
  --output "$PILOT/capture"
# Substitute the finalized version directory printed by Mindcap.
CAPTURE="$PILOT/capture/archives/chrome-bookmarks/<source-id>/v1"
mindcap verify "$CAPTURE"
```

The producer exposes packaging as a Python API. For one selected profile, the
following snippet maps its observed capture ID to a logical alias you choose.
Use the same logical alias and source ID across future captures of that same
profile. The alias belongs in the private workspace. Set `PRIOR_BUNDLE` to the
exact earlier ZIP for a repeat capture, and choose a fresh destination so the
earlier ZIP stays intact. Leave it unset for the first capture.
[Mindcap's pinned handoff](https://github.com/egohygiene/mindcap/blob/4c1b3e7436723fb87ca185a04e6c97855ef04725/docs/source-bundle-handoff.md)

```sh
"$MINDCAP_PYTHON" - "$CAPTURE" "$PILOT/bookmarks.zip" "${PRIOR_BUNDLE:-}" <<'PY'
from hashlib import file_digest
import json
from pathlib import Path
import sys

from mindcap.plugins.chrome_bookmarks.handoff import bookmark_source_bundle

capture, destination = map(Path, sys.argv[1:3])
previous_digest = None
if sys.argv[3]:
    with Path(sys.argv[3]).open("rb") as earlier:
        previous_digest = file_digest(earlier, "sha256").hexdigest()
manifest = json.loads((capture / "manifest.json").read_bytes())
normalized = json.loads((capture / manifest["normalized_path"]).read_bytes())
if len(normalized["profiles"]) != 1:
    raise SystemExit("Select one captured profile for the first rehearsal.")
profile = normalized["profiles"][0]
payload = bookmark_source_bundle(
    capture,
    source_id="private-browser-source",
    producer_revision="4c1b3e7436723fb87ca185a04e6c97855ef04725",
    profile_identities={profile["profile_id"]: "browser-profile-1"},
    previous_bundle_sha256=previous_digest,
)
with destination.open("xb") as output:
    output.write(payload)
PY

printf '%s\n' '{"schema":"mindgarden.local-bookmark-catalog/v1","urls":[]}' \
  > "$PILOT/catalog.json"
mindgarden bookmarks --classification personal --input-format captured-source-bundle \
  --input "$PILOT/bookmarks.zip" --catalog "$PILOT/catalog.json" \
  --inspect --plan-file "$PILOT/inventory.json"
```

The explicit empty comparison catalog tells Mindgarden that this first pass has
no comparison list. `inventory.json` contains private bookmark metadata and
exact evidence. Open it locally. A Chrome Bookmark Manager HTML export is a
different shape from this ZIP. If HTML is the only artifact available, keep it
private and use it as a backup. Akashic's existing offline parser can inspect
that format in its own ignored local workspace. A Mindgarden cleanup still
starts from a verified Mindcap ZIP. [Akashic offline intake](https://github.com/egohygiene/akashic/blob/37c05735a6b0bd05e2064dcb8fae1553777412ac/docs/bookmark-intake.md)

## Review and inspect the cleaned import

Choose the first few records in inventory order. Author a request with their
exact IDs, the inventory's source and catalog digests, and the existing local
policy reference. Use `offset: 0` and a `limit` equal to the first batch size.
The request requires one disposition per record. Choose `defer` for an
unresolved item. A merge requires an exact matching URL and an explicitly
retained target in the same or an earlier batch. Keep publication approval
false for this personal cleanup. [Request schema](../contracts/v1/bookmark-review-request.schema.json) · [Decision schema](../contracts/v1/bookmark-decision.schema.json)

Get the request's `policy` object from the same Python environment as the
Mindgarden CLI.

```sh
python -c 'import json; from mindgarden.domain.scope import POLICY_REFERENCE; print(json.dumps(POLICY_REFERENCE))'
```

Preview with `--request "$PILOT/request.json" --plan-file "$PILOT/plan.json"`
using the same classification, format, ZIP and catalog options as the inspect
command. Omit `--inspect`. Review the private plan file. Once the request
records your explicit human approval, preview again using a fresh plan file and
apply with `--apply --plan-digest <digest-of-final-approved-plan>` and
`--output-directory "$PILOT/export-01"`. Each changed plan or batch gets a new
file and export directory. Use the prior `review-receipt.json` and its exact
SHA-256 for the next batch. [Review and resume reference](bookmark-cleanup.md#local-review-flow)

Open `cleaned-bookmarks.html` locally in a text editor and compare the planned
titles, folders and omissions. Check `complete_review` in
`cleaned-bookmarks.json` and inspect `quarantine.json` for excluded entries. For
a browser check, manually import the HTML into a disposable Chrome profile
with sync disabled. After review, choose whether to import it into your usual
profile. The export adds bookmarks where Chrome imports them. Treat it as a
separate folder to review and keep the existing bookmarks in place until you
are satisfied. The original capture and previous exports remain available to
reproduce the cleanup or start another import.

## Review a repeat capture

Keep both verified ZIPs and the catalog in the private workspace. The later ZIP
must link to the exact earlier ZIP digest and represent the same nonempty
profile selection. With the two ZIP paths assigned to `PRIOR_BUNDLE` and
`CURRENT_BUNDLE`, inspect the differences.

```sh
mindgarden bookmarks --classification personal --input-format captured-source-bundle \
  --input "$CURRENT_BUNDLE" --compare-to "$PRIOR_BUNDLE" \
  --catalog "$PILOT/catalog.json" --inspect --change-limit 25 \
  --plan-file "$PILOT/changes-01.json"
```

Open the page locally. Each added or changed row includes its current evidence.
Changed or missing rows include the prior evidence. A missing row means the
bookmark was absent from the selected capture. A changed normalized field
can be a title, URL, folder, root, or other metadata. Changed raw bytes alone
leave matching normalized bookmarks out of the queue.

When `next_offset` is present, rerun with that value in `--change-offset`, pass
the page's `queue_sha256` in `--queue-digest`, and choose a fresh page filename.
The digest binds the two ZIPs, the catalog and the local policy. A changed input
requires starting the inspection again. A partial capture, different
represented profiles, or ambiguous identities calls for a fresh inventory.

Use the change queue to prioritize what you inspect. For a new import file,
review the current capture through the ordinary plan/apply flow above. Each
export has its own explicit review and prior approvals stay bound to the
original capture.

### Prefill unchanged keep decisions

Select the original `review-receipt.json` inside the finalized earlier
export directory. Use the exact SHA-256 of that receipt. Run the following
with the same private catalog and the two linked captures.

```sh
PRIOR_RECEIPT="$PILOT/export-01/review-receipt.json"
PRIOR_RECEIPT_SHA256="$(shasum -a 256 "$PRIOR_RECEIPT" | awk '{print $1}')"
mindgarden bookmarks --classification personal --input-format captured-source-bundle \
  --input "$CURRENT_BUNDLE" --compare-to "$PRIOR_BUNDLE" \
  --catalog "$PILOT/catalog.json" --inspect --prefill-unchanged \
  --previous-receipt "$PRIOR_RECEIPT" --prior-receipt-digest "$PRIOR_RECEIPT_SHA256" \
  --change-limit 25 --plan-file "$PILOT/prefill-01.json"
```

The page follows the current inventory order and uses the same offsets as the
cleanup request. It suggests private `keep` decisions for unchanged bookmark
records whose earlier approved decision was a plain `keep`. New and changed
bookmarks, unsafe links, and items with other prior decisions need review. A
current duplicate URL also needs review. A missing bookmark is absent from the
current inventory and remains visible in the change queue with its earlier
evidence.

Inspect the suggested decisions against the current inventory. Copy any you
want into a new review request for the current capture and fill in the other
dispositions for that batch. Use the current source and catalog digests. Leave
`prior_receipt_sha256` null for the first batch and use only a receipt from the
current capture to resume later cleanup batches. Preview the plan, explicitly
approve the current request, and apply its exact reviewed digest through the
[ordinary review flow](#review-and-inspect-the-cleaned-import). The prefill
file is unreviewed and carries neither a reviewer identity nor publication
approval.

To read the next prefill page, use `next_offset` as `--change-offset`, use the
prefill page's `queue_sha256` as `--queue-digest`, and choose a fresh private
file. The digest binds both captures, the finalized prior receipt, the catalog,
and the policy. A changed input calls for a fresh inspection. Keep both captures
and the earlier export available for comparison and recovery.

## Remaining integration contracts

- Mindcap #35 is closed and #46 provides verified comparisons and cursors at
  `4c1b3e7`. The Chrome delta stays a separate, private artifact. The neutral
  ZIP still advertises `delta: false`. Mindgarden uses its verified full
  snapshots for the private change queue and unreviewed private keep
  suggestions. A new export requires review for the current capture.
  [Mindcap #35](https://github.com/egohygiene/mindcap/issues/35) · [Pinned delta contract](https://github.com/egohygiene/mindcap/blob/4c1b3e7436723fb87ca185a04e6c97855ef04725/docs/chrome-bookmarks-incremental.md)
- Akashic #173 is closed at `37c0573`. Its importer can add offline freshness to
  its private report. The rehearsal binds a synthetic redirect, a failure and
  a missing observation to the original re-imported candidates and rejects
  incompatible catalog evidence. Mindgarden keeps observed-redirect decisions
  deferred until it has a compatible observation input contract.
  [Freshness #173](https://github.com/egohygiene/akashic/issues/173) · [Pinned owner contract](https://github.com/egohygiene/akashic/blob/37c05735a6b0bd05e2064dcb8fae1553777412ac/docs/bookmark-freshness.md)
- The cross-repository boundary, accepted sanitized publication contract and
  generated public projection are still open. Mindgarden emits a fixed
  unavailable handoff status and retains all candidate evidence locally.
  [Boundary #174](https://github.com/egohygiene/akashic/issues/174) · [Candidate intake #175](https://github.com/egohygiene/akashic/issues/175) · [Public projection #176](https://github.com/egohygiene/akashic/issues/176)

A native Linux rehearsal used Chrome for Testing 151.0.7922.34 on a disposable
display and profiles with networking disabled. It imported three fictional
bookmarks through Bookmark Manager and its file picker, edited one, removed
one, and added one. Mindcap `4c1b3e7` captured and verified both snapshots.
Mindgarden `0038379` paged one added, one changed, and one missing item,
retaining one unchanged bookmark. It offered one keep prefill, required two
fresh decisions, rejected a superseded review, and replayed both approved
exports without writing duplicates. Importing the second HTML export into a
fresh browser profile and recapturing it recovered all three approved URLs,
titles, and the leaf folder. The two original captures stayed byte-identical.
[Native receipt](evidence/bookmark-native-linux-receipt.json) · [Local acceptance ledger](https://github.com/egohygiene/mindgarden/issues/213)

The managed Chromium 151.0.7922.173 profile has Import bookmarks disabled by
`EditBookmarksEnabled`. The selected macOS profile and recurring private pilot,
per-item public approvals, and the Akashic draft PR still need their own proof.
The local output is a cleaned bookmark import and private evidence. A separate
reviewed curation plan turns selected bookmarks into searchable knowledge.
