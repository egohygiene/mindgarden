"""Private, expiring, create-or-verify compaction proofs; never canonical knowledge."""

from datetime import datetime, timedelta, timezone

from ..adapters.generated_files import (
    MARKER,
    apply_generated,
    complete_generated,
    inventory,
    verify_generated,
)
from ..adapters.registry_files import control_path
from ..domain.contracts import (
    ContractRegistry,
    canonical_json,
    digest_bytes,
    read_object,
)
from ..domain.scope import local_scope
from ..domain.validation import ContractError
from .compaction import compaction_byte_limit, preview_compaction
from .federation import export_destination
from .query import QueryContext


def _require_active_proof(context, created, expires):
    if not created <= context.clock() < expires:
        raise ContractError(
            "COMPACTION_EXPIRED: proof is expired or not yet active; review a new bundle"
        )


def plan_compaction_bundle(
    context, plan, created_at, *, curation=None, source_only=False
):
    context.require("context")
    if plan.get("scope") != local_scope(publication="never-exportable"):
        raise ContractError(
            "COMPACTION_PRIVATE: persisted proofs require a private local ceiling"
        )
    try:
        created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        if created.tzinfo is None:
            raise ValueError()
        created = created.astimezone(timezone.utc)
    except (TypeError, AttributeError, ValueError) as error:
        raise ContractError(
            "COMPACTION_TIME: supply an explicit creation time with offset"
        ) from error
    report = preview_compaction(
        context, plan, curation=curation, source_only=source_only
    )
    expires = min(
        created + timedelta(seconds=plan["retention"]["model_context"]["ttl_seconds"]),
        datetime.fromisoformat(context.session["expires_at"].replace("Z", "+00:00")),
    )
    _require_active_proof(context, created, expires)
    report["retention"]["enforcement"] = "private-bundle-live-authority-and-expiry"
    bundle = {
        "schema": "mindgarden.compaction-bundle/v1",
        "classification": "machine-local-control",
        "publication": "never-exportable",
        "scope": plan["scope"],
        "authority_sha256": context.scope_digest(),
        "source_plan_sha256": report["plan_sha256"],
        "input_mode": "source-grant" if source_only else "reviewed-evidence",
        "created_at": created.isoformat().replace("+00:00", "Z"),
        "expires_at": expires.isoformat().replace("+00:00", "Z"),
        "manifest_sha256": digest_bytes(canonical_json(report["manifest"])),
        "report_sha256": digest_bytes(canonical_json(report)),
    }
    if ContractRegistry().errors(bundle, "compaction-bundle"):
        raise ContractError(
            "COMPACTION_BUNDLE: supported bounded proof metadata required"
        )
    files = {
        "plan.json": canonical_json(plan),
        "report.json": canonical_json(report),
        "manifest.json": canonical_json(report["manifest"]),
        "bundle.json": canonical_json(bundle),
    }
    if curation is not None:
        files["curation.json"] = canonical_json(curation)
    preview = {"bundle": bundle, "report": report, "files": inventory(files)}
    preview["plan_sha256"] = digest_bytes(canonical_json(preview))
    content = canonical_json(preview)
    if len(content) > compaction_byte_limit(context, plan):
        raise ContractError(
            "COMPACTION_BUDGET: the complete proof preview exceeds the authorized byte budget"
        )
    context.ensure_bundle(complete_generated(files, preview["plan_sha256"]))
    context.ensure_output(content)
    _require_active_proof(context, created, expires)
    return preview, files


def run_compaction_bundle(arguments):
    context = QueryContext.load(arguments.local_config, arguments.scope)
    directory = arguments.output_directory.absolute()
    directory = export_destination(context, directory.parent, directory.name)
    control_path(directory / MARKER)

    def current():
        plan = read_object(arguments.input)
        curation = (
            read_object(arguments.curation_plan) if arguments.curation_plan else None
        )
        return plan_compaction_bundle(
            context,
            plan,
            arguments.created_at,
            curation=curation,
            source_only=arguments.source_only,
        )

    preview, files = current()
    created = datetime.fromisoformat(preview["bundle"]["created_at"])
    expires = datetime.fromisoformat(preview["bundle"]["expires_at"])

    def check_live():
        context.check_live()
        _require_active_proof(context, created, expires)

    def verify():
        if current() != (preview, files):
            raise ContractError(
                "COMPACTION_STALE: inputs or authority changed; review a new plan"
            )

    changed = False
    if arguments.check:
        if not directory.is_dir():
            raise ContractError("COMPACTION_MISSING: immutable proof bundle is unavailable")
        verify_generated(
            directory,
            files,
            expected_digest=preview["plan_sha256"],
            check_live=check_live,
            validate_output=context.ensure_bundle,
            verify_inputs=verify,
        )
    elif arguments.apply:
        changed = apply_generated(
            directory,
            files,
            arguments.plan_digest,
            preview["plan_sha256"],
            check_live=check_live,
            validate_output=context.ensure_bundle,
            verify_inputs=verify,
        )
    if arguments.apply or arguments.check:
        result = {
            "status": "created" if changed else "verified-no-op",
            "plan_sha256": preview["plan_sha256"],
            "expires_at": preview["bundle"]["expires_at"],
        }
    else:
        result = preview
    content = canonical_json(result)
    context.ensure_output(content)
    _require_active_proof(context, created, expires)
    print(content.decode(), end="")
    return 0
