"""Check the bundled Mindgarden skill in an isolated Codex App Server."""

from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_codex_app_server as protocol  # noqa: E402


SKILL_NAME = "mindgarden-onboarding"
SKILL = Path(".agents", "skills", SKILL_NAME, "SKILL.md")
BUNDLED = (
    Path(__file__).resolve().parents[1] / "profiles" / "agent" / SKILL_NAME / "SKILL.md"
)
WORKSPACES = ("/work/selected", "/work/sibling")
STDOUT_LIMIT = 65_536


class SkillCatalog:
    def __init__(self, process, deadline):
        self.process = process
        self.deadline = deadline
        self.pending = b""
        self.budget = STDOUT_LIMIT

    def send(self, frame):
        self.process.stdin.write(
            json.dumps(frame, separators=(",", ":")).encode() + b"\n"
        )

    def request(self, request):
        self.send(request)
        while True:
            if b"\n" not in self.pending:
                chunk = protocol.read_stdout(
                    self.process, self.deadline, line=True, maximum=self.budget
                )
                self.budget -= len(chunk)
                self.pending += chunk
            line, _, self.pending = self.pending.partition(b"\n")
            try:
                reply = json.loads(line, object_pairs_hook=protocol.unique_fields)
                if "id" not in reply and reply.get("method") in {
                    "configWarning",
                    "remoteControl/status/changed",
                    "skills/changed",
                }:
                    continue
                if (
                    type(reply.get("id")) is not int
                    or reply["id"] != request["id"]
                    or "error" in reply
                    or "method" in reply
                    or not isinstance(reply.get("result"), dict)
                ):
                    raise ValueError
                return reply["result"]
            except (AttributeError, RecursionError, TypeError, ValueError) as error:
                raise protocol.ProbeBlocked("skill-protocol-incompatible") from error

    def verify(self, request_id, *, installed):
        result = self.request(
            {
                "id": request_id,
                "method": "skills/list",
                "params": {"cwds": list(WORKSPACES), "forceReload": True},
            }
        )
        verify_listing(result, installed=installed)


def verify_listing(result, *, installed):
    try:
        rows = result["data"]
        if len(rows) != len(WORKSPACES) or {row["cwd"] for row in rows} != set(
            WORKSPACES
        ):
            raise ValueError
        for row in rows:
            skills = row["skills"]
            if row["errors"] != [] or not isinstance(skills, list):
                raise ValueError
            target = [skill for skill in skills if skill["name"] == SKILL_NAME]
            if installed and row["cwd"] == WORKSPACES[0]:
                [skill] = target
                if (
                    skill["enabled"] is not True
                    or skill["scope"] != "repo"
                    or skill["path"] != WORKSPACES[0] + "/" + SKILL.as_posix()
                ):
                    raise ValueError
            elif target:
                raise ValueError
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise protocol.ProbeBlocked("skill-discovery-mismatch") from error


def probe(codex, expected_version):
    if sys.platform != "linux" or not (bwrap := shutil.which("bwrap")):
        raise protocol.ProbeBlocked("isolation-unavailable")
    if not (codex_path := shutil.which(codex)):
        raise protocol.ProbeBlocked("codex-unavailable")
    deadline = monotonic() + protocol.TIME_LIMIT
    skill = BUNDLED.read_bytes()
    with TemporaryDirectory(prefix="mindgarden-codex-skill-") as directory:
        workspace = Path(directory)
        stage = workspace / "selected" / SKILL
        stage.parent.mkdir(parents=True, mode=0o700)
        (workspace / "sibling").mkdir(mode=0o700)
        command, environment = protocol.sandbox_inputs(
            bwrap, Path(codex_path).resolve(), workspace
        )
        version = protocol.VERSION_LINE.fullmatch(
            protocol.command_stdout(
                [*command, "--version"], environment, deadline, "isolation-unavailable"
            )
        )
        if not version or version[1].decode("ascii") != expected_version:
            raise protocol.ProbeBlocked("version-mismatch")
        command.extend(
            [
                "app-server",
                "--listen",
                "stdio://",
                "-c",
                "analytics.enabled=false",
                "-c",
                "check_for_update_on_startup=false",
                "-c",
                'cli_auth_credentials_store="ephemeral"',
            ]
        )
        with protocol.child(command, environment, writable=True) as process:
            catalog = SkillCatalog(process, deadline)
            catalog.request(protocol.INITIALIZE)
            catalog.send(protocol.INITIALIZED)
            catalog.verify(2, installed=False)
            descriptor = os.open(stage, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(descriptor, "wb") as output:
                output.write(skill)
            catalog.verify(3, installed=True)
            stage.unlink()
            catalog.verify(4, installed=False)
            process.stdin.close()
            protocol.read_stdout(process, deadline, maximum=catalog.budget)
            protocol.successful_exit(process, deadline, "skill-protocol-incomplete")
    return {
        "status": "workspace-skill-verified",
        "version": expected_version,
        "skill_sha256": sha256(skill).hexdigest(),
        "selected_workspace_only": True,
        "absent_before_install": True,
        "removed": True,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex", default="codex", help="Trusted local standalone Codex executable"
    )
    parser.add_argument(
        "--expected-version", required=True, help="Require this exact Codex CLI version"
    )
    arguments = parser.parse_args()
    try:
        result = probe(arguments.codex, arguments.expected_version)
    except protocol.ProbeBlocked as error:
        result = {"status": "blocked", "reason": str(error)}
    except (OSError, RuntimeError, ValueError):
        result = {"status": "blocked", "reason": "local-skill-probe-failed"}
    result.update(account_checked=False, skill_invoked=False, model_calls=0)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "workspace-skill-verified" else 3


if __name__ == "__main__":
    raise SystemExit(main())
