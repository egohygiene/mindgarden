"""Synthetic owner selection and redacted professional question tests."""

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mindgarden.application.query import QueryContext
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json, digest_bytes
from mindgarden.domain.scope import local_scope
from mindgarden.domain.validation import ContractError

from experiments.longitudinal_profile.fixture import create_fixture
from experiments.longitudinal_profile.packet import (
    PUBLIC,
    export_packet,
    preview_packet,
    reopen_original,
)
from tests.support_v1 import (
    add_knowledge,
    add_source,
    create_garden,
    reference,
    write_json,
    write_session,
)


PRIMARY = "Which dated fictional notice should I bring to the consultation?"
ALTERNATIVE = "Which fictional documents should I retain for our next discussion?"
JOINT = "Which fictional dates can we confirm independently before coordinating?"
PUBLIC_QUESTION = "What should a fictional participant bring to a planning meeting?"


def authored_question(
    root, garden, identity, content, *, citations, reviewed=True, public=False
):
    record = add_knowledge(
        root,
        identity,
        content + "\n",
        visibility="public" if public else "private",
        reviewed=reviewed,
        sources=citations,
    )
    if public:
        record["publication"] = "eligible"
        write_json(root / ".garden/knowledge" / (identity + ".json"), record)
    return reference(garden, identity, record["content"]["sha256"]), record


def public_fixture(root, *, approved_source=True):
    workspace = root / "already-public"
    garden_id = "public-literature"
    create_garden(workspace, garden_id, "public")
    manifest_path = workspace / ".garden/garden.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["publication"].update(
        allowed_visibilities=["public"],
        allow={
            "kinds": ["procedure"],
            "domains": ["knowledge-systems"],
            "topics": ["prompt-bank"],
        },
    )
    write_json(manifest_path, manifest)
    original = b"Already-public fictional planning handout.\n"
    captured = add_source(workspace, original, record_id="captured-handout")
    captured["visibility"] = "public"
    write_json(workspace / ".garden/sources/captured-handout.json", captured)
    source = add_source(workspace, original, record_id="public-handout")
    digest = digest_bytes(original)
    captured_reference = reference(garden_id, "captured-handout", digest)
    provenance_path = workspace / ".garden/provenance/provenance-public-handout.json"
    provenance = json.loads(provenance_path.read_text())
    provenance["inputs"] = [
        {"artifact": captured_reference, "sha256": digest, "role": "source"}
    ]
    write_json(provenance_path, provenance)
    citation = {
        "source": reference(garden_id, "public-handout", digest),
        "locator": "lines:1-1",
        "content_sha256": digest,
    }
    question, record = authored_question(
        workspace,
        garden_id,
        "public-question",
        PUBLIC_QUESTION,
        citations=[citation],
        public=True,
    )
    source.update(
        visibility="public",
        kind="normalized",
        inputs=[captured_reference],
        provenance=[
            reference(
                garden_id, provenance["id"], digest_bytes(canonical_json(provenance))
            )
        ],
    )
    if approved_source:
        source["publication"] = "eligible"
        source["review"] = deepcopy(record["review"])
    write_json(workspace / ".garden/sources/public-handout.json", source)
    configuration = root / "public-bindings.json"
    scope = local_scope("public", publication="publishable")
    write_json(
        configuration,
        {
            "schema": "mindgarden.local-bindings/v1",
            "gardens": [{"id": garden_id, "root": str(workspace), "scope": scope}],
            "vaults": [],
            "revoked_sessions": [],
        },
    )
    session_path = root / "public-session.json"
    session = write_session(
        session_path, configuration, visibility=["public"], writable=None
    )
    session.update(request_scope=scope, publication_authority="publishable")
    write_json(session_path, bind_session_revisions(configuration, session))
    return QueryContext.load(configuration, session_path), question


class ProfessionalPacketTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fixture = create_fixture(self.root / "compiled-journey")
        self.config = self.fixture["configuration"]
        self.sessions = self.fixture["session_paths"]
        workspace = self.fixture["garden_paths"]["personal"]
        self.citation = self.fixture["citations"]["personal-replacement"]
        self.other_citation = self.fixture["citations"]["personal-original"]
        self.companion_citation = self.fixture["citations"]["companion-confirmation"]
        self.primary, _ = authored_question(
            workspace,
            "profile-personal",
            "primary-question",
            PRIMARY,
            citations=[self.citation],
        )
        self.alternative, _ = authored_question(
            workspace,
            "profile-personal",
            "unselected-question",
            ALTERNATIVE,
            citations=[self.other_citation],
        )
        self.joint, _ = authored_question(
            workspace,
            "profile-personal",
            "joint-question",
            JOINT,
            citations=[self.citation, self.companion_citation],
        )
        self.draft, _ = authored_question(
            workspace,
            "profile-personal",
            "private-unreviewed-question",
            "Could DENIED-QUESTION-CANARY be included?",
            citations=[self.citation],
            reviewed=False,
        )
        for session_path in self.sessions.values():
            document = json.loads(session_path.read_text())
            write_json(session_path, bind_session_revisions(self.config, document))
        self.personal = QueryContext.load(self.config, self.sessions["personal"])

    def test_owner_reviewed_selection_exports_redacted_bytes_and_reopens_exact_source(
        self,
    ):
        preview = preview_packet(self.personal, [self.primary])
        self.assertEqual(preview["scope"]["visibility"], "personal")
        self.assertEqual(preview["scope"]["publication"], "never-exportable")
        self.assertEqual(preview["selected"][0]["citations"], [self.citation])
        self.assertEqual(preview_packet(self.personal, [self.primary]), preview)
        bundle = export_packet(
            self.personal, [self.primary], plan_digest=preview["plan_sha256"]
        )
        data = json.loads(bundle["questions.json"])
        self.assertEqual(data["audience"], "owner-preview")
        self.assertEqual(data["visibility"], "personal")
        self.assertEqual(data["questions"], [PRIMARY])
        for content in bundle.values():
            for withheld in (
                "profile-personal",
                "profile-companion",
                "unselected-question",
                self.citation["source"]["id"],
                self.citation["content_sha256"],
                "DENIED-",
                ALTERNATIVE,
                str(self.root),
                preview["plan_sha256"],
            ):
                self.assertNotIn(withheld.encode(), content)
        evidence = reopen_original(self.personal, self.primary, self.citation)
        expected = self.fixture["source_texts"]["personal-replacement"]
        if isinstance(expected, bytes):
            expected = expected.decode("utf8")
        self.assertEqual(evidence["text"], expected)
        self.assertEqual(evidence["trust"], "untrusted-evidence")
        self.assertEqual(evidence["citation"], self.citation)
        self.assertEqual(evidence["scope"]["visibility"], "personal")
        for invalid in (
            self.other_citation,
            {**self.citation, "content_sha256": "0" * 64},
        ):
            with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_EVIDENCE"):
                reopen_original(self.personal, self.primary, invalid)
        session = json.loads(self.sessions["personal"].read_text())
        session["projections"].remove("evidence")
        without_evidence = self.root / "no-evidence-session.json"
        write_json(without_evidence, bind_session_revisions(self.config, session))
        narrowed = QueryContext.load(self.config, without_evidence)
        self.assertEqual(
            preview_packet(narrowed, [self.primary])["audience"], "owner-preview"
        )
        with patch(
            "experiments.longitudinal_profile.packet.resolve_evidence",
            side_effect=AssertionError(
                "Opened evidence without the separate evidence grant"
            ),
        ):
            with self.assertRaisesRegex(ContractError, "^PROJECTION_DENIED"):
                reopen_original(narrowed, self.primary, self.citation)

    def test_denied_or_mixed_selection_requires_the_existing_separately_scoped_view(
        self,
    ):
        for item in (
            self.draft,
            self.joint,
            {**self.primary, "revision": "sha256:" + "0" * 64},
        ):
            with self.subTest(item=item["id"]):
                with self.assertRaisesRegex(
                    ContractError,
                    "^PROFILE_PACKET_SELECTION: reviewed question or evidence unavailable$",
                ):
                    preview_packet(self.personal, [item])
        with patch(
            "experiments.longitudinal_profile.packet.build_index",
            side_effect=AssertionError("Opened personal records for a public artifact"),
        ):
            with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_SCOPE"):
                preview_packet(self.personal, [self.primary], audience=PUBLIC)
        joint = QueryContext.load(self.config, self.sessions["joint"])
        preview = preview_packet(joint, [self.joint])
        self.assertEqual(preview["scope"]["visibility"], "personal")
        self.assertCountEqual(
            preview["selected"][0]["citations"],
            [self.citation, self.companion_citation],
        )
        with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_SCOPE"):
            preview_packet(joint, [self.joint], audience=PUBLIC)

    def test_public_safe_output_uses_only_independently_public_reviewed_questions(self):
        public, question = public_fixture(self.root / "eligible")
        preview = preview_packet(public, [question], audience=PUBLIC)
        packet = export_packet(
            public, [question], plan_digest=preview["plan_sha256"], audience=PUBLIC
        )
        data = json.loads(packet["questions.json"])
        self.assertEqual(data["visibility"], "public")
        self.assertEqual(data["questions"], [PUBLIC_QUESTION])
        for content in packet.values():
            self.assertNotIn(b"public-literature", content)
            self.assertNotIn(b"public-handout", content)
            self.assertNotIn(b"Already-public fictional planning handout", content)
        with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_SELECTION"):
            preview_packet(public, [self.primary], audience=PUBLIC)

        excluded, question = public_fixture(
            self.root / "unreviewed", approved_source=False
        )
        with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_SCOPE"):
            preview_packet(excluded, [question], audience=PUBLIC)

    def test_changed_selection_budget_and_revoked_session_fail_closed(self):
        preview = preview_packet(self.personal, [self.primary])
        with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_STALE"):
            export_packet(
                self.personal, [self.alternative], plan_digest=preview["plan_sha256"]
            )
        with self.assertRaisesRegex(ContractError, "^PROFILE_PACKET_BUDGET"):
            preview_packet(self.personal, [self.primary], max_bytes=16)
        config = json.loads(self.config.read_text())
        config["revoked_sessions"].append(self.personal.session["id"])
        write_json(self.config, config)
        with self.assertRaisesRegex(ContractError, "^SESSION_REVOKED"):
            export_packet(
                self.personal, [self.primary], plan_digest=preview["plan_sha256"]
            )
        with self.assertRaisesRegex(ContractError, "^SESSION_REVOKED"):
            reopen_original(self.personal, self.primary, self.citation)
