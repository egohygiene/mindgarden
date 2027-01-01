"""Portable package and fail-closed checks without starting Codex or using a home."""

import json
import unittest
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import check_codex_plugin as plugin


class CodexPluginTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skill = plugin.host.BUNDLED.read_bytes()
        self.digest = sha256(self.skill).hexdigest()
        self.version = "0.1.0"
        self.files, self.marketplace = plugin.compose(
            self.version, self.skill, self.digest
        )

    def test_only_portable_manifest_and_existing_skill_are_installed(self):
        with self.assertRaisesRegex(plugin.Blocked, "skill-digest-mismatch"):
            plugin.compose(self.version, self.skill + b"\n", self.digest)
        plugin.stage(self.root, self.files, self.marketplace)
        manifest = json.loads(self.files[Path("plugin.json")])
        self.assertEqual(set(manifest), {"$schema", "version", "name", "description"})
        self.assertEqual(manifest["version"], self.version)
        [entry] = json.loads(self.marketplace)["plugins"]
        self.assertEqual(entry["name"], manifest["name"])
        self.assertEqual(
            entry["source"], {"source": "local", "path": "./plugins/mindgarden"}
        )
        self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
        self.assertEqual(
            self.files,
            {
                Path("plugin.json"): self.files[Path("plugin.json")],
                plugin.SKILL: self.skill,
            },
        )
        directory = self.root / plugin.REGISTRY / entry["source"]["path"]
        plugin.verify_cache(directory, self.files)
        with self.assertRaises(FileExistsError):
            plugin.stage(self.root, self.files, self.marketplace)

    def test_cache_rejects_extra_components_modified_skill_and_symlink(self):
        plugin.stage(self.root, self.files, self.marketplace)
        directory = self.root / plugin.BUNDLE
        extra = directory / "mcp.json"
        extra.write_text("{}")
        with self.assertRaisesRegex(plugin.Blocked, "plugin-cache-mismatch"):
            plugin.verify_cache(directory, self.files)
        extra.unlink()
        skill = directory / plugin.SKILL
        skill.write_bytes(self.skill[::-1])
        with self.assertRaisesRegex(plugin.Blocked, "plugin-cache-mismatch"):
            plugin.verify_cache(directory, self.files)
        skill.unlink()
        skill.symlink_to(plugin.host.BUNDLED)
        with self.assertRaisesRegex(plugin.Blocked, "plugin-cache-mismatch"):
            plugin.verify_cache(directory, self.files)

    def test_user_scope_both_workspaces_exact_identity_and_no_remnants(self):
        skill = {
            "pluginId": plugin.PLUGIN_ID,
            "scope": "user",
            "enabled": True,
            "path": f"/work/{plugin.CACHE}/{self.version}/{plugin.SKILL}",
            "name": f"{plugin.PLUGIN}:{plugin.host.SKILL_NAME}",
        }
        result = {
            "data": [
                {"cwd": cwd, "errors": [], "skills": [skill.copy()]}
                for cwd in plugin.host.WORKSPACES
            ]
        }
        plugin.verify_listing(result, self.version, True)
        for field, value in (
            ("scope", "repo"),
            ("pluginId", "other"),
            ("enabled", False),
            ("path", "other"),
            ("name", plugin.host.SKILL_NAME),
        ):
            with self.subTest(field=field):
                changed = deepcopy(result)
                changed["data"][0]["skills"][0][field] = value
                with self.assertRaisesRegex(
                    plugin.Blocked, "plugin-discovery-mismatch"
                ):
                    plugin.verify_listing(changed, self.version, True)
        result["data"][0]["skills"].clear()
        for present in (True, False):
            with self.assertRaisesRegex(plugin.Blocked, "plugin-discovery-mismatch"):
                plugin.verify_listing(result, self.version, present)
        result["data"][1]["skills"].clear()
        plugin.verify_listing(result, self.version, False)

    def test_toggle_round_trip_and_unexpected_configuration_preserved(self):
        path = self.root / "state/config.toml"
        path.parent.mkdir()
        original = f'[plugins."{plugin.PLUGIN_ID}"]\nenabled = true\n'
        path.write_text(original)
        plugin.toggle(self.root, enabled=False)
        self.assertIn("enabled = false", path.read_text())
        plugin.toggle(self.root, enabled=True)
        self.assertEqual(path.read_text(), original)
        unexpected = original + '[plugins."different"]\nenabled = true\n'
        path.write_text(unexpected)
        with self.assertRaisesRegex(plugin.Blocked, "plugin-config-mismatch"):
            plugin.toggle(self.root, enabled=False)
        self.assertEqual(path.read_text(), unexpected)

    def test_unsupported_isolation_never_falls_back_to_live_install(self):
        with (
            patch.object(plugin.shutil, "which", return_value=None),
            patch.object(plugin.protocol, "child") as child,
        ):
            with self.assertRaisesRegex(plugin.Blocked, "isolation-unavailable"):
                plugin.probe("codex", "0.0.0", self.digest)
            child.assert_not_called()
