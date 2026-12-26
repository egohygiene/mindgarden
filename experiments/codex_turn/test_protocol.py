"""Exercise a scripted process over stdio with actual scoped review input."""

from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.application.query import QueryContext
from mindgarden.application.studio_assistant import FixtureAssistant, prepare_turn
from mindgarden.domain.contracts import canonical_json, read_object
from mindgarden.domain.validation import ContractError
from mindgarden.interfaces.visit_demo import prepare_demo
from tests.support_v1 import add_knowledge

from .protocol import (
    PROVIDER,
    ProtocolError,
    StdioFrames,
    rehearse_turn,
    reviewed_disclosure,
)


REQUEST = {
    "question": "What accessibility experiment is proposed?",
    "lens": "garden",
    "focus": "synthetic-garden/mock-career",
}


class RehearsalProvider(FixtureAssistant):
    name = PROVIDER


@contextmanager
def scripted_process(mode, workspace, *, timeout=8):
    command = [
        sys.executable,
        "-I",
        "-B",
        str(Path(__file__).with_name("scripted_server.py")),
        mode,
    ]
    with subprocess.Popen(
        command,
        cwd=workspace,
        env={},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        bufsize=0,
    ) as process:
        try:
            yield StdioFrames(process, timeout=timeout), process
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=0.4)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)


class CodexTurnProtocolTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="mindgarden-codex-rehearsal-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.scratch = root / "runtime"
        self.scratch.mkdir(mode=0o700)
        self.config, self.session = prepare_demo(root / "garden")
        binding = read_object(self.config)["gardens"][0]
        add_knowledge(
            Path(binding["root"]),
            "private-never-send",
            body="A fictional denied note.",
            reviewed=False,
        )
        self.context = QueryContext.load(self.config, self.session)
        provider = RehearsalProvider()
        self.preview = prepare_turn(self.context, provider, REQUEST)
        request = {**REQUEST, "preview_sha256": self.preview.preview["preview_sha256"]}
        self.prepared = prepare_turn(self.context, provider, request, run=True)
        self.disclosure = reviewed_disclosure(self.prepared)

    def events(self, wire, cancelled=lambda: False):
        return rehearse_turn(
            wire,
            str(self.scratch),
            self.prepared,
            check_live=self.context.check_live,
            cancelled=cancelled,
        )

    def test_exact_approval_and_minimal_disclosure(self):
        with self.assertRaisesRegex(ProtocolError, "CODEX_TURN_APPROVAL"):
            reviewed_disclosure(self.preview)
        note = self.preview.preview["records"][0]
        [sent] = json.loads(self.disclosure)["reviewed_notes"]
        self.assertEqual(set(sent), {"title", "content", "caveats", "uncertainty"})
        self.assertEqual(sent["content"], note["content"])
        for excluded in (
            str(self.scratch.parent),
            "private-never-send",
            note["reference"]["revision"],
            note["sources"][0]["content_sha256"],
        ):
            self.assertNotIn(excluded, self.disclosure)

    def test_stream_handles_notification_before_response(self):
        [note] = self.preview.preview["records"]
        with patch("socket.socket", side_effect=AssertionError("Unexpected network")):
            with scripted_process("pre-response-delta", self.scratch) as (
                wire,
                process,
            ):
                self.assertEqual(
                    list(self.events(wire)),
                    [
                        {"type": "text", "text": "Reviewed fixture "},
                        {"type": "text", "text": "answer."},
                        {
                            "type": "citation",
                            "reference": note["reference"],
                            "citation": note["sources"][0],
                        },
                        {"type": "done"},
                    ],
                )
        self.assertEqual(process.returncode, 0)

    def test_interrupt_suppresses_late_text_and_recovers_in_fresh_process(self):
        interrupted = False
        with scripted_process("interrupt", self.scratch) as (wire, process):
            stream = self.events(wire, lambda: interrupted)
            self.assertEqual(
                next(stream), {"type": "text", "text": "Reviewed fixture "}
            )
            interrupted = True
            self.assertEqual(list(stream), [{"type": "interrupted"}])
        self.assertEqual(process.returncode, 0)
        with scripted_process("complete", self.scratch) as (wire, process):
            self.assertEqual(list(self.events(wire))[-1], {"type": "done"})
        self.assertEqual(process.returncode, 0)

    def test_cancel_before_turn_start_sends_no_disclosure(self):
        with scripted_process("pre-dispatch-cancel", self.scratch) as (wire, process):
            self.assertEqual(
                list(self.events(wire, lambda: True)), [{"type": "interrupted"}]
            )
        self.assertEqual(process.returncode, 0)

    def test_revocation_stops_delivery(self):
        with scripted_process("revoked", self.scratch) as (wire, process):
            stream = self.events(wire)
            self.assertEqual(next(stream)["type"], "text")
            config = read_object(self.config)
            config["revoked_sessions"] = [read_object(self.session)["id"]]
            self.config.write_bytes(canonical_json(config))
            with self.assertRaisesRegex(ContractError, "SESSION_REVOKED"):
                next(stream)
        self.assertEqual(process.returncode, 0)

    def test_denials_and_invalid_frames_emit_no_text(self):
        modes = {
            "persistent-thread": "CODEX_TURN_PROTOCOL",
            "tool-request": "CODEX_TURN_SERVER_REQUEST",
            "wrong-thread": "CODEX_TURN_PROTOCOL",
            "unsupported-item": "CODEX_TURN_UNSUPPORTED_ITEM",
            "malformed": "CODEX_TURN_PROTOCOL",
            "output-budget": "CODEX_TURN_BUDGET",
            "wire-budget": "CODEX_TURN_BUDGET",
            "disconnect": "CODEX_TURN_DISCONNECTED",
            "timeout": "CODEX_TURN_TIMEOUT",
        }
        for mode, code in modes.items():
            timeout = 3 if mode == "timeout" else 8
            with (
                self.subTest(mode=mode),
                scripted_process(mode, self.scratch, timeout=timeout) as (wire, _),
            ):
                with self.assertRaisesRegex(ProtocolError, code):
                    next(self.events(wire))
