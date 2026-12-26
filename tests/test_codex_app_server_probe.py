"""Offline regressions for a protocol probe that must stay disconnected."""

from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import patch

from scripts import check_codex_app_server as probe


def turn_schema():
    def method(name, shape):
        return {
            "properties": {
                "method": {"enum": [name]},
                "params": {"$ref": "#/definitions/v2/" + shape},
            }
        }

    def fields(**properties):
        return {
            "required": list(properties),
            "properties": {name: {"type": kind} for name, kind in properties.items()},
        }

    return {
        "ClientRequest": {
            "oneOf": [
                method("initialize", "InitializeParams"),
                method("thread/start", "ThreadStartParams"),
                method("turn/start", "TurnStartParams"),
                method("turn/interrupt", "TurnInterruptParams"),
            ]
        },
        "ClientNotification": {"oneOf": [method("initialized", "InitializedParams")]},
        "ServerNotification": {
            "oneOf": [
                method("turn/started", "TurnStartedNotification"),
                method("turn/completed", "TurnCompletedNotification"),
                method("item/agentMessage/delta", "AgentMessageDeltaNotification"),
            ]
        },
        "InitializeResponse": fields(
            platformFamily="string", platformOs="string", userAgent="string"
        ),
        "v2": {
            "ThreadStartParams": {
                "properties": {
                    "cwd": {"type": ["string", "null"]},
                    "ephemeral": {"type": ["boolean", "null"]},
                    "sandbox": {"anyOf": [{"$ref": "#/definitions/v2/SandboxMode"}]},
                    "approvalPolicy": {
                        "anyOf": [{"$ref": "#/definitions/v2/AskForApproval"}]
                    },
                },
            },
            "ThreadStartResponse": fields(
                thread="object", cwd="string", approvalPolicy="string", sandbox="object"
            ),
            "Thread": fields(id="string", ephemeral="boolean", turns="array"),
            "TurnStartParams": fields(threadId="string", input="array"),
            "TurnInterruptParams": fields(threadId="string", turnId="string"),
            "TurnStartedNotification": fields(threadId="string", turn="object"),
            "TurnCompletedNotification": fields(threadId="string", turn="object"),
            "AgentMessageDeltaNotification": fields(
                threadId="string", turnId="string", itemId="string", delta="string"
            ),
            "TurnStatus": {"enum": ["completed", "failed", "interrupted"]},
            "SandboxMode": {"enum": ["read-only"]},
            "AskForApproval": {"oneOf": [{"enum": ["never"]}]},
            "SandboxPolicy": {
                "oneOf": [{"properties": {"type": {"enum": ["readOnly"]}}}]
            },
        },
    }


class CodexAppServerProbeTests(unittest.TestCase):
    def test_sandbox_mounts_and_environment_exclude_credentials(self):
        original = {
            "HOME": "/home/example",
            "CODEX_HOME": "/home/example/.codex",
            "OPENAI_API_KEY": "credential-canary",
        }
        with patch.dict(os.environ, original, clear=True):
            command, environment = probe.sandbox_inputs(
                "/bin/bwrap",
                Path("/bin/codex-test"),
                Path("/var/tmp/probe-test"),
            )
            self.assertEqual(dict(os.environ), original)
        self.assertEqual(
            environment,
            {key: original[key] for key in ("HOME", "CODEX_HOME")},
        )
        self.assertIn("--unshare-all", command)
        self.assertIn("--die-with-parent", command)
        self.assertIn("--new-session", command)
        self.assertNotIn("--share-net", command)
        self.assertEqual(command.count("--bind"), 1)
        self.assertEqual(
            command[command.index("--bind") + 1 :][:2], ["/var/tmp/probe-test", "/work"]
        )
        self.assertEqual(command.count("--ro-bind"), 1)
        self.assertEqual(
            command[command.index("--ro-bind") + 1 :][:2],
            ["/bin/codex-test", "/probe/codex"],
        )

    @unittest.skipUnless(os.name == "posix", "Probe reads POSIX process pipes")
    def test_sends_only_handshake_messages(self):
        code = r"""
import json
import sys
request = json.loads(sys.stdin.readline())
assert request["method"] == "initialize"
print(json.dumps({
    "id": request["id"],
    "result": {"userAgent": "value-canary", "platformFamily": "unix", "platformOs": "linux"},
}) + "\n" + json.dumps({"method": "warning", "params": {"message": "value-canary"}}), flush=True)
assert json.loads(sys.stdin.readline()) == {"method": "initialized", "params": {}}
assert not sys.stdin.readline()
"""
        output = StringIO()
        with redirect_stdout(output):
            probe.handshake(
                [sys.executable, "-c", code],
                {},
                monotonic() + 4,
                {"userAgent", "platformFamily", "platformOs"},
            )
        self.assertEqual(output.getvalue(), "")

    @unittest.skipUnless(os.name == "posix", "Probe reads POSIX process pipes")
    def test_response_bounds_failure_and_child_cleanup(self):
        for code, reason in (
            ("print('x' * 100000, flush=True)", "stdout-limit"),
            (
                "print('{bad private-path-canary}', flush=True)",
                "handshake-incompatible",
            ),
            ("import time; time.sleep(60)", "timeout"),
        ):
            with self.subTest(reason=reason):
                real_popen = subprocess.Popen
                processes = []

                def observe(*args, **kwargs):
                    process = real_popen(*args, **kwargs)
                    processes.append(process)
                    return process

                with patch.object(probe.subprocess, "Popen", side_effect=observe):
                    with self.assertRaisesRegex(probe.ProbeBlocked, f"^{reason}$"):
                        probe.handshake(
                            [sys.executable, "-c", code],
                            {},
                            monotonic() + (0.05 if reason == "timeout" else 4),
                            {"userAgent"},
                        )
                self.assertEqual(len(processes), 1)
                self.assertIsNotNone(processes[0].poll())

    def test_schema_limits_and_missing_handshake_contract(self):
        with TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            directory = workspace / "schema"
            directory.mkdir()
            bundle = directory / probe.SCHEMA_BUNDLE
            bundle.write_text("{}")
            with self.assertRaisesRegex(probe.ProbeBlocked, "^schema-incompatible$"):
                probe.schema_check(workspace)
            bundle.write_bytes(b"x" * (probe.MAX_SCHEMA_BYTES + 1))
            with self.assertRaisesRegex(probe.ProbeBlocked, "^schema-limit$"):
                probe.schema_check(workspace)

    def test_turn_schema_requires_supported_safety_and_lifecycle_fields(self):
        schema = turn_schema()
        self.assertFalse(probe.check_turn_schema(schema))
        read_only = schema["v2"]["SandboxPolicy"]["oneOf"][0]["properties"]
        read_only["access"] = {"type": "object"}
        self.assertTrue(probe.check_turn_schema(schema))
        for change in (
            lambda value: value["ClientRequest"]["oneOf"].pop(),
            lambda value: value["ServerNotification"]["oneOf"].pop(),
            lambda value: value["v2"]["ThreadStartParams"]["properties"].pop(
                "ephemeral"
            ),
            lambda value: value["v2"]["SandboxMode"].update(enum=["workspace-write"]),
            lambda value: value["v2"]["TurnStartParams"]["properties"].update(
                input={"type": "object"}
            ),
            lambda value: value["v2"]["TurnStatus"]["enum"].remove("interrupted"),
        ):
            incompatible = deepcopy(schema)
            change(incompatible)
            with self.assertRaisesRegex(
                probe.ProbeBlocked, "^turn-schema-incompatible$"
            ):
                probe.check_turn_schema(incompatible)

    @unittest.skipUnless(os.name == "posix", "Probe reads POSIX process pipes")
    def test_opt_in_opens_only_one_ephemeral_thread_and_never_sends_a_turn(self):
        code = r"""
import json
import sys
request = json.loads(sys.stdin.readline())
assert request["method"] == "initialize"
print(json.dumps({"id": request["id"], "result": {"userAgent": "synthetic"}}), flush=True)
assert json.loads(sys.stdin.readline()) == {"method": "initialized", "params": {}}
request = json.loads(sys.stdin.readline())
assert request == {"id": 2, "method": "thread/start", "params":{
    "cwd": "/work", "ephemeral": True, "sandbox": "read-only", "approvalPolicy": "never",
}}
print(json.dumps({"method": "remoteControl/status/changed", "params": {"status": "disabled"}}))
print(json.dumps({
    "id": request["id"], "result": {
        "thread": {"id": "opaque-thread-canary", "ephemeral": True, "path": None, "turns": []},
        "cwd": "/work", "approvalPolicy": "never", "instructionSources": [],
        "sandbox": {"type": "readOnly", "networkAccess": False},
    },
}))
print(json.dumps({"method": "thread/started", "params": {"thread": {"id": "opaque-thread-canary"}}}), flush=True)
assert not sys.stdin.readline(), "No account, turn, or other request is allowed"
"""
        output = StringIO()
        with redirect_stdout(output):
            probe.handshake(
                [sys.executable, "-c", code],
                {},
                monotonic() + 4,
                {"userAgent"},
                turn_preflight=True,
            )
        self.assertEqual(output.getvalue(), "")

    def test_preflight_rejects_unsafe_receipts_notifications_and_requests(self):
        report = {
            "thread": {
                "id": "opaque-fixture",
                "ephemeral": True,
                "turns": [],
                "path": None,
            },
            "cwd": "/work",
            "approvalPolicy": "never",
            "instructionSources": [],
            "sandbox": {"type": "readOnly", "networkAccess": False},
        }
        probe.verify_thread_response(report)
        for changes in (
            {"thread": {**report["thread"], "ephemeral": False}},
            {"thread": {**report["thread"], "path": "/private-path-canary"}},
            {
                "thread": {
                    **report["thread"],
                    "turns": [{"id": "historical-turn-canary"}],
                }
            },
            {"instructionSources": ["/private-path-canary"]},
            {"approvalPolicy": "on-request"},
            {"sandbox": {"type": "readOnly", "networkAccess": 0}},
        ):
            with self.assertRaisesRegex(
                probe.ProbeBlocked, "^thread-preflight-incompatible$"
            ):
                probe.verify_thread_response({**report, **changes})
        for invalid in (
            {"id": 3, "result": report},
            {
                "id": 2,
                "method": "account/chatgptAuthTokens/refresh",
                "params": {},
                "result": {},
            },
            {"method": "turn/started", "params": {}},
            {"method": "remoteControl/status/changed", "params": {"status": "enabled"}},
        ):
            with self.assertRaisesRegex(
                probe.ProbeBlocked, "^thread-preflight-incompatible$"
            ):
                probe.thread_frame(json.dumps(invalid).encode())
        with self.assertRaisesRegex(
            probe.ProbeBlocked, "^thread-preflight-incompatible$"
        ):
            probe.thread_frame(b'{"id": 2, "id": 3, "result": {}}')

    def test_turn_preflight_needs_an_exact_version_before_launch(self):
        with patch.object(
            probe.subprocess, "Popen", side_effect=AssertionError("Process started")
        ):
            with self.assertRaisesRegex(probe.ProbeBlocked, "^version-pin-required$"):
                probe.probe("codex-fixture", turn_preflight=True)

    def test_no_isolation_stops_before_version_or_handshake(self):
        output = StringIO()
        with (
            patch.object(probe.sys, "platform", "darwin"),
            patch.object(
                probe.subprocess, "Popen", side_effect=AssertionError("Process started")
            ),
            patch.object(probe.sys, "argv", ["check_codex_app_server.py"]),
            redirect_stdout(output),
        ):
            self.assertEqual(probe.main(), 3)
        self.assertEqual(
            json.loads(output.getvalue()),
            {
                "status": "blocked",
                "reason": "isolation-unavailable",
                "connected": False,
                "account_checked": False,
                "model_calls": 0,
            },
        )
