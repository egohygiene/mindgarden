"""Two matched fictional proofing tasks and independently scoped Gardens."""

from mindgarden.adapters.registry_files import control_path, create_control
from mindgarden.application.sessions import bind_session_revisions
from mindgarden.domain.contracts import canonical_json, digest_bytes, read_object
from mindgarden.domain.scope import local_scope
from tests.support_v1 import (
    add_knowledge,
    add_source,
    create_garden,
    reference,
    write_json,
    write_session,
)

NOTE_ID = "proofing-progress"
TASKS = {
    "copy-proof": (
        "Pages one through four are checked.\n"
        "Page five, first caption: original reads Cedar lamp.\n"
        "Page one: Amber clock.\n"
        "Page two: Paper kite.\n"
        "Page three: Copper tray.\n"
        "Page four: Marble bowl.\n",
        "Check the first caption on page five against the original.",
    ),
    "table-proof": (
        "Lines one through four are checked.\n"
        "Line five, first label: original reads Birch table.\n"
        "Line one: Maple shelf.\n"
        "Line two: Linen curtain.\n"
        "Line three: Stone vase.\n"
        "Line four: Canvas basket.\n",
        "Check the first label on line five against the original.",
    ),
}


def fixture_task(workspace, garden, source_text, *, source_id="reviewed-folio"):
    garden_root = workspace / garden
    selected_line = source_text.splitlines(keepends=True)[1]
    source = add_source(garden_root, source_text.encode("utf-8"), record_id=source_id)
    citation = {
        "source": reference(garden, source_id, source["artifact"]["sha256"]),
        "locator": "lines:2-2",
        "content_sha256": digest_bytes(selected_line.encode("utf-8")),
    }
    add_knowledge(
        garden_root,
        NOTE_ID,
        body=source_text.splitlines()[0] + "\n",
        sources=[citation],
    )


def setup(workspace):
    control_path(workspace / "fixture.json")
    workspace.mkdir(mode=0o700)
    bindings_path = workspace / "bindings.json"
    for garden, (source, _) in TASKS.items():
        create_garden(workspace / garden, garden)
        fixture_task(workspace, garden, source)
    create_control(
        bindings_path,
        canonical_json(
            {
                "schema": "mindgarden.local-bindings/v1",
                "gardens": [
                    {
                        "id": garden,
                        "root": str(workspace / garden),
                        "scope": local_scope(),
                    }
                    for garden in TASKS
                ],
                "vaults": [],
                "revoked_sessions": [],
            }
        ),
    )
    for garden in TASKS:
        path = workspace / f"{garden}.session.json"
        session = write_session(
            path, bindings_path, readable_ids=[garden], writable=None
        )
        session["id"] = f"session-{garden}"
        write_json(path, bind_session_revisions(bindings_path, session))
        path.chmod(0o600)
    create_control(
        workspace / "fixture.json", canonical_json({"fixture": "resume-checkpoint/v1"})
    )


def refresh_session(workspace, garden):
    path = workspace / f"{garden}.session.json"
    session = bind_session_revisions(workspace / "bindings.json", read_object(path))
    write_json(path, session)
