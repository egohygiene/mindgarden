"""Immutable storage and exact portable source-reference conformance."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from mindgarden.adapters.filesystem import FilesystemVault
from mindgarden.application.bindings import LocalBindings
from mindgarden.application.storage import content_resolver
from mindgarden.domain.contracts import digest_bytes
from mindgarden.domain.garden import inspect_garden
from mindgarden.domain.scope import local_scope
from mindgarden.domain.storage import ContentState
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.cli import main
from tests.support_v1 import add_source, create_garden, write_json


class LocalVaultTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.workspace = self.root / "garden"
        create_garden(self.workspace)
        self.vault = FilesystemVault(self.root / "vault", "synthetic-vault")
        self.configuration = self.root / "bindings.json"
        write_json(self.configuration, {"schema": "mindgarden.local-bindings/v1", "gardens": [{
            "id": "synthetic-garden", "root": str(self.workspace), "scope": local_scope()}],
            "vaults": [{"id": "synthetic-vault", "root": str(self.vault.root), "adapter": "filesystem"}],
            "revoked_sessions": []})

    def initialize(self):
        plan = self.vault.plan_init(digest_bytes(self.configuration.read_bytes()))
        self.vault.initialize(plan, plan["plan_sha256"])

    def test_plan_apply_is_digest_bound_and_idempotent(self):
        args = ["vault", "init", "--local-config", str(self.configuration), "--vault-id", "synthetic-vault"]
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(args + ["--plan"]), 0)
        plan = json.loads(output.getvalue())
        self.assertFalse(self.vault.root.exists())
        self.assertNotIn(str(self.root), output.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(args + ["--apply", "--plan-digest", plan["plan_sha256"]]), 0)
        self.assertFalse(self.vault.initialize(plan, plan["plan_sha256"]))
        with self.assertRaisesRegex(ContractError, "PLAN_STALE"):
            self.vault.initialize(plan, "0" * 64)

    def test_duplicate_bytes_are_one_immutable_object_and_work_without_network(self):
        self.initialize()
        with patch("socket.socket", side_effect=AssertionError("Network access attempted")):
            first = self.vault.put(b"Synthetic immutable source.\n")
            second = self.vault.put(b"Synthetic immutable source.\n")
            self.assertEqual(first, second)
            self.assertEqual(self.vault.get(first), b"Synthetic immutable source.\n")
            self.assertEqual(self.vault.audit()["status"], "verified")
        self.assertEqual(len(self.vault.audit()["objects"]), 1)
        self.assertEqual(list(self.vault.root.rglob(".staging")), [])
        self.assertFalse(self.vault.capabilities()["encryption"])
        self.assertFalse(self.vault.capabilities()["remote"])

    @unittest.skipUnless(os.name == "posix", "requires process termination and a POSIX writer lease")
    def test_interrupted_put_before_and_after_link_recovers_in_a_fresh_process(self):
        self.initialize()
        original = b"Existing synthetic immutable evidence.\n"
        original_id = self.vault.put(original)
        source_dir = Path(__file__).resolve().parents[1] / "src"
        child = '''
from contextlib import contextmanager
import os
from pathlib import Path
import signal
import sys

sys.path.insert(0, sys.argv[1])
from mindgarden.adapters.filesystem import FilesystemVault

vault = FilesystemVault(Path(sys.argv[2]), "synthetic-vault")
phase = sys.argv[3]
content = sys.argv[4].encode()
link = os.link
open_descriptor = os.fdopen

@contextmanager
def interrupt_write(descriptor, mode, **options):
    with open_descriptor(descriptor, mode, **options) as stream:
        if mode == "wb":
            stream.write(content[:len(content) // 2])
            stream.flush()
            os.kill(os.getpid(), signal.SIGKILL)
        yield stream

def interrupt(staged, target):
    if phase == "after-link":
        link(staged, target)
    os.kill(os.getpid(), signal.SIGKILL)

if phase == "during-write":
    os.fdopen = interrupt_write
elif phase != "retry":
    os.link = interrupt
print(vault.put(content))
'''
        for phase in ("during-write", "before-link", "after-link"):
            with self.subTest(phase=phase):
                content = f"Synthetic interrupted source ({phase})."
                identity = "sha256:" + digest_bytes(content.encode())
                arguments = [sys.executable, "-c", child, str(source_dir), str(self.vault.root)]
                interrupted = subprocess.run(arguments + [phase, content], capture_output=True, timeout=30)
                self.assertEqual(interrupted.returncode, -signal.SIGKILL, interrupted.stderr.decode())

                reopened = FilesystemVault(self.vault.root, "synthetic-vault")
                self.assertEqual(reopened.audit()["status"], "verified")
                expected = ContentState.AVAILABLE if phase == "after-link" else ContentState.MISSING
                self.assertEqual(reopened.state(identity), expected)
                if expected == ContentState.MISSING:
                    self.assertEqual(reopened.audit({identity})["status"], "invalid")
                reopened.export_bundle()
                self.assertEqual(reopened.get(original_id), original)

                retried = subprocess.run(arguments + ["retry", content], capture_output=True, timeout=30, check=True)
                self.assertEqual(retried.stdout.decode().strip(), identity)
                self.assertEqual(reopened.get(identity), content.encode())
                self.assertEqual(reopened.audit({original_id, identity})["status"], "verified")

        backup = self.vault.export_bundle()
        self.assertEqual(len(list(self.vault.root.glob("objects/sha256/*/.staging/put-*"))), 3)
        restored = FilesystemVault(self.root / "restored", "synthetic-vault")
        self.assertTrue(restored.restore_bundle(backup, digest_bytes(backup)))
        self.assertEqual(restored.export_bundle(), backup)
        self.assertEqual(len(restored.audit()["objects"]), 4)

    def test_audit_does_not_accept_unrecognized_files_in_staging(self):
        self.initialize()
        content_id = self.vault.put(b"Synthetic verified original.")
        staging = self.vault._object_path(content_id).parent / ".staging"
        staging.mkdir(mode=0o700)
        unknown = staging / "unowned.txt"
        unknown.write_text("Synthetic unrelated bytes.")
        self.assertEqual(self.vault.audit()["status"], "invalid")
        with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
            self.vault.export_bundle()
        self.assertEqual(unknown.read_text(), "Synthetic unrelated bytes.")
        if os.name == "posix":
            try:
                staging.chmod(0)
                with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
                    self.vault.export_bundle()
            finally:
                staging.chmod(0o700)
            self.assertEqual(unknown.read_text(), "Synthetic unrelated bytes.")

    def test_audit_cannot_treat_an_unreadable_object_bucket_as_empty(self):
        self.initialize()
        content = b"Synthetic original in an unreadable bucket."
        content_id = self.vault.put(content)
        bucket = self.vault._object_path(content_id).parent
        scandir = os.scandir

        def deny_bucket(path):
            if Path(path) == bucket:
                raise PermissionError("Simulated local directory permission failure")
            return scandir(path)

        with patch("mindgarden.adapters.filesystem.os.scandir", side_effect=deny_bucket):
            with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED: vault inventory cannot be inspected"):
                self.vault.audit()
            with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
                self.vault.export_bundle()
        self.assertEqual(self.vault.get(content_id), content)

    def test_missing_unavailable_corrupted_and_unsupported_states(self):
        content_id = "sha256:" + "0" * 64
        self.assertEqual(self.vault.state(content_id), ContentState.UNAVAILABLE)
        self.initialize()
        self.assertEqual(self.vault.state(content_id), ContentState.MISSING)
        content_id = self.vault.put(b"Synthetic source")
        path = self.vault._object_path(content_id)
        path.chmod(0o600); path.write_bytes(b"Tampered synthetic source")
        self.assertEqual(self.vault.state(content_id), ContentState.CORRUPTED)
        with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
            self.vault.get(content_id)
        self.assertEqual(self.vault.audit()["status"], "invalid")
        manifest = self.vault.manifest(); manifest["format_version"] = "unsupported"
        write_json(self.vault.root / "vault.json", manifest)
        self.assertEqual(self.vault.state(content_id), ContentState.UNSUPPORTED)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires local named pipes")
    def test_audit_and_export_reject_special_inventory_entries(self):
        self.initialize()
        retained = b"Synthetic immutable original"
        valid_id = self.vault.put(retained)
        invalid_id = "sha256:" + "0" * 64
        object_pipe = self.vault._object_path(invalid_id)
        object_pipe.parent.mkdir(exist_ok=True)
        unowned_pipe = self.vault.root / "unowned-pipe"
        os.mkfifo(object_pipe)
        os.mkfifo(unowned_pipe)
        options = ["--local-config", str(self.configuration), "--vault-id", "synthetic-vault"]

        with redirect_stdout(io.StringIO()) as audit:
            self.assertEqual(main(["vault", "audit", *options]), 3)
        self.assertEqual(json.loads(audit.getvalue())["objects"], [
            {"content_id": None, "state": "unsupported"},
            {"content_id": invalid_id, "state": "corrupted"},
            {"content_id": valid_id, "state": "available"},
        ])
        self.assertNotIn(str(self.root), audit.getvalue())

        open_original = os.open

        def guard_open(path, flags):
            if path in (object_pipe, unowned_pipe):
                raise AssertionError("opened a non-regular file")
            return open_original(path, flags)

        with patch("mindgarden.adapters.filesystem.os.open", side_effect=guard_open):
            self.assertEqual(self.vault.state(invalid_id), ContentState.CORRUPTED)
            with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
                self.vault.get(invalid_id)
        destination = self.root / "backup.zip"
        with redirect_stderr(io.StringIO()) as error:
            self.assertEqual(main(["vault", "export", *options, "--output", str(destination), "--plan"]), 3)
        self.assertIn("VAULT_INTEGRITY", error.getvalue())
        self.assertNotIn(str(self.root), error.getvalue())
        self.assertFalse(destination.exists())
        self.assertTrue(stat.S_ISFIFO(object_pipe.lstat().st_mode))
        self.assertTrue(stat.S_ISFIFO(unowned_pipe.lstat().st_mode))
        self.assertEqual(self.vault.get(valid_id), retained)

    @unittest.skipUnless(hasattr(os, "O_NONBLOCK"), "requires nonblocking file opens")
    def test_manifest_and_object_reject_a_nonregular_descriptor_after_open(self):
        self.initialize()
        content_id = self.vault.put(b"Synthetic immutable original")
        open_original = os.open
        read_fd, write_fd = os.pipe()
        self.addCleanup(os.close, read_fd)
        self.addCleanup(os.close, write_fd)
        for target in (self.vault._object_path(content_id), self.vault.root / "vault.json"):
            with self.subTest(target=target.name):
                def open_replaced(path, flags):
                    if path != target:
                        return open_original(path, flags)
                    self.assertTrue(flags & os.O_NONBLOCK)
                    return os.dup(read_fd)

                with patch("mindgarden.adapters.filesystem.os.open", side_effect=open_replaced):
                    self.assertEqual(self.vault.state(content_id), ContentState.CORRUPTED)
                    with self.assertRaisesRegex(ContractError, "VAULT_CORRUPTED"):
                        self.vault.get(content_id)

    def test_v1_source_ref_resolves_via_bindings_and_normal_cli(self):
        self.initialize()
        content = b"Exact synthetic evidence.\n"
        content_id = self.vault.put(content)
        record = add_source(self.workspace, content, vault_reference={"id": "synthetic-vault", "content_id": content_id})
        self.assertNotIn(str(self.root), json.dumps(record))
        self.assertEqual(inspect_garden(self.workspace).report()["status"], "incomplete")
        bindings = LocalBindings.load(self.configuration)
        snapshot = inspect_garden(self.workspace, content_resolver=content_resolver(bindings))
        self.assertEqual(snapshot.report()["status"], "valid")
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["validate", "--repository-root", str(self.workspace), "--local-config",
                                   str(self.configuration), "--format", "json"]), 0)
        self.assertNotIn(str(self.root), output.getvalue())

    def test_unowned_directories_and_symlinks_are_never_adopted(self):
        self.vault.root.mkdir()
        marker = self.vault.root / "unowned.txt"; marker.write_text("Synthetic untouched file.")
        plan = self.vault.plan_init("0" * 64)
        with self.assertRaises(ContractError):
            self.vault.initialize(plan, plan["plan_sha256"])
        self.assertEqual(marker.read_text(), "Synthetic untouched file.")
        marker.unlink(); self.initialize()
        (self.vault.root / "objects").symlink_to(self.root)
        with self.assertRaisesRegex(ContractError, "PATH_SYMLINK"):
            self.vault.put(b"Synthetic source")

    def test_content_identity_cannot_disagree_with_artifact_checksum(self):
        self.initialize()
        content_id = self.vault.put(b"Synthetic source")
        artifact = {"vault": {"id": "synthetic-vault", "content_id": content_id},
                    "sha256": "0" * 64, "size_bytes": 16}
        with self.assertRaisesRegex(ContractError, "CONTENT_ID"):
            content_resolver(LocalBindings.load(self.configuration))(artifact)
