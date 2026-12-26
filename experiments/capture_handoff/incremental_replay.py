"""Verify the pinned Chrome delta, private cleanup, and offline HTML re-import."""

from argparse import ArgumentParser
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir
from unittest.mock import patch

from check import ROOT, write_control

from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.scope import POLICY_REFERENCE
from mindgarden.interfaces.cli import main

MINDCAP = "4c1b3e7436723fb87ca185a04e6c97855ef04725"
AKASHIC = "37c05735a6b0bd05e2064dcb8fae1553777412ac"
REVIEWED_AT = "2026-12-06T12:00:00Z"
REVIEW_TITLE = "Reviewed café & <map>"


def require_pinned_checkout(path, revision):
    actual = subprocess.check_output(
        ["git", "-C", path, "rev-parse", "HEAD"], text=True, timeout=10
    ).strip()
    if (
        actual != revision
        or subprocess.run(
            ["git", "-C", path, "diff", "--quiet", "HEAD", "--"], timeout=10
        ).returncode
    ):
        raise ValueError("Use the documented clean owner checkout and exact revision.")


def snapshot(root, *, day, updated, earlier=None):
    from mindcap.core.models import CaptureRequest
    from mindcap.plugins.chrome_bookmarks.handoff import bookmark_source_bundle
    from mindcap.plugins.chrome_bookmarks.plugin import ChromeBookmarksPlugin

    def bookmark(id, title, url):
        return {
            "id": id,
            "guid": "synthetic-guid-" + id,
            "type": "url",
            "name": title,
            "url": url,
        }

    # Every profile file is authored here. No Chrome installation or user profile
    # discovery provides fixture data.
    chrome_root = root / "synthetic-chrome"
    profile = chrome_root / "Default"
    profile.mkdir(mode=0o700, parents=True)
    bookmarks = [
        bookmark("1", "Stable reference", "https://example.org/stable?a=1&b=2"),
        bookmark(
            "2",
            "Later title" if updated else "Earlier title",
            "https://example.org/edited",
        ),
        bookmark("3", "Unsupported synthetic link", "javascript:synthetic_inert()"),
        bookmark("5", "New reference", "https://example.org/new")
        if updated
        else bookmark("4", "Earlier reference", "https://example.org/removed"),
    ]
    folder = {
        "id": "6",
        "guid": "synthetic-guid-6",
        "type": "folder",
        "name": "Research & <maps>",
        "children": bookmarks,
    }
    write_control(
        profile / "Bookmarks",
        {
            "version": 1,
            "roots": {"bookmark_bar": {"children": [folder]}},
        },
    )
    request = CaptureRequest(
        source_type="chrome-bookmarks",
        source="",
        provider="chrome-bookmarks",
        canonical_identifier="local",
        strategy="filesystem",
        artifact_root=root / "capture",
        options={
            "user_data_dirs": [str(chrome_root)],
            "profiles": ["Default"],
            "channel": "stable",
        },
    )
    plugin = ChromeBookmarksPlugin()
    envelope = (
        plugin.strategy("filesystem")
        .capture(request)
        .model_copy(update={"captured_at": datetime(2026, 12, day, 12, tzinfo=UTC)})
    )
    document = plugin.normalize(envelope, "local")
    stored = plugin.storage().persist(
        request, envelope, document, plugin.render(document)
    )
    (profile_record,) = document["profiles"]
    identities = {profile_record["profile_id"]: "synthetic-logical-profile"}
    payload = bookmark_source_bundle(
        stored.path,
        source_id="synthetic-repeat-capture",
        producer_revision=MINDCAP,
        profile_identities=identities,
        previous_bundle_sha256=earlier,
    )
    bundle = root / "source.zip"
    with bundle.open("xb") as stream:
        bundle.chmod(0o600)
        stream.write(payload)
    return bundle, identities


def cli(arguments, *, error=None):
    with (
        redirect_stdout(StringIO()) as output,
        redirect_stderr(StringIO()) as diagnostics,
    ):
        status = main(arguments)
    console = output.getvalue() + diagnostics.getvalue()
    for canary in (
        "https://example.org",
        "synthetic-logical-profile",
        "Research &",
        "synthetic_inert",
    ):
        assert canary not in console
    if error:
        assert status == 3 and error in diagnostics.getvalue()
        return None
    assert status == 0, "Synthetic bookmark command failed"
    return json.loads(output.getvalue())


def reviewed_export(
    root, bundle, catalog, *, prior_request=None, suggested_decisions=()
):
    command = [
        "bookmarks",
        "--classification",
        "personal",
        "--input-format",
        "captured-source-bundle",
        "--input",
        str(bundle),
        "--catalog",
        str(catalog),
    ]
    inventory_file = root / "inventory.json"
    cli([*command, "--inspect", "--plan-file", str(inventory_file)])
    inventory = json.loads(inventory_file.read_bytes())
    assert inventory["capture"]["capabilities"]["delta"] is False
    plan_file = root / "plan.json"
    if prior_request:
        cli(
            [*command, "--request", str(prior_request), "--plan-file", str(plan_file)],
            error="BOOKMARK_STALE",
        )
        assert not plan_file.exists()
    suggestions = {decision["id"]: decision for decision in suggested_decisions}
    decisions = []
    for record in inventory["records"]:
        if record["id"] in suggestions:
            decisions.append(suggestions[record["id"]])
            continue
        is_edit = record["url"] == "https://example.org/edited"
        decisions.append(
            {
                "id": record["id"],
                "action": "rename" if is_edit else "keep",
                "rationale": "Authored private fixture review.",
                "new_title": REVIEW_TITLE if is_edit else None,
                "new_folders": None,
                "merge_into": None,
                "public_approval": False,
            }
        )
    request = {
        "schema": "mindgarden.bookmark-review-request/v1",
        "source_sha256": inventory["source_sha256"],
        "catalog_sha256": inventory["catalog_sha256"],
        "prior_receipt_sha256": None,
        "policy": POLICY_REFERENCE,
        "review": {
            "state": "approved",
            "reviewers": ["synthetic-reviewer"],
            "reviewed_at": REVIEWED_AT,
            "rationale": "Approved only for the synthetic private cleanup.",
        },
        "review_authority": {"kind": "human", "id": "synthetic-reviewer"},
        "offset": 0,
        "limit": len(decisions),
        "decisions": decisions,
    }
    request_file = root / "request.json"
    write_control(request_file, request)
    preview = [*command, "--request", str(request_file), "--plan-file", str(plan_file)]
    plan = cli(preview)
    destination = root / "export"
    apply = [
        *preview,
        "--apply",
        "--output-directory",
        str(destination),
        "--plan-digest",
        plan["plan_sha256"],
    ]
    assert cli(apply)["status"] == "created"
    assert cli(apply)["status"] == "verified-no-op"
    assert (destination / "captured-source.zip").read_bytes() == bundle.read_bytes()
    handoff = json.loads((destination / "akashic-handoff-status.json").read_bytes())
    assert handoff["state"] == "unavailable" and handoff["publication"] == "denied"
    return inventory, request_file, destination


def verify_change_queue(root, prior, current, catalog, old, new):
    queue_file = root / "change-queue.json"
    command = [
        "bookmarks",
        "--classification",
        "personal",
        "--input-format",
        "captured-source-bundle",
        "--input",
        str(current),
        "--catalog",
        str(catalog),
        "--inspect",
        "--compare-to",
        str(prior),
        "--plan-file",
        str(queue_file),
    ]
    first = cli(command)
    queue_bytes = queue_file.read_bytes()
    assert cli(command) == first and queue_file.read_bytes() == queue_bytes
    queue = json.loads(queue_bytes)
    assert queue["schema"] == "mindgarden.bookmark-change-queue/v1"
    assert queue["inputs"] == {
        "previous_sha256": digest_bytes(prior.read_bytes()),
        "current_sha256": digest_bytes(current.read_bytes()),
        "catalog_sha256": digest_bytes(catalog.read_bytes()),
        "policy": POLICY_REFERENCE,
    }
    assert queue["publication"] == "never-exportable"
    assert queue["totals"] == {"added": 1, "changed": 1, "missing": 1, "unchanged": 2}
    changes = {item["status"]: item for item in queue["items"]}
    assert len(queue["items"]) == len(changes) == 3
    ids = [item["id"] for item in queue["items"]]
    assert ids == sorted(ids)
    for status, before, after, changed_fields in (
        ("added", None, new["new"], []),
        ("changed", old["edited"], new["edited"], ["title"]),
        ("missing", old["removed"], None, []),
    ):
        change = changes[status]
        assert change["id"] == (after or before)["id"]
        assert change["changed_fields"] == changed_fields
        assert change["previous"] == before
        assert change["current"] == after
    return queue["totals"]


def verify_keep_suggestions(root, prior, current, catalog, prior_receipt):
    page_file = root / "prefill.json"
    receipt_digest = digest_bytes(prior_receipt.read_bytes())
    command = [
        "bookmarks",
        "--classification",
        "personal",
        "--input-format",
        "captured-source-bundle",
        "--input",
        str(current),
        "--compare-to",
        str(prior),
        "--catalog",
        str(catalog),
        "--inspect",
        "--prefill-unchanged",
        "--previous-receipt",
        str(prior_receipt),
        "--plan-file",
        str(page_file),
        "--prior-receipt-digest",
        receipt_digest,
    ]
    first = cli(command)
    prefill_bytes = page_file.read_bytes()
    assert cli(command) == first and page_file.read_bytes() == prefill_bytes
    prefill = json.loads(prefill_bytes)
    assert first["status"] == "private-bookmark-prefill-written"
    assert prefill["schema"] == "mindgarden.bookmark-keep-suggestions/v1"
    assert prefill["inputs"]["prior_receipt_sha256"] == receipt_digest
    assert prefill["review"]["state"] == "unreviewed"
    assert not prefill["review"]["reviewers"]
    assert prefill["publication"] == "never-exportable"
    return prefill


def compare(root):
    from mindcap.contracts.source_bundle import handoff_schema
    from mindcap.plugins.chrome_bookmarks.incremental import compare_bookmark_bundles

    assert handoff_schema() == json.loads(
        (ROOT / "contracts/v1/captured-source-bundle.schema.json").read_bytes()
    )
    prior, old_profiles = snapshot(root / "first", day=4, updated=False)
    old_bytes = prior.read_bytes()
    current, profiles = snapshot(
        root / "later", day=5, updated=True, earlier=digest_bytes(old_bytes)
    )
    new_bytes = current.read_bytes()
    first = compare_bookmark_bundles(old_bytes, profile_identities=old_profiles)
    assert first.status == "baseline" and first.cursor.sequence == 1
    inputs = {
        "profile_identities": profiles,
        "prior": old_bytes,
        "prior_profile_identities": old_profiles,
        "cursor": first.cursor,
    }
    delta = compare_bookmark_bundles(new_bytes, **inputs)
    assert delta.status == "complete" and delta.cursor.sequence == 2
    assert delta.prior.bundle_sha256 == digest_bytes(old_bytes)
    assert delta.current.bundle_sha256 == digest_bytes(new_bytes)
    assert delta.to_bytes() == compare_bookmark_bundles(new_bytes, **inputs).to_bytes()
    assert b"example.org" not in delta.to_bytes()

    catalog = root / "catalog.json"
    write_control(
        catalog, {"schema": "mindgarden.local-bookmark-catalog/v1", "urls": []}
    )
    old_inventory, old_request, old_export = reviewed_export(
        prior.parent, prior, catalog
    )
    prefill = verify_keep_suggestions(
        root, prior, current, catalog, old_export / "review-receipt.json"
    )
    new_inventory, _, new_export = reviewed_export(
        current.parent,
        current,
        catalog,
        prior_request=old_request,
        suggested_decisions=prefill["suggested_decisions"],
    )
    assert (
        new_inventory["capture"]["previous_bundle_sha256"]
        == old_inventory["source_sha256"]
    )
    old = {
        record["url"].split("?")[0].rsplit("/", 1)[-1]: record
        for record in old_inventory["records"]
    }
    new = {
        record["url"].split("?")[0].rsplit("/", 1)[-1]: record
        for record in new_inventory["records"]
    }
    for key, reason in (
        ("stable", "unchanged"),
        ("edited", "title_changed"),
        ("removed", "removed"),
        ("new", "added"),
    ):
        before = [old[key]["evidence"]["sha256"]] if key in old else []
        after = [new[key]["evidence"]["sha256"]] if key in new else []
        assert any(
            reason in entry.reasons
            and [e.sha256 for e in entry.before] == before
            and [e.sha256 for e in entry.after] == after
            for entry in delta.changes
        )
    assert old["stable"]["id"] == new["stable"]["id"]
    (suggestion,) = prefill["suggested_decisions"]
    assert suggestion["id"] == new["stable"]["id"]
    assert suggestion["action"] == "keep" and suggestion["public_approval"] is False
    assert set(prefill["needs_decision"]) == {
        record["id"]
        for record in new_inventory["records"]
        if record["id"] != suggestion["id"]
    }
    assert old["edited"]["id"] == new["edited"]["id"]
    assert old["edited"]["evidence"]["sha256"] != new["edited"]["evidence"]["sha256"]
    queue_totals = verify_change_queue(root, prior, current, catalog, old, new)
    assert (
        (old_export / "captured-source.zip").read_bytes()
        == prior.read_bytes()
        == old_bytes
    )
    assert current.read_bytes() == new_bytes
    return (
        new_export,
        queue_totals,
        {
            "suggested_private_keeps": len(prefill["suggested_decisions"]),
            "requires_decision": len(prefill["needs_decision"]),
            "review_state": prefill["review"]["state"],
        },
    )


def run(mindcap, akashic):
    require_pinned_checkout(mindcap, MINDCAP)
    require_pinned_checkout(akashic, AKASHIC)
    sys.path.insert(0, str(mindcap / "src"))
    with TemporaryDirectory(dir=Path(gettempdir()).resolve()) as directory:
        with patch("socket.socket", side_effect=AssertionError("Unexpected network")):
            export, queue_totals, prefill = compare(Path(directory))
        result = subprocess.run(
            [
                "node",
                Path(__file__).with_name("offline_html_reimport.mjs"),
                akashic,
                export,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode:
            raise AssertionError("Pinned offline re-import or freshness check failed.")
    return {
        "status": "passed",
        "mindcap_revision": MINDCAP,
        "akashic_revision": AKASHIC,
        "delta": "separate-private-artifact-qualified-against-both-snapshot-records",
        "change_queue": queue_totals,
        "prefill": prefill,
        "zip_v1_delta_capability": False,
        "review": "changed-snapshot-requires-new-approval",
        "source_retention": "both-originals-unchanged",
        "publication": "denied",
        "reimport": json.loads(result.stdout),
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--mindcap-checkout", required=True, type=Path)
    parser.add_argument("--akashic-checkout", required=True, type=Path)
    arguments = parser.parse_args()
    print(
        canonical_json(
            run(
                arguments.mindcap_checkout.resolve(),
                arguments.akashic_checkout.resolve(),
            )
        ).decode(),
        end="",
    )
