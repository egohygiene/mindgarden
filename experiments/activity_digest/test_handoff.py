"""Test file-based handoff through separate fictional reader processes."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from mindgarden.domain.contracts import canonical_json, digest_bytes

from .demo import HIDDEN, SELECTED, fixture
from .model import Grant, _state_digest, read_activity


class ActivityHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()

    def command(self, *arguments):
        return subprocess.run(
            [sys.executable, "-B", "-m", "experiments.activity_digest.handoff", *map(str, arguments)],
            capture_output=True, timeout=15,
        )

    def save(self, name, body):
        path = self.workspace / name
        path.write_bytes(body)
        path.chmod(0o600)
        return path

    def success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(result.stderr, b"")
        self.assertNotIn(b"canary", result.stdout)
        return result.stdout

    def denial(self, result):
        self.assertEqual(result.returncode, 3, result.stderr.decode())
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr,
                         b"ACTIVITY_UNAVAILABLE: verify the local scoped digest and reader checkpoint.\n")

    def emit(self, reader, count, previous=None):
        extra = ["--previous", previous] if previous is not None else []
        return self.success(self.command("emit", "--reader", reader, "--captures", count, *extra))

    def receive(self, reader, update, previous=None):
        extra = ["--previous", previous] if previous is not None else []
        return self.command("consume", "--reader", reader, "--input", update, *extra)

    def test_second_reader_rebuilds_and_maintains_its_own_cursor_after_restart(self):
        first_raw = self.emit("reader-a", 1)
        first = self.save("first.json", first_raw)
        second_raw = self.emit("reader-b", 2, first)
        second = self.save("second.json", second_raw)
        initial_a, initial_b = map(json.loads, (first_raw, second_raw))
        self.assertIn("repositories", initial_b)
        self.assertNotEqual(initial_a["cursor"]["scope"], initial_b["cursor"]["scope"])
        changes_a = self.emit("reader-a", 3, first)
        changes_b = self.emit("reader-b", 3, second)
        update_a = self.save("changes-a.json", changes_a)
        update_b = self.save("changes-b.json", changes_b)
        self.assertEqual(len(json.loads(changes_a)["changes"]), 4)
        self.assertEqual(len(json.loads(changes_b)["changes"]), 2)
        rebuilt = {}
        for reader, update, previous in (("reader-a", update_a, first), ("reader-b", update_b, second)):
            result = self.success(self.receive(reader, update, previous))
            self.assertEqual(result, self.emit(reader, 3))
            rebuilt[reader] = json.loads(result)
            self.assertLess(len(update.read_bytes()), len(result))
        self.assertEqual(rebuilt["reader-a"]["activity"], rebuilt["reader-b"]["activity"])
        self.denial(self.receive("reader-b", update_a, second))
        self.denial(self.receive("reader-a", update_a))
        self.assertEqual(first.read_bytes(), first_raw)
        self.assertEqual(second.read_bytes(), second_raw)

    def test_damaged_checkpoints_and_incomplete_change_history_fail(self):
        first_raw = self.emit("reader-a", 1)
        first = self.save("first.json", first_raw)
        original_changes = self.emit("reader-a", 3, first)
        for field in ("event", "receipt"):
            with self.subTest(field=field):
                derived = json.loads(original_changes)
                derived["changes"][0][field]["base_revision"] = "sha256:" + ("0" * 64)
                damaged = self.save(f"bad-{field}.json", canonical_json(derived))
                self.denial(self.receive("reader-a", damaged, first))
        missing = json.loads(original_changes)
        missing["changes"].pop(0)
        self.denial(self.receive("reader-a", self.save("gap.json", canonical_json(missing)), first))
        invalid = json.loads(first_raw)
        invalid["cursor"]["revision"] = "sha256:" + ("0" * 64)
        invalid_cursor = self.save("repair.json", canonical_json(invalid))
        replacement = self.emit("reader-a", 3, invalid_cursor)
        self.assertNotIn("changes", json.loads(replacement))
        self.assertEqual(self.success(self.receive("reader-a", self.save("baseline.json", replacement))),
                         self.emit("reader-a", 3))

    def test_scope_and_private_file_checks_happen_before_emitting_output(self):
        selected = Grant("reader-a", frozenset({SELECTED}), "public")
        offered = read_activity(fixture()[:1], selected).document()
        outside = fixture()[0][1]
        self.assertEqual(outside.repository, HIDDEN)
        denied = {**json.loads(outside.source_bytes()), "evidence": {
            "sha256": digest_bytes(outside.source_bytes()),
            "source": outside.evidence().source, "locator": "artifact",
            "revision": outside.evidence().revision,
        }}
        offered["repositories"].append(denied)
        rows = dict(read_activity(fixture()[:1], selected).batch.checkpoint.state)
        rows[outside.key] = canonical_json(denied).decode("utf-8")
        offered["state_sha256"] = _state_digest(rows)
        self.denial(self.receive("reader-a", self.save("disallowed.json", canonical_json(offered))))
        open_file = self.save("not-private.json", self.emit("reader-a", 1))
        open_file.chmod(0o644)
        self.denial(self.receive("reader-a", open_file))
