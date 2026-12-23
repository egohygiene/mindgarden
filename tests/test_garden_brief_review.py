"""Exercise explicit fictional approval without changing the shipped proposal."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.garden_brief_demo import (
    ROOT,
    command,
    entrypoint_ledger,
    expect_revision_denial,
    invoke,
    read_evidence,
    retain_output,
)
from mindgarden.domain.contracts import canonical_json, digest_bytes, strict_json
from mindgarden.interfaces.cli import ExitCode
from mindgarden.interfaces.visit_demo import prepare_demo


class FictionalGardenBriefReviewTests(unittest.TestCase):
    def test_reviewed_test_copy_reappears_with_exact_sources_and_connections(self):
        with (
            TemporaryDirectory() as directory,
            patch(
                "socket.socket", side_effect=AssertionError("Unexpected network use")
            ),
            patch(
                "subprocess.run", side_effect=AssertionError("Unexpected process use")
            ),
        ):
            workspace = Path(directory).resolve()
            bindings, scope = prepare_demo(workspace)
            state = bindings.parent
            garden = state / "garden"
            proposal_path = ROOT / "examples/mock-garden/manual-sweep.curation.json"
            proposal_bytes = proposal_path.read_bytes()
            originals = {
                path: path.read_bytes()
                for parent in (garden, state / "vault")
                for path in parent.rglob("*")
                if path.is_file()
            }
            authorization = ("--local-config", str(bindings), "--scope", str(scope))
            llms = ("llms", "--repository-root", str(garden))
            curation = ("gardenize", "--local-config", str(bindings))
            before = entrypoint_ledger(command(*llms, *authorization))

            proposed_copy = workspace / "fictional-review-proposal.json"
            retain_output(proposed_copy, proposal_bytes)
            proposal = strict_json(proposal_bytes)
            [candidate] = proposal["candidates"]
            output = candidate["output"]
            reference_id = output["id"]
            original_preview = strict_json(
                command(*curation, "--plan", str(proposed_copy))
            )
            self.assertIsNone(
                original_preview["inputs"]["proposal"]["review_authority"]
            )
            self.assertNotIn(
                reference_id, {row["reference"]["id"] for row in before["records"]}
            )

            reviewer = "fictional-test-reviewer"
            proposal["review_authority"] = {"kind": "human", "id": reviewer}
            review = {
                "state": "approved",
                "reviewers": [reviewer],
                "reviewed_at": "2026-11-21T14:00:00Z",
                "rationale": "Synthetic approval for testing only. Preserve both reported dates and their uncertainty.",
            }
            output.update(status="active", review=review)
            for link in output["synapses"]:
                link["review"] = review
            reviewed_copy = workspace / "fictional-approved-test-copy.json"
            retain_output(reviewed_copy, canonical_json(proposal))
            preview_arguments = (*curation, "--plan", str(reviewed_copy))
            preview = command(*preview_arguments)
            self.assertEqual(preview, command(*preview_arguments))
            digest = strict_json(preview)["plan_sha256"]
            self.assertNotEqual(digest, original_preview["plan_sha256"])
            apply = (*curation, "--apply", str(reviewed_copy), "--plan-digest")
            status, stdout, errors = invoke(*apply, original_preview["plan_sha256"])
            self.assertEqual((status, stdout), (ExitCode.CONTRACT, b""), errors)
            self.assertIn("PLAN_STALE", errors)
            self.assertFalse(
                (garden / ".garden" / "knowledge" / f"{reference_id}.json").exists()
            )
            self.assertTrue(strict_json(command(*apply, digest))["applied"])

            expect_revision_denial(("brief", *authorization), workspace)
            expect_revision_denial((*llms, *authorization), workspace)
            renewed = workspace / "fictional-reviewed-scope.json"
            command(
                "scope",
                "--local-config",
                str(bindings),
                "--session-id",
                "fictional-approved-brief-review",
                "--readable-garden",
                proposal["garden"],
                "--allowed-visibility",
                "personal",
                "--expires-at",
                "2099-01-01T00:00:00Z",
                "--output",
                str(renewed),
            )
            authorization = ("--local-config", str(bindings), "--scope", str(renewed))
            brief = command("brief", *authorization).decode()
            after = entrypoint_ledger(command(*llms, *authorization))
            self.assertNotEqual(after["inputs"], before["inputs"])
            [note] = [
                row
                for row in after["records"]
                if row["reference"]["id"] == reference_id
            ]
            canonical_note = strict_json(
                (garden / ".garden" / "knowledge" / f"{reference_id}.json").read_bytes()
            )
            self.assertEqual(note["review"], review)
            self.assertEqual(canonical_note["authors"], [proposal["producer"]])
            self.assertEqual(
                canonical_note["x-curation"]["uncertainty"], output["uncertainty"]
            )
            self.assertEqual(
                canonical_note["x-curation"]["epistemic_state"], "proposed"
            )
            self.assertEqual(
                note["reference"]["revision"],
                "sha256:" + digest_bytes(output["body"].encode()),
            )
            self.assertCountEqual(note["sources"], candidate["sources"])
            for citation in note["sources"]:
                _raw, evidence = read_evidence(authorization, citation)
                self.assertIn(
                    note["reference"],
                    [row["reference"] for row in evidence["authorized_by"]],
                )
            self.assertIn(output["title"], brief)
            self.assertIn(" · approved · ", brief)
            self.assertIn(note["reference"]["revision"], brief)
            self.assertTrue(
                any(
                    all(
                        citation[field] in line
                        for field in ("locator", "content_sha256")
                    )
                    and citation["source"]["revision"] in line
                    for line in brief.splitlines()
                    for citation in note["sources"]
                )
            )

            start = f"{proposal['garden']}/{reference_id}"
            graph = strict_json(
                command(
                    "graph",
                    "--repository-root",
                    str(garden),
                    *authorization,
                    "--start",
                    start,
                    "--max-depth",
                    "1",
                )
            )
            for link in output["synapses"]:
                target = link["target"]
                target_key = f"{target['garden']}/{target['id']}"
                self.assertIn(target, [row["reference"] for row in graph["nodes"]])
                self.assertIn(f"`{start}` → `{target_key}` · `{link['type']}`", brief)
                self.assertTrue(
                    any(
                        edge["source"] == start
                        and edge["target"] == target_key
                        and edge["type"] == link["type"]
                        and edge["review"] == review
                        for edge in graph["edges"]
                    )
                )
            self.assertEqual(proposal_path.read_bytes(), proposal_bytes)
            self.assertEqual(proposed_copy.read_bytes(), proposal_bytes)
            self.assertEqual({path: path.read_bytes() for path in originals}, originals)


if __name__ == "__main__":
    unittest.main()
