"""Offline checks for repo-scoped Codex skill catalog evidence."""

from copy import deepcopy
import unittest
from unittest.mock import Mock

from scripts import check_codex_skill_host as host


class CodexSkillHostTests(unittest.TestCase):
    def setUp(self):
        selected, sibling = host.WORKSPACES
        self.row = {
            "name": host.SKILL_NAME,
            "scope": "repo",
            "enabled": True,
            "path": selected + "/" + host.SKILL.as_posix(),
        }
        self.listing = {
            "data": [
                {"cwd": selected, "errors": [], "skills": [self.row]},
                {"cwd": sibling, "errors": [], "skills": []},
            ]
        }

    def test_discovery_requires_scoped_reload_and_exact_installed_location(self):
        catalog = host.SkillCatalog(None, 0)
        catalog.request = Mock(return_value=self.listing)
        catalog.verify(3, installed=True)
        catalog.request.assert_called_once_with(
            {
                "id": 3,
                "method": "skills/list",
                "params": {"cwds": list(host.WORKSPACES), "forceReload": True},
            }
        )
        for field, value in (
            ("scope", "user"),
            ("enabled", False),
            ("path", "/elsewhere/SKILL.md"),
        ):
            with self.subTest(field=field):
                changed = deepcopy(self.listing)
                changed["data"][0]["skills"][0][field] = value
                with self.assertRaisesRegex(
                    host.protocol.ProbeBlocked, "^skill-discovery-mismatch$"
                ):
                    host.verify_listing(changed, installed=True)

    def test_removal_and_sibling_listing_must_exclude_the_skill(self):
        with self.assertRaisesRegex(
            host.protocol.ProbeBlocked, "^skill-discovery-mismatch$"
        ):
            host.verify_listing(self.listing, installed=False)
        self.listing["data"][1]["skills"].append(self.row)
        with self.assertRaisesRegex(
            host.protocol.ProbeBlocked, "^skill-discovery-mismatch$"
        ):
            host.verify_listing(self.listing, installed=True)
        for row in self.listing["data"]:
            row["skills"].clear()
        host.verify_listing(self.listing, installed=False)
