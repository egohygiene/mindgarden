"""A last-written public portal receipt; never replace caller-owned content."""

import os
from pathlib import Path
from tempfile import mkstemp

from ..domain.contracts import canonical_json, safe_path
from ..domain.portal import PORTAL_MARKER
from ..domain.validation import ContractError
from .site_files import read_artifact


def check_receipt(parent, manifest, *, required=False):
    path = safe_path(parent, PORTAL_MARKER)
    if not path.exists():
        if required:
            raise ContractError("PORTAL_INCOMPLETE: final ownership receipt is unavailable")
        return False
    if read_artifact(path) != canonical_json(manifest):
        raise ContractError("PORTAL_CONFLICT: preserve the existing portal ownership receipt")
    return True


def create_receipt(parent, manifest, *, verify_inputs):
    if check_receipt(parent, manifest):
        return False
    path = safe_path(parent, PORTAL_MARKER)
    staged = None
    try:
        descriptor, name = mkstemp(prefix=".mindgarden-portal-", dir=parent)
        staged = Path(name)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(canonical_json(manifest))
            stream.flush()
            os.fsync(stream.fileno())
        verify_inputs()
        try:
            os.link(staged, path)
        except FileExistsError:
            check_receipt(parent, manifest, required=True)
            return False
        return True
    except OSError as error:
        raise ContractError("PORTAL_RECEIPT: final receipt creation failed") from error
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
