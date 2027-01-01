"""Exercise a temporary skills-only marketplace in a network-isolated Codex home."""

from __future__ import annotations

import json
import shutil
import sys
import tomllib
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_codex_skill_host as host

protocol = host.protocol
Blocked = protocol.ProbeBlocked
ROOT = Path(__file__).resolve().parents[1]
MARKET = "mindgarden-lab"
PLUGIN = "mindgarden"
PLUGIN_ID = f"{PLUGIN}@{MARKET}"
SKILL = Path("skills", host.SKILL_NAME, "SKILL.md")
REGISTRY = Path("registry")
BUNDLE = REGISTRY / "plugins" / PLUGIN
CACHE = Path("state/plugins/cache") / MARKET / PLUGIN
SETTINGS = [
    "-c",
    "analytics.enabled=false",
    "-c",
    "check_for_update_on_startup=false",
    "-c",
    'cli_auth_credentials_store="ephemeral"',
]


def manifest_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def compose(version, skill, reviewed_digest):
    if sha256(skill).hexdigest() != reviewed_digest:
        raise Blocked("skill-digest-mismatch")
    manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": PLUGIN,
        "version": version,
        "description": "Guide a reviewed local Garden with the existing Mindgarden CLI.",
    }
    marketplace = {
        "name": MARKET,
        "plugins": [
            {
                "name": PLUGIN,
                "source": {"source": "local", "path": f"./plugins/{PLUGIN}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }
        ],
    }
    return {
        Path("plugin.json"): manifest_bytes(manifest),
        SKILL: skill,
    }, manifest_bytes(marketplace)


def stage(root, files, marketplace):
    for path, content in [
        (REGISTRY / ".agents/plugins/marketplace.json", marketplace),
        *((BUNDLE / name, data) for name, data in files.items()),
    ]:
        target = root / path
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(content)


def verify_cache(directory, files):
    entries = list(directory.rglob("*"))
    if directory.is_symlink() or any(path.is_symlink() for path in entries):
        raise Blocked("plugin-cache-mismatch")
    members = {path.relative_to(directory) for path in entries if not path.is_dir()}
    if members != files.keys():
        raise Blocked("plugin-cache-mismatch")
    for name, expected in files.items():
        path = directory / name
        if (
            not path.is_file()
            or path.stat().st_size != len(expected)
            or path.read_bytes() != expected
        ):
            raise Blocked("plugin-cache-mismatch")


def verify_listing(result, version, present):
    """A user plugin must match in both workspaces, unlike a repo skill."""
    try:
        rows = result["data"]
        if len(rows) != 2 or {r["cwd"] for r in rows} != set(host.WORKSPACES):
            raise ValueError
        for row in rows:
            if row["errors"] != [] or not isinstance(row["skills"], list):
                raise ValueError
            matches = [
                item
                for item in row["skills"]
                if item.get("pluginId") == PLUGIN_ID
                or item["name"].split(":")[-1] == host.SKILL_NAME
            ]
            if present:
                [item] = matches
                if (
                    item["pluginId"] != PLUGIN_ID
                    or item["scope"] != "user"
                    or item["enabled"] is not True
                    or item["name"] != f"{PLUGIN}:{host.SKILL_NAME}"
                    or item["path"] != f"/work/{CACHE}/{version}/{SKILL}"
                ):
                    raise ValueError
            elif matches:
                raise ValueError
    except (KeyError, AttributeError, TypeError, ValueError) as error:
        raise Blocked("plugin-discovery-mismatch") from error


def check_catalog(command, env, version, *, present):
    deadline = monotonic() + protocol.TIME_LIMIT
    invocation = [*command, "app-server", "--listen", "stdio://", *SETTINGS]
    with protocol.child(invocation, env, writable=True) as process:
        client = host.SkillCatalog(process, deadline)
        client.request(protocol.INITIALIZE)
        client.send(protocol.INITIALIZED)
        result = client.request(
            {
                "id": 2,
                "method": "skills/list",
                "params": {"cwds": list(host.WORKSPACES), "forceReload": True},
            }
        )
        verify_listing(result, version, present)
        process.stdin.close()
        protocol.read_stdout(process, deadline, maximum=client.budget)
        protocol.successful_exit(process, deadline, "plugin-protocol-incomplete")


def configure(command, env, args, expected):
    raw = protocol.command_stdout(
        [*command, *SETTINGS, "plugin", *args, "--json"],
        env,
        monotonic() + protocol.TIME_LIMIT,
        "plugin-command-failed",
    )
    reply = json.loads(raw, object_pairs_hook=protocol.unique_fields)
    if not isinstance(reply, dict) or any(
        reply.get(k) != v for k, v in expected.items()
    ):
        raise Blocked("plugin-command-mismatch")


def toggle(root, *, enabled):
    # Edit only the CLI-created file in this probe's disposable home.
    path = root / "state/config.toml"
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 8192:
        raise Blocked("plugin-config-mismatch")
    config = path.read_text(encoding="utf8")
    parsed = tomllib.loads(config)
    if parsed.get("plugins") != {PLUGIN_ID: {"enabled": not enabled}}:
        raise Blocked("plugin-config-mismatch")
    updated = config.replace(
        f"enabled = {str(not enabled).lower()}", f"enabled = {str(enabled).lower()}"
    )
    parsed["plugins"][PLUGIN_ID]["enabled"] = enabled
    if tomllib.loads(updated) != parsed:
        raise Blocked("plugin-config-mismatch")
    path.write_text(updated, encoding="utf8")


def probe(codex, expected_version, reviewed_digest, *, installed=False):
    if sys.platform != "linux" or not (bwrap := shutil.which("bwrap")):
        raise Blocked("isolation-unavailable")
    if not (executable := shutil.which(codex)):
        raise Blocked("codex-unavailable")
    if not installed:
        sys.path.insert(0, str(ROOT / "src"))
    import mindgarden
    from mindgarden.application.workspace_skill import bundled_skill

    engine = Path(mindgarden.__file__).resolve()
    if installed:
        if engine.is_relative_to(ROOT / "src") or not engine.is_relative_to(
            Path(sys.prefix).resolve()
        ):
            raise Blocked("installed-engine-required")
    elif not engine.is_relative_to(ROOT / "src"):
        raise Blocked("source-engine-required")
    version = mindgarden.__version__
    files, marketplace = compose(version, bundled_skill(), reviewed_digest)
    with TemporaryDirectory(prefix="mindgarden-plugin-") as directory:
        root = Path(directory)
        for name in ("selected", "sibling", "home", "state"):
            (root / name).mkdir(mode=0o700)
        stage(root, files, marketplace)
        command, env = protocol.sandbox_inputs(bwrap, Path(executable).resolve(), root)
        # Persist the test configuration across isolated processes. No real home is mounted.
        env.update(HOME="/work/home", CODEX_HOME="/work/state")
        version_line = protocol.VERSION_LINE.fullmatch(
            protocol.command_stdout(
                [*command, "--version"],
                env,
                monotonic() + protocol.TIME_LIMIT,
                "isolation-unavailable",
            )
        )
        if not version_line or version_line[1].decode("ascii") != expected_version:
            raise Blocked("version-mismatch")
        check_catalog(command, env, version, present=False)
        configure(
            command,
            env,
            ["marketplace", "add", f"/work/{REGISTRY}"],
            {
                "marketplaceName": MARKET,
                "installedRoot": f"/work/{REGISTRY}",
                "alreadyAdded": False,
            },
        )
        configure(
            command,
            env,
            ["add", PLUGIN_ID],
            {
                "pluginId": PLUGIN_ID,
                "version": version,
                "installedPath": f"/work/{CACHE}/{version}",
            },
        )
        verify_cache(root / CACHE / version, files)
        check_catalog(command, env, version, present=True)
        toggle(root, enabled=False)
        check_catalog(command, env, version, present=False)
        toggle(root, enabled=True)
        check_catalog(command, env, version, present=True)
        verify_cache(root / CACHE / version, files)
        configure(command, env, ["remove", PLUGIN_ID], {"pluginId": PLUGIN_ID})
        if (root / CACHE / version).exists():
            raise Blocked("plugin-cache-retained")
        check_catalog(command, env, version, present=False)
        configure(
            command, env, ["marketplace", "remove", MARKET], {"marketplaceName": MARKET}
        )
    return {
        "status": "local-plugin-verified",
        "codex_version": expected_version,
        "plugin_version": version,
        "skill_sha256": reviewed_digest,
        "manifest_sha256": sha256(files[Path("plugin.json")]).hexdigest(),
        "marketplace_sha256": sha256(marketplace).hexdigest(),
        "scope": "user",
        "visible_in_both_workspaces": True,
        "exact_cached_files": True,
        "disabled": True,
        "reenabled": True,
        "removed": True,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--codex", default="codex", help="Trusted standalone Codex CLI executable"
    )
    parser.add_argument("--expected-version", required=True)
    parser.add_argument(
        "--skill-sha256", required=True, help="Digest of the reviewed onboarding skill"
    )
    parser.add_argument("--require-installed", action="store_true")
    args = parser.parse_args()
    try:
        result = probe(
            args.codex,
            args.expected_version,
            args.skill_sha256,
            installed=args.require_installed,
        )
    except Blocked as error:
        result = {"status": "blocked", "reason": str(error)}
    except (OSError, RuntimeError, ValueError, ImportError):
        result = {"status": "blocked", "reason": "local-plugin-probe-failed"}
    result.update(
        account_checked=False, skill_invoked=False, model_calls=0, published=False
    )
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "local-plugin-verified" else 3


if __name__ == "__main__":
    raise SystemExit(main())
