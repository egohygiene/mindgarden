"""Owner-local SQLite revision checks and atomic operation receipts."""

from __future__ import annotations

from contextlib import closing, contextmanager
import os
from pathlib import Path

try:
    import sqlite3
except ImportError:  # The rest of the CLI also runs on minimal Python builds.
    sqlite3 = None

from .registry_files import control_path, private_parent, verify_control_descriptor
from ..domain.contracts import canonical_json, strict_json
from ..domain.validation import ContractError

APPLICATION_ID = 0x4D475753


def verify_file(path: Path, *, create: bool = False, optional: bool = False) -> bool:
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    if create:
        flags |= os.O_CREAT
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileNotFoundError:
        if optional:
            return False
        raise
    try:
        verify_control_descriptor(descriptor, path)
    finally:
        os.close(descriptor)
    return True


class WorkStateStore:
    def __init__(self, path: Path, garden: str):
        self.path = path
        self.garden = garden

    @contextmanager
    def transaction(self, *, write: bool):
        if sqlite3 is None:
            raise ContractError("WORK_STORE: local work state requires SQLite support")
        try:
            path = control_path(self.path)
            if write:
                private_parent(path)
            if not verify_file(path, create=write, optional=not write):
                yield None
                return
            for suffix in ("-journal", "-wal", "-shm"):
                exists = verify_file(path.with_name(path.name + suffix), optional=True)
                if exists and suffix != "-journal":
                    raise ContractError("WORK_STORE: only local SQLite rollback journals are supported")
            uri = path.as_uri() + ("?mode=rw" if write else "?mode=ro")
            with closing(sqlite3.connect(uri, uri=True, timeout=2)) as db, db:
                db.execute("PRAGMA trusted_schema=OFF")
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db if self._verify_database(db, write) else None
        except sqlite3.Error as error:
            primary_code = getattr(error, "sqlite_errorcode", 0) & 0xFF
            if primary_code in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}:
                raise ContractError("WORK_BUSY: retry the same operation once the local store is available") from error
            raise ContractError("WORK_STORE: the local store could not be verified or recovered") from error
        except OSError as error:
            raise ContractError("WORK_STORE: the owned local store is unavailable") from error

    def _verify_database(self, db: sqlite3.Connection, write: bool) -> bool:
        application_id = db.execute("PRAGMA application_id").fetchone()[0]
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if (application_id == 0 and version == 0
                and db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone() is None):
            if not write:
                return False
            db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            db.execute("PRAGMA user_version = 1")
            db.execute("CREATE TABLE owner (garden TEXT NOT NULL)")
            db.execute("INSERT INTO owner VALUES (?)", (self.garden,))
            db.execute("CREATE TABLE records (kind TEXT, id TEXT, revision INTEGER NOT NULL, "
                       "body BLOB NOT NULL, PRIMARY KEY (kind, id))")
            db.execute("CREATE TABLE receipts (actor TEXT, id TEXT, digest TEXT NOT NULL, "
                       "body BLOB NOT NULL, PRIMARY KEY (actor, id))")
        elif application_id != APPLICATION_ID or version != 1:
            raise ContractError("WORK_STORE: unsupported local work state database")
        if db.execute("SELECT garden FROM owner").fetchall() != [(self.garden,)]:
            raise ContractError("WORK_STORE: this database belongs to a different work scope")
        return True

    @staticmethod
    def read(db: sqlite3.Connection | None, kind: str, identity: str) -> dict | None:
        if db is None:
            return None
        row = db.execute("SELECT revision, body FROM records WHERE kind = ? AND id = ?",
                         (kind, identity)).fetchone()
        return {"revision": row[0], **strict_json(row[1])} if row else None

    @staticmethod
    def replay(db: sqlite3.Connection, actor: str, operation: str, digest: str) -> dict | None:
        row = db.execute("SELECT digest, body FROM receipts WHERE actor = ? AND id = ?",
                         (actor, operation)).fetchone()
        if row and row[0] != digest:
            raise ContractError("WORK_OPERATION_CONFLICT: use a new operation identity for a different intent")
        return strict_json(row[1]) if row else None

    @staticmethod
    def compare_and_swap(db: sqlite3.Connection, *, kind: str, identity: str, expected: int,
                         body: dict, actor: str, operation: str, digest: str, receipt: dict) -> None:
        values = (kind, identity, expected + 1, canonical_json(body))
        if expected == 0:
            change = db.execute("INSERT INTO records VALUES (?, ?, ?, ?) "
                                "ON CONFLICT(kind, id) DO NOTHING", values)
        else:
            change = db.execute("UPDATE records SET revision = ?, body = ? "
                                "WHERE kind = ? AND id = ? AND revision = ?",
                                (values[2], values[3], kind, identity, expected))
        if change.rowcount != 1:
            raise ContractError("WORK_REVISION: read the current revision before preparing a new operation")
        db.execute("INSERT INTO receipts VALUES (?, ?, ?, ?)",
                   (actor, operation, digest, canonical_json(receipt)))
