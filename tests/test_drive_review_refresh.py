"""Offline capture, ingest and review keep independent evidence boundaries."""

import hashlib
import io
import shutil
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.adapters.generated_files import verify_generated
from mindgarden.adapters.google_drive import GoogleDriveProvider
from mindgarden.application.bindings import LocalBindings
from mindgarden.application.connector_evidence import connector_evidence
from mindgarden.application.evidence import resolve_evidence
from mindgarden.application.query import QueryContext
from mindgarden.application.records import UNREVIEWED
from mindgarden.application.retrieval import build_index
from mindgarden.application.storage import open_vault
from mindgarden.application.vault_recovery import build_vault_recovery_plan
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.drive_capture import FOLDER
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.cli import main
from tests.consultation_fixture import cli
from tests.drive_capture_fixture import create_capture_fixture
from tests.support_v1 import write_json, write_session

PROVIDER = "mindgarden.application.drive_capture.GoogleDriveProvider"
CURATION_FIXTURE = Path(__file__).parent / "fixtures/curation/authored-plan.json"


class DriveReviewRefreshTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.fixture = create_capture_fixture(self.root)
        self.provider = self.fixture["provider"]
        self.binding = self.fixture["binding"]
        self.binding["media_types"] = ["text/plain"]
        for identity, content in (
            ("file-a", b"Reviewed memo version one.\n"),
            ("file-b", b"Older memo retained after removal.\n"),
            ("file-overlap", b"Unchanged reference memo.\n"),
        ):
            self.set_text(identity, content, "1")
        write_json(self.fixture["binding_path"], self.binding)
        self.configuration = self.fixture["configuration"]
        self.garden = self.fixture["garden"]
        self.session = self.root / "session.json"
        self.enterContext(
            patch("socket.socket", side_effect=AssertionError("Network attempted"))
        )

    def set_text(self, identity, content, version):
        self.provider.data[identity] = content
        self.provider.items[identity].update(
            mimeType="text/plain",
            size=str(len(content)),
            version=version,
            md5Checksum=hashlib.md5(content, usedforsecurity=False).hexdigest(),
        )

    def capture_args(self, output, previous=None):
        args = [
            "capture",
            "drive",
            "--input",
            str(self.fixture["binding_path"]),
            "--local-config",
            str(self.configuration),
            "--vault-id",
            "synthetic-vault",
            "--output-directory",
            str(output),
        ]
        if previous is not None:
            args.extend(["--previous-checkpoint", str(previous)])
        return args

    def apply_capture(self, args, digest):
        return cli(args + ["--apply", "--allow-network", "--plan-digest", digest])

    def assert_refused(self, args, code):
        with (
            redirect_stdout(io.StringIO()) as output,
            redirect_stderr(io.StringIO()) as errors,
        ):
            self.assertEqual(main(args), 3)
        self.assertEqual(output.getvalue(), "")
        self.assertIn(code, errors.getvalue())
        self.assertNotIn(str(self.root), errors.getvalue())
        self.assertNotIn("file-overlap", errors.getvalue())

    def ingest(self, capture):
        args = [
            "ingest",
            "--repository-root",
            str(self.garden),
            "--local-config",
            str(self.configuration),
            "--vault-id",
            "synthetic-vault",
            "--input",
            str(capture / "capture.zip"),
            "--source-id",
            "synthetic-selected-memos",
            "--title",
            "Synthetic selected memos",
            "--owner",
            "synthetic-owner",
            "--rights",
            "Wholly synthetic fixture.",
            "--origin",
            "urn:synthetic:drive-memos",
            "--captured",
            self.binding["captured_at"],
            "--media-type",
            "application/vnd.mindgarden.drive-capture+zip",
            "--adapter",
            "drive-capture",
            "--manifest-version",
            "1.0.0",
            "--source-scope",
            str(capture / "source-scope.json"),
        ]
        planned = cli(args)
        cli(args + ["--apply", "--plan-digest", planned["plan_sha256"]])
        return {
            unit["metadata"]["provider_file_id"]: unit["evidence"][0]
            for unit in planned["inputs"]["normalized_sources"]
        }

    def curate(self, identifier, notes, *, approved):
        plan = read_object(CURATION_FIXTURE)
        template = plan["candidates"][0]
        plan["id"] = identifier
        if not approved:
            plan["review_authority"] = None
        plan["candidates"] = []
        for note_id, text, evidence in notes:
            candidate = deepcopy(template)
            candidate.update(id=note_id, sources=[evidence])
            candidate["output"].update(
                id=note_id, title=note_id, body=text, claims=[], synapses=[]
            )
            if not approved:
                candidate["output"].update(
                    review=deepcopy(UNREVIEWED), status="proposed"
                )
            plan["candidates"].append(candidate)
        path = self.root / (identifier + ".json")
        write_json(path, plan)
        args = ["gardenize", "--local-config", str(self.configuration)]
        preview = cli(args + ["--plan", str(path)])
        cli(args + ["--apply", str(path), "--plan-digest", preview["plan_sha256"]])

    def authorized_view(self):
        write_session(self.session, self.configuration)
        context = QueryContext.load(self.configuration, self.session)
        records = build_index(context, projection="evidence")["records"]
        return context, connector_evidence(context, records, demo=False)

    def folder(self, identity, parent=None, name="Synthetic folder"):
        self.provider.items[identity] = {
            "id": identity,
            "name": name,
            "mimeType": FOLDER,
            "version": "1",
            "parents": [parent] if parent else [],
        }

    def test_reviewed_previous_bytes_gate_refresh_and_compatible_resume(self):
        first = self.root / "first"
        args = self.capture_args(first)
        plan = cli(args)
        self.assertNotIn("previous_checkpoint_sha256", plan)
        with patch(PROVIDER, return_value=self.provider):
            self.apply_capture(args, plan["plan_sha256"])
        previous = self.root / "first.capture-checkpoint.json"
        original = previous.read_bytes()
        output = self.root / "refresh"
        args = self.capture_args(output, previous)
        plan = cli(args)
        self.assertEqual(plan["previous_checkpoint_sha256"], digest_bytes(original))
        self.assertNotIn(str(previous), canonical_json(plan).decode())
        self.assertNotIn("file-overlap", canonical_json(plan).decode())
        previous.write_bytes(original + b"\n")
        apply = args + ["--apply", "--plan-digest", plan["plan_sha256"]]
        with patch(PROVIDER, side_effect=AssertionError("Provider opened")):
            self.assert_refused(apply + ["--allow-network"], "CAPTURE_PLAN_STALE")
            previous.write_bytes(original)
            self.assert_refused(apply, "CAPTURE_NETWORK")
        self.assertFalse(output.exists())
        self.assertFalse((self.root / "refresh.capture-checkpoint.json").exists())

        self.set_text("file-b", b"An explicitly changed sample.\n", "2")
        self.provider.fail = "file-b"
        with patch(PROVIDER, return_value=self.provider):
            self.assert_refused(apply + ["--allow-network"], "CAPTURE_UNAVAILABLE")
            self.assertFalse(output.exists())
            calls_before = self.provider.calls[:]
            previous.write_bytes(original + b"\n")
            self.assert_refused(args, "CAPTURE_CHECKPOINT")
            self.assertEqual(self.provider.calls, calls_before)
            previous.write_bytes(original)
            partial = self.root / "refresh.capture-checkpoint.json"
            saved = partial.read_bytes()
            legacy = read_object(partial)
            del legacy["previous_checkpoint_sha256"]
            write_json(partial, legacy)
            self.assert_refused(args, "CAPTURE_CHECKPOINT")
            self.assertEqual(self.provider.calls, calls_before)
            partial.write_bytes(saved)
            self.provider.fail = None
            self.assertEqual(
                self.apply_capture(args, plan["plan_sha256"])["status"], "created"
            )
        self.assertEqual(previous.read_bytes(), original)

    def test_completed_destination_replays_offline_and_refresh_uses_new_destination(self):
        first = self.root / "first"
        args = self.capture_args(first)
        plan = cli(args)["plan_sha256"]
        with patch(PROVIDER, return_value=self.provider):
            initial = self.apply_capture(args, plan)
        previous = self.root / "first.capture-checkpoint.json"
        original_checkpoint = previous.read_bytes()
        original_capture = (first / "capture.zip").read_bytes()
        vault = open_vault(LocalBindings.load(self.configuration), "synthetic-vault")
        content = b"This revised source requires a fresh capture.\n"
        revised_id = "sha256:" + digest_bytes(content)
        self.set_text("file-b", content, "2")

        with patch(PROVIDER, side_effect=AssertionError("Provider opened")):
            replay_args = args + ["--apply", "--plan-digest", plan]
            self.assertEqual(cli(replay_args), {**initial, "status": "verified-no-op"})
            self.assertEqual(
                cli(replay_args + ["--allow-network"]),
                {**initial, "status": "verified-no-op"},
            )
            self.assertEqual(vault.state(revised_id).value, "missing")
            self.assertEqual(previous.read_bytes(), original_checkpoint)

            (first / "capture.zip").write_bytes(b"Altered capture bytes")
            self.assert_refused(replay_args + ["--allow-network"], "GENERATED_CONFLICT")
            self.assertEqual((first / "capture.zip").read_bytes(), b"Altered capture bytes")
            (first / "capture.zip").write_bytes(original_capture)
            altered = read_object(previous)
            altered["entries"]["file-b"]["metadata"]["version"] = "2"
            write_json(previous, altered)
            altered_checkpoint = previous.read_bytes()
            self.assert_refused(replay_args, "GENERATED_CONFLICT")
            self.assertEqual(previous.read_bytes(), altered_checkpoint)
            previous.write_bytes(original_checkpoint)

            def change_checkpoint_during_verification(*args, **kwargs):
                verify_generated(*args, **kwargs)
                previous.write_bytes(original_checkpoint + b"\n")

            with patch(
                "mindgarden.application.drive_capture.verify_generated",
                side_effect=change_checkpoint_during_verification,
            ):
                self.assert_refused(replay_args, "CAPTURE_CHECKPOINT")
            self.assertEqual(previous.read_bytes(), original_checkpoint + b"\n")
            previous.write_bytes(original_checkpoint)

        refreshed = self.root / "refresh"
        args = self.capture_args(refreshed, previous)
        self.provider.reads.clear()
        with patch(PROVIDER, return_value=self.provider):
            result = self.apply_capture(args, cli(args)["plan_sha256"])
        self.assertEqual(result["status"], "created")
        self.assertNotEqual(result["capture_sha256"], initial["capture_sha256"])
        self.assertEqual(self.provider.reads, ["file-b"])
        self.assertEqual(vault.get(revised_id), content)
        self.assertEqual(previous.read_bytes(), original_checkpoint)
        self.assertEqual((first / "capture.zip").read_bytes(), original_capture)

    def test_existing_partial_output_refuses_acquisition(self):
        output = self.root / "partial"
        output.mkdir(mode=0o700)
        (output / "capture.zip").write_bytes(b"prior partial capture")
        args = self.capture_args(output)
        plan = cli(args)["plan_sha256"]
        with patch(PROVIDER, side_effect=AssertionError("Provider opened")):
            self.assert_refused(
                args + ["--apply", "--allow-network", "--plan-digest", plan],
                "GENERATED_CONFLICT",
            )
        self.assertEqual((output / "capture.zip").read_bytes(), b"prior partial capture")
        self.assertFalse((self.root / "partial.capture-checkpoint.json").exists())

    def test_capture_refresh_leaves_reviewed_citations_and_pending_review_distinct(
        self,
    ):
        self.binding["recursive"] = True
        write_json(self.fixture["binding_path"], self.binding)
        self.folder("inbox", "selected-folder")
        self.folder("archive", "selected-folder")
        self.folder("leaving", "selected-folder")
        self.folder("nested", "inbox")
        self.folder("unselected-parent")
        self.provider.items["file-overlap"]["parents"] = ["nested"]
        self.provider.items["file-b"]["parents"] = ["leaving"]
        first = self.root / "first"
        args = self.capture_args(first)
        with patch(PROVIDER, return_value=self.provider):
            self.apply_capture(args, cli(args)["plan_sha256"])
        previous = self.root / "first.capture-checkpoint.json"
        previous_bytes = previous.read_bytes()
        original_zip = (first / "capture.zip").read_bytes()
        baseline = self.ingest(first)
        _, before = self.authorized_view()
        self.assertEqual(before["google_drive"]["citation_count"], 0)
        self.curate(
            "review-original-memos",
            [
                ("original-memo", "Reviewed memo version one.\n", baseline["file-a"]),
                (
                    "unlisted-memo",
                    "Older memo retained after removal.\n",
                    baseline["file-b"],
                ),
                (
                    "unchanged-memo",
                    "Unchanged reference memo.\n",
                    baseline["file-overlap"],
                ),
            ],
            approved=True,
        )
        context, reviewed = self.authorized_view()
        self.assertEqual(
            reviewed["google_drive"], {"state": "captured", "citation_count": 3}
        )
        historical = {
            key: resolve_evidence(context, **citation)
            for key, citation in baseline.items()
        }
        old_notes = {
            path.name: path.read_bytes()
            for path in (self.garden / ".garden/knowledge").iterdir()
        }

        self.set_text("file-a", b"Memo correction requires new review.\n", "2")
        self.provider.items["selected-folder"].update(
            name="Renamed source root", version="2", parents=["unselected-parent"]
        )
        self.provider.items["nested"].update(
            name="Renamed and moved within selection", version="2", parents=["archive"]
        )
        self.provider.items["leaving"].update(
            name="Moved outside selection", version="2", parents=["unselected-parent"]
        )
        self.folder("unselected-twin", "unselected-parent", name="Renamed source root")
        self.binding["captured_at"] = "2026-11-05T00:00:00Z"
        write_json(self.fixture["binding_path"], self.binding)
        output = self.root / "refresh"
        args = self.capture_args(output, previous)
        self.provider.calls.clear()
        with patch(PROVIDER, return_value=self.provider):
            self.apply_capture(args, cli(args)["plan_sha256"])
        manifest = read_object(output / "manifest.json")
        self.assertEqual(
            {item["file_id"]: item["version"] for item in manifest["files"]},
            {
                "file-a": "2",
                "file-overlap": "1",
            },
        )
        self.assertEqual(manifest["unavailable_previous"], ["file-b"])
        self.assertNotIn("previous_checkpoint_sha256", manifest)
        self.assertNotIn(str(self.root).encode(), canonical_json(manifest))
        self.assertNotIn(b"unselected-parent", canonical_json(manifest))
        self.assertFalse(
            {"unselected-parent", "unselected-twin", "leaving", "file-b"}
            & {identity for _, identity in self.provider.calls}
        )
        self.assertEqual(previous.read_bytes(), previous_bytes)
        self.assertEqual((first / "capture.zip").read_bytes(), original_zip)
        self.assertEqual(self.provider.reads.count("file-overlap"), 1)
        self.assertEqual(self.provider.reads.count("file-a"), 2)

        refreshed = self.ingest(output)
        self.assertEqual(refreshed["file-overlap"], baseline["file-overlap"])
        self.assertNotEqual(refreshed["file-a"]["source"], baseline["file-a"]["source"])
        self.assertNotIn("file-b", refreshed)
        self.curate(
            "pending-memo-review",
            [
                (
                    "pending-memo",
                    "Memo correction requires new review.\n",
                    refreshed["file-a"],
                )
            ],
            approved=False,
        )
        context, pending = self.authorized_view()
        self.assertEqual(pending, reviewed)
        with self.assertRaisesRegex(ContractError, "EVIDENCE_UNAVAILABLE"):
            resolve_evidence(context, **refreshed["file-a"])
        for key, citation in baseline.items():
            self.assertEqual(resolve_evidence(context, **citation), historical[key])
        for name, previous_note in old_notes.items():
            self.assertEqual(
                (self.garden / ".garden/knowledge" / name).read_bytes(),
                previous_note,
            )
        for path in (self.garden / ".garden/sources").glob("*.json"):
            record = path.read_bytes()
            self.assertNotIn(str(self.root).encode(), record)
            self.assertNotIn(b"previous_checkpoint_sha256", record)

    def test_recursive_move_stops_unselected_subtree_reads_and_retention(self):
        self.binding["recursive"] = True
        write_json(self.fixture["binding_path"], self.binding)
        self.folder("outer", "selected-folder")
        self.folder("inner", "outer")
        self.provider.items["file-a"]["parents"] = ["inner"]
        children = self.provider.children
        stat = self.provider.stat
        read = self.provider.read
        old_objects = self.fixture["vault"].audit()["objects"]

        def move_after_list(identity):
            listed = children(identity)
            if identity == "selected-folder":
                self.provider.items["outer"]["parents"] = ["unselected-parent"]
            return listed

        def move_after_stat(identity):
            metadata = stat(identity)
            if identity == "file-a":
                self.provider.items["outer"]["parents"] = ["unselected-parent"]
            return metadata

        def move_during_download(item, media_type):
            content = read(item, media_type)
            self.provider.items["outer"]["parents"] = ["unselected-parent"]
            return content

        for method, timing in (
            ("children", move_after_list),
            ("stat", move_after_stat),
            ("read", move_during_download),
        ):
            with self.subTest(timing=method):
                self.provider.items["outer"]["parents"] = ["selected-folder"]
                self.provider.calls.clear()
                self.provider.reads.clear()
                output = self.root / f"moving-{method}"
                args = self.capture_args(output)
                plan = cli(args)
                with (
                    patch(PROVIDER, return_value=self.provider),
                    patch.object(self.provider, method, side_effect=timing),
                ):
                    self.assert_refused(
                        args
                        + [
                            "--apply",
                            "--allow-network",
                            "--plan-digest",
                            plan["plan_sha256"],
                        ],
                        "CAPTURE_CHANGED",
                    )
                self.assertEqual(
                    self.provider.reads, ["file-a"] if method == "read" else []
                )
                if method == "children":
                    self.assertNotIn(("children", "outer"), self.provider.calls)
                self.assertEqual(self.fixture["vault"].audit()["objects"], old_objects)
                self.assertFalse(output.exists())
                self.assertFalse(
                    (self.root / f"moving-{method}.capture-checkpoint.json").exists()
                )

    def test_explicit_file_move_out_refuses_refresh_without_a_direct_probe(self):
        self.binding["file_ids"] = ["file-a"]
        write_json(self.fixture["binding_path"], self.binding)
        first = self.root / "first"
        args = self.capture_args(first)
        with patch(PROVIDER, return_value=self.provider):
            self.apply_capture(args, cli(args)["plan_sha256"])
        previous = self.root / "first.capture-checkpoint.json"
        saved_capture = (first / "capture.zip").read_bytes()
        saved_checkpoint = previous.read_bytes()
        saved_objects = self.fixture["vault"].audit()["objects"]
        self.provider.items["file-a"].update(
            parents=["outside-folder"], name="Moved file", version="2"
        )
        self.provider.calls.clear()
        self.provider.reads.clear()
        self.binding["captured_at"] = "2026-11-05T00:00:00Z"
        write_json(self.fixture["binding_path"], self.binding)
        target = self.root / "refresh"
        args = self.capture_args(target, previous)
        plan = cli(args)
        with patch(PROVIDER, return_value=self.provider):
            self.assert_refused(
                args
                + [
                    "--apply",
                    "--allow-network",
                    "--plan-digest",
                    plan["plan_sha256"],
                ],
                "CAPTURE_MISSING",
            )
        self.assertEqual(
            self.provider.calls,
            [("stat", "selected-folder"), ("children", "selected-folder")],
        )
        self.assertEqual(self.provider.reads, [])
        self.assertFalse(target.exists())
        self.assertEqual(previous.read_bytes(), saved_checkpoint)
        self.assertEqual((first / "capture.zip").read_bytes(), saved_capture)
        self.assertEqual(self.fixture["vault"].audit()["objects"], saved_objects)

    def test_recursive_route_checks_are_charged_to_the_same_provider_budget(self):
        self.binding.update(recursive=True, file_ids=["file-a"])
        self.binding["limits"]["max_requests"] = 5
        write_json(self.fixture["binding_path"], self.binding)
        self.folder("outer", "selected-folder")
        self.folder("inner", "outer")
        self.provider.items["file-a"]["parents"] = ["inner"]
        requests = []

        def open_metadata(request, timeout):
            self.assertEqual(request.get_method(), "GET")
            url = urlsplit(request.full_url)
            self.assertEqual(url.hostname, "www.googleapis.com")
            query = parse_qs(url.query)
            if "q" in query:
                folder_id = query["q"][0].split("'")[1]
                requests.append(("list", folder_id))
                return io.BytesIO(
                    canonical_json({"files": self.provider.children(folder_id)})
                )
            self.assertNotIn("alt", query)
            file_id = url.path.rsplit("/", 1)[-1]
            requests.append(("stat", file_id))
            return io.BytesIO(canonical_json(self.provider.stat(file_id)))

        output = self.root / "budget-limited"
        args = self.capture_args(output)
        plan = cli(args)
        provider = GoogleDriveProvider(
            self.binding["limits"], token="synthetic", opener=open_metadata
        )
        with patch(PROVIDER, return_value=provider):
            self.assert_refused(
                args
                + [
                    "--apply",
                    "--allow-network",
                    "--plan-digest",
                    plan["plan_sha256"],
                ],
                "CAPTURE_BUDGET",
            )
        self.assertEqual(
            requests,
            [
                ("stat", "selected-folder"),
                ("list", "selected-folder"),
                ("stat", "outer"),
                ("list", "outer"),
                ("stat", "outer"),
            ],
        )
        self.assertFalse(output.exists())
        self.assertEqual(self.fixture["vault"].audit()["objects"], [])

    def test_relocation_uses_current_controls_and_rebuilds_exact_drive_evidence(self):
        capture = self.root / "capture"
        args = self.capture_args(capture)
        with patch(PROVIDER, return_value=self.provider):
            self.apply_capture(args, cli(args)["plan_sha256"])
        evidence = self.ingest(capture)["file-a"]
        self.curate("review-for-relocation", [("reviewed-memo", "Reviewed memo version one.\n", evidence)], approved=True)
        context, _ = self.authorized_view()
        expected_evidence = resolve_evidence(context, **evidence)
        old_bindings = LocalBindings.load(self.configuration)
        source = open_vault(old_bindings, "synthetic-vault")
        original_bundle = source.export_bundle()
        revocation = [context.session["id"]]
        write_json(self.configuration, {**old_bindings.document, "revoked_sessions": revocation})
        updated = self.configuration.read_bytes()
        destination = self.root / "moved-vault"

        with self.assertRaisesRegex(ContractError, "^PLAN_STALE:") as rejected:
            build_vault_recovery_plan(old_bindings, "synthetic-vault", "relocate", destination)
        self.assertNotIn(str(self.root), str(rejected.exception))
        self.assertEqual(self.configuration.read_bytes(), updated)
        self.assertFalse(destination.exists())
        with self.assertRaisesRegex(ContractError, "^SESSION_REVOKED:"):
            QueryContext.load(self.configuration, self.session)

        session = self.root / "reviewed-post-revocation-session.json"
        write_json(session, {**context.session, "id": "synthetic-relocation-session"})

        def project(configuration, garden, *, write_index=False):
            selected = QueryContext.load(configuration, session)
            shared = ["--repository-root", str(garden), "--local-config", str(configuration), "--scope", str(session)]
            index = cli(["index", *shared, *(["--write"] if write_index else [])])
            pack = cli(["context", *shared, "--pack", "default", "--format", "json"])
            return canonical_json(index), canonical_json(pack), resolve_evidence(selected, **evidence)

        with patch(PROVIDER, side_effect=AssertionError("Provider opened during recovery")):
            baseline = project(self.configuration, self.garden, write_index=True)
            self.assertEqual(baseline[2], expected_evidence)
            current = LocalBindings.load(self.configuration)
            move = build_vault_recovery_plan(current, "synthetic-vault", "relocate", destination)
            self.assertTrue(move.apply(move.digest))
            self.assertFalse(move.apply(move.digest))
            self.assertEqual(project(self.configuration, self.garden), baseline)
            self.assertEqual(read_object(self.configuration)["revoked_sessions"], revocation)

            moved = LocalBindings.load(self.configuration)
            backup = self.root / "portable-backup.zip"
            exported = build_vault_recovery_plan(moved, "synthetic-vault", "export", backup)
            self.assertTrue(exported.apply(exported.digest))
            restored = self.root / "restored-vault"
            recovery = build_vault_recovery_plan(moved, "synthetic-vault", "restore", restored, input_path=backup)
            self.assertTrue(recovery.apply(recovery.digest))
            self.assertEqual(source.export_bundle(), original_bundle)
            self.assertEqual(backup.read_bytes(), original_bundle)

            clean = self.root / "clean-garden"
            clean.mkdir(mode=0o700)
            canonical = self.garden / ".garden"
            generated = read_object(canonical / "garden.json")["roots"]["generated"]
            self.assertTrue(any((canonical / path).is_dir() for path in generated))

            def skip_generated(directory, names):
                return [name for name in names if Path(directory, name).relative_to(canonical).as_posix() in generated]

            shutil.copytree(canonical, clean / ".garden", ignore=skip_generated)
            for path in generated:
                self.assertFalse((clean / ".garden" / path).exists())
            clean_config = self.root / "clean-bindings.json"
            independent = read_object(self.configuration)
            independent["gardens"][0]["root"] = str(clean)
            independent["vaults"][0]["root"] = str(restored)
            write_json(clean_config, independent)
            self.assertEqual(project(clean_config, clean, write_index=True), baseline)
        self.assertNotIn(str(self.root).encode(), baseline[0] + baseline[1])


if __name__ == "__main__":
    unittest.main()
