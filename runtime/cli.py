"""Command-line surface for the independent bootstrap."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
from typing import Mapping

from .version import VERSION


def _claim_test_orchestration_single_flight(
    root: Path, args: argparse.Namespace
) -> tuple[object | None, str | None]:
    """Claim one repository-wide mutating test orchestration owner.

    A full/release profile retains the lock while its supervised stale-group
    child runs.  That exact child inherits the owner token and therefore does
    not deadlock trying to reacquire its parent's lease.  Independent profile
    or run-stale commands must acquire the physical lock themselves.
    """

    import os

    from .test_orchestration_lock import (
        OWNER_ENV,
        SUPERVISED_CHILD_ENV,
        claim_orchestration_lock,
    )

    profile_run = (
        getattr(args, "command", None) == "test-profile"
        and getattr(args, "action", None) == "run"
    )
    group_run = (
        getattr(args, "command", None) == "test-group"
        and getattr(args, "action", None) in {"run", "run-stale"}
    )
    section_run = (
        getattr(args, "command", None) == "test-section"
        and getattr(args, "action", None) == "run"
    )
    processing_mutation = (
        getattr(args, "command", None) == "processing-order"
        and getattr(args, "action", None)
        in {
            "clear-release-identity",
            "apply-release-identity",
            "claim-release-stage",
            "finish-release-stage",
            "reopen",
            "reopen-pre-freeze",
            "register-findings",
            "resolve-findings",
            "close-intake",
            "freeze-repair",
            "begin-repair",
        }
    )
    release_stage_run = getattr(args, "command", None) == "validate" or (
        getattr(args, "command", None) == "release"
        and getattr(args, "release_action", None)
        in {"preflight", "dry-run", "finalize"}
    )
    if (
        not profile_run
        and not group_run
        and not section_run
        and not processing_mutation
        and not release_stage_run
    ):
        return None, None
    supervised_child = (
        group_run
        and getattr(args, "action", None) == "run-stale"
        and bool(os.environ.get(OWNER_ENV))
        and os.environ.get(SUPERVISED_CHILD_ENV) == os.environ.get(OWNER_ENV)
    )
    claimed = claim_orchestration_lock(
        root,
        owner_kind=(
            "profile-orchestration"
            if profile_run
            else "release-stage-orchestration"
            if release_stage_run
            else "section-orchestration"
            if section_run
            else "group-orchestration"
            if group_run
            else "release-campaign-orchestration"
        ),
        allow_inherited_owner=supervised_child,
    )
    if supervised_child:
        # This is a one-generation capability.  Descendant pytest processes
        # must not be able to impersonate the immediate supervised CLI child.
        os.environ.pop(SUPERVISED_CHILD_ENV, None)
    return claimed


def _release_test_orchestration_single_flight(
    lock: object | None, previous_owner: str | None
) -> None:
    from .test_orchestration_lock import release_orchestration_lock

    release_orchestration_lock(lock, previous_owner)  # type: ignore[arg-type]


def _summarize_audit(scope: str, report: Mapping[str, object]) -> dict[str, object]:
    """Return decision-useful audit metadata without hydrating large detail sets."""
    summary: dict[str, object] = {
        "schema_version": "px.audit-summary/1.0",
        "scope": scope,
        "valid": bool(report.get("valid")),
        "release_open": report.get("release_open"),
        "errors": list(report.get("errors", ()))[:100]
        if isinstance(report.get("errors"), list)
        else [],
        "detail_mode": "rerun without --summary for the complete report",
    }
    for key in (
        "category_count",
        "required_audit_item_count",
        "checked_file_count",
        "record_count",
        "artifact_count",
    ):
        value = report.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            summary[key] = value
    for key in (
        "categories",
        "audit_items",
        "files",
        "duplicate_file_groups",
        "duplicate_logic_groups",
        "marker_findings",
        "reachability_records",
    ):
        value = report.get(key)
        if isinstance(value, (list, dict)):
            summary[f"{key}_count"] = len(value)
    hygiene = report.get("audit_hygiene")
    if isinstance(hygiene, Mapping):
        summary["audit_hygiene"] = dict(hygiene)
    return summary


def _prepare_certification_hygiene(root: Path, *, apply: bool) -> dict[str, object]:
    """Remove startup bytecode from the active tree before owned certification."""
    # `python -m runtime.cli` may compile the CLI before profile environment
    # overrides exist. Stop any further writes, then move those startup caches
    # into recoverable PX custody before spawning the no-bytecode child.
    sys.dont_write_bytecode = True
    from scripts.cleanup_python_caches import cleanup

    return cleanup(
        root,
        apply=apply,
        quarantine_root=(
            root
            / ".agentic_engineering_os_px"
            / "quarantine"
            / "disposable-cache"
            / "certification-preflight"
        ),
    )


def _refresh_stale_groups_for_full_profile(
    root: Path, *, timeout_seconds: object = 2700
) -> dict[str, object]:
    """Refresh only stale groups through their owned supervised CLI runner."""
    import os
    from uuid import uuid4

    from .resource_lifecycle import ResourceManager
    from .test_orchestration_lock import OWNER_ENV, SUPERVISED_CHILD_ENV
    from .test_profiles import group_status, resolve_test_groups
    from .test_runner import (
        aggregate_test_disk_consumption_limit,
        run_test_command,
        validate_timeout,
    )

    before = group_status(root)
    stale = [row["group"] for row in before["groups"] if not row["current"]]
    if not stale:
        return {
            "refreshed": False,
            "valid": True,
            "stale_groups": [],
            "failed_groups": [],
            "status": before,
        }
    registered = {
        str(group["group"]): group for group in resolve_test_groups(root)
    }
    missing = [name for name in stale if name not in registered]
    if missing:
        raise ValueError(
            "stale test groups are absent from the registered topology: "
            + ", ".join(missing)
        )
    # Each stale group is refreshed by its own bounded supervised invocation.
    #
    # Separation of identity from execution lifetime (owner authorization,
    # 2026-12-08): one child covering the whole queue made a multi-hour run a single
    # custody window, so a lease, context or authority expiry anywhere in the run
    # discarded every completed group. Group invocations are the natural bounded
    # unit: coverage, ordering and integration semantics are unchanged, each group
    # already has its own registered timeout and evidence, and a failure now
    # preserves every group that already passed. Resumption is inherent - the
    # stale set is recomputed each call, so completed groups are simply no longer
    # stale.
    resource_manager = ResourceManager(
        root / ".agentic_engineering_os_px/resource-lifecycle/ledger.json"
    )
    baseline_records = resource_manager.ledger.load()
    baseline_unresolved_ids = (
        {
            record.resource_id
            for record in baseline_records
            if record.classification == "ephemeral"
            and record.status not in {"reclaimed", "retained"}
        }
        if isinstance(baseline_records, (list, tuple))
        else None
    )
    # One bounded supervised invocation per stale group, in registered order.
    # Each invocation owns its own custody and timeout, so an expired process lease
    # or authority window invalidates only that group. Groups that already passed
    # stay passed and are not stale, so the next call resumes where this one stopped.
    executions: list[dict[str, object]] = []
    for group_name in stale:
        execution = run_test_command(
            [
                sys.executable,
                "-m",
                "runtime.cli",
                "--root",
                str(root),
                "test-group",
                "run",
                group_name,
            ],
            cwd=root,
            environment={
                **os.environ,
                "PYTHONDONTWRITEBYTECODE": "1",
                SUPERVISED_CHILD_ENV: os.environ.get(OWNER_ENV, ""),
            },
            timeout_seconds=validate_timeout(
                registered[group_name]["timeout_seconds"]
            ),
            resource_manager=resource_manager,
            run_id=f"test-profile-group-{group_name}-{uuid4().hex}",
            lane_id=f"profile:group:{group_name}",
            disk_consumption_limit_bytes=aggregate_test_disk_consumption_limit(1),
            manage_process_temp=True,
        )
        executions.append(execution)
        if (
            execution.get("returncode") != 0
            or execution.get("supervision_status") != "exited"
            or execution.get("timed_out") is True
        ):
            break
    failed_group = (
        stale[len(executions) - 1]
        if executions and executions[-1].get("returncode") != 0
        else None
    )
    execution = {
        "valid": failed_group is None,
        "returncode": 0 if failed_group is None else executions[-1].get("returncode"),
        "supervision_status": (
            executions[-1].get("supervision_status") if executions else "exited"
        ),
        "process_tree_terminated": True,
        "timed_out": bool(executions and executions[-1].get("timed_out") is True),
        "failed_group": failed_group,
        "completed_groups": stale[: len(executions) - (1 if failed_group else 0)],
        "invocations": len(executions),
    }
    supervision_contained = (
        execution.get("supervision_status") == "exited"
        and execution.get("process_tree_terminated") is True
        and execution.get("timed_out") is not True
    )
    nested_resource_reconciliation = None
    if execution.get("process_tree_terminated") is True:
        # The contained child owns nested group processes and workspaces. Its
        # process tree is already closed here, so persisted active records can
        # only describe exited children or an unresolved identity. Reconcile
        # them before the release driver evaluates its zero-resource
        # postcondition; ambiguity remains fail-closed in ResourceManager.
        nested_resource_reconciliation = resource_manager.reconcile(apply=True)
        final_records = resource_manager.ledger.load()
        newly_unresolved = None
        if baseline_unresolved_ids is not None and isinstance(final_records, (list, tuple)):
            current_owner_pids = {os.getpid(), os.getppid()}
            release_owner_run_id = os.environ.get("PX_RELEASE_OWNER_RUN_ID", "")
            release_owner_lane_id = os.environ.get("PX_RELEASE_OWNER_LANE_ID", "")
            newly_unresolved = [
                record
                for record in final_records
                if record.resource_id not in baseline_unresolved_ids
                and record.classification == "ephemeral"
                and record.status not in {"reclaimed", "retained"}
                and not (
                    record.resource_type == "process"
                    and record.active
                    and (
                        record.pid in current_owner_pids
                        or (
                            release_owner_run_id
                            and release_owner_lane_id
                            and record.creator == "scripts.run_release_candidate"
                            and record.run_id == release_owner_run_id
                            and record.lane_id == release_owner_lane_id
                        )
                    )
                )
            ]
        nested_resources_valid = (
            not newly_unresolved
            if newly_unresolved is not None
            else nested_resource_reconciliation.get("valid") is True
        )
        if not nested_resources_valid:
            active = (
                sum(record.resource_type == "process" and record.active for record in newly_unresolved)
                if newly_unresolved is not None
                else nested_resource_reconciliation.get("owned_child_processes_active")
            )
            unexplained = (
                len(newly_unresolved)
                if newly_unresolved is not None
                else nested_resource_reconciliation.get("owned_ephemeral_unexplained")
            )
            cleanup_failures = (
                sum(record.status == "cleanup_failed" for record in newly_unresolved)
                if newly_unresolved is not None
                else nested_resource_reconciliation.get("cleanup_failures")
            )
            identities = (
                [
                    {
                        "resource_id": record.resource_id,
                        "resource_type": record.resource_type,
                        "pid": record.pid,
                        "run_id": record.run_id,
                        "lane_id": record.lane_id,
                        "creator": record.creator,
                    }
                    for record in newly_unresolved
                ]
                if newly_unresolved is not None
                else []
            )
            raise ValueError(
                "owned stale test-group resource reconciliation failed: "
                f"active={active} "
                f"unexplained={unexplained} "
                f"cleanup_failures={cleanup_failures} "
                f"resources={json.dumps(identities, sort_keys=True)}"
            )
    if execution.get("valid") is not True and not supervision_contained:
        detail = str(
            execution.get("stderr")
            or execution.get("stdout")
            or "; ".join(str(item) for item in execution.get("errors", ()))
            or execution.get("supervision_status")
            or "invalid supervised execution"
        )[-4000:]
        raise ValueError(f"owned stale test-group refresh failed: {detail}")
    after = group_status(root)
    remaining = [row["group"] for row in after["groups"] if not row.get("fresh")]
    if remaining:
        detail = str(
            execution.get("stderr")
            or execution.get("stdout")
            or "; ".join(str(item) for item in execution.get("errors", ()))
            or execution.get("supervision_status")
            or "no child detail"
        )[-4000:]
        raise ValueError(
            "owned stale test-group refresh left stale receipts: "
            + ", ".join(remaining)
            + f"; child={detail}"
        )
    failed = [
        row["group"]
        for row in after["groups"]
        if row.get("fresh") is True and row.get("passed") is not True
    ]
    return {
        "refreshed": True,
        "valid": not failed,
        "stale_groups": stale,
        "failed_groups": failed,
        "execution": {
            key: execution.get(key)
            for key in (
                "valid",
                "exit_code",
                "timed_out",
                "duration_seconds",
                "process_tree_terminated",
                "resource_id",
                "supervision_receipt",
                "supervision_status",
                "disk_consumption_limit_bytes",
            )
        },
        "requested_timeout_seconds": validate_timeout(timeout_seconds),
        # Each stale group runs under its own registered budget, so the effective
        # allowance is the per-group list rather than one aggregate clock.
        "effective_timeout_seconds": {
            name: validate_timeout(registered[name]["timeout_seconds"])
            for name in stale
        },
        "nested_resource_reconciliation": nested_resource_reconciliation,
        "status": after,
    }


def _require_claimed_full_profile_campaign(root: Path) -> dict[str, object]:
    """Validate the already source-verified claim inside its single-flight child.

    The profile parent verifies source while atomically claiming the release
    stage.  Its immediate ``run-stale`` child inherits the same physical
    orchestration lease, so reclassifying the live lock and resource files here
    would make the child invalidate its own execution environment.
    """
    from .release_campaign import release_campaign_status

    release = release_campaign_status(root, verify_source=False)
    claim = release.get("active_claim")
    if (
        release.get("valid") is not True
        or release.get("state") != "active"
        or not isinstance(claim, dict)
        or claim.get("stage") != "full_profile"
        or release.get("stages", {}).get("full_profile", {}).get("status")
        != "claimed"
        or release.get("stages", {}).get("full_profile", {}).get("claim_id")
        != claim.get("claim_id")
    ):
        raise ValueError(
            "test-group execution requires the one claimed full-profile campaign"
        )
    return release


def _gremlin_command(args: argparse.Namespace, *, backend=None) -> dict[str, object]:
    """Explicit Gremlin host commissioning through the canonical owners.

    ``commission`` creates the local machine-bound identity (Windows Credential
    Manager by default), composes the secret-free audit sink, and writes the
    signed host configuration consumed by ``load_configured_gremlin_runtime``.
    Authority identities are owner-supplied, never generated or defaulted. A
    real independent recovery verifier remains a separate external adapter;
    this command never fabricates one.
    """
    if args.gremlin_action != "commission":
        raise ValueError("unsupported Gremlin command")
    from .gremlin.runtime_identity import _validate_authority_id
    _validate_authority_id(args.nanny_authority_id.strip())
    _validate_authority_id(args.recovery_authority_id.strip())
    if args.nanny_authority_id.strip() == args.recovery_authority_id.strip():
        raise ValueError("recovery authority must be independent from the Nanny")
    from .archive_io import reject_path_links
    from .studio_authority import StudioAuthorityStore
    from .gremlin.commissioning import create_local_runtime_identity
    from .gremlin.host_configuration import CONFIGURATION_RELATIVE

    # Validate the supplied spelling before resolution can erase aliases.
    reject_path_links(args.project)
    root = args.project.resolve(strict=True)
    reject_path_links(root)
    if root == Path(root.anchor):
        raise ValueError("Gremlin commissioning requires a bounded project root")
    config_path = root / CONFIGURATION_RELATIVE
    if config_path.exists():
        raise FileExistsError(
            "commissioned Gremlin host configuration already exists; use explicit rotation"
        )
    from .file_lock import FileLock
    import os
    authority = root / ".agentic_engineering_os_px/studios/authority"
    identity_path = authority / "project-identity.json"
    legacy_key = authority / ".receipt-key"
    for candidate in (identity_path, legacy_key, config_path):
        reject_path_links(candidate)
    if legacy_key.exists():
        raise PermissionError("explicit Studio key migration is required before Gremlin commissioning")
    if identity_path.exists():
        # Refuse before allocation when the existing verification material is missing.
        StudioAuthorityStore.open_existing(root)
    reject_path_links(config_path.parent)
    config_path.parent.mkdir(parents=True, exist_ok=True)
    reject_path_links(config_path.parent)
    with FileLock(config_path.parent / "commission.lock", timeout_seconds=30):
        for candidate in (identity_path, legacy_key, config_path):
            reject_path_links(candidate)
        if config_path.exists():
            raise FileExistsError("Gremlin host configuration appeared during commissioning")
        if legacy_key.exists():
            raise PermissionError("explicit Studio key migration is required before Gremlin commissioning")
        studio = (StudioAuthorityStore.open_existing(root) if identity_path.exists()
                  else StudioAuthorityStore(root))
        store, identity = create_local_runtime_identity(
            root, args.nanny_authority_id.strip(), backend=backend)
        try:
            record = {
                "schema_version": "px.gremlin-host-configuration/1.0",
                "project_root": root.as_posix(),
                "backend_id": identity.backend_id,
                "nanny_authority_id": args.nanny_authority_id.strip(),
                "recovery_authority_id": args.recovery_authority_id.strip(),
                "identity_id": identity.identity_id,
                "identity_generation": identity.generation,
                "signing_key_sha256": identity.signing_key_sha256,
            }
            signed = studio.sign_receipt(record)
            image = json.dumps(signed, sort_keys=True, allow_nan=False, indent=2).encode("utf-8") + b"\n"
            if len(image) > 65536:
                raise ValueError("Gremlin host configuration exceeds bounded size")
            reject_path_links(config_path)
            with config_path.open("xb") as stream:
                stream.write(image)
                stream.flush()
                os.fsync(stream.fileno())
        except BaseException:
            store.revoke(identity)
            raise
        return {
            "schema_version": "px.gremlin-commissioning-result/1.0",
            "project_root": root.as_posix(),
            "backend_id": identity.backend_id,
            "nanny_authority_id": identity.authority_id,
            "recovery_authority_id": args.recovery_authority_id.strip(),
            "identity_id": identity.identity_id,
            "identity_generation": identity.generation,
            "configuration_path": config_path.relative_to(root).as_posix(),
            "recovery_verifier": "external-host-adapter-required",
        }


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        prog="agentic-engineering-os-px",
        description="PACIFY-X package and command-line control plane",
    )
    result.add_argument("--root", type=Path, default=None)
    result.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    commands.add_parser("plan-readiness", help="Inspect dependency readiness without trusting status assertions")
    commands.add_parser("plan-waves", help="Inspect the admitted canonical W0 through W11 wave map")
    commands.add_parser("plan-start", help="Start a fresh planned campaign under explicit owner authority")
    foundation = commands.add_parser("plan-foundation", help="Verify current non-Git W0 criteria without build/install or historical artifacts")
    foundation.add_argument("--reference-root", type=Path, required=True)
    foundation.add_argument("--register-readiness", action="store_true")
    foundation.add_argument("--git-deferral-authority")
    corpus = commands.add_parser("plan-corpus", help="Inventory current reference inputs without inherited historical expectations")
    corpus.add_argument("--reference-root", type=Path, required=True)
    corpus.add_argument("--admit", action="store_true")
    requirements = commands.add_parser("plan-requirements", help="Report or admit current source-to-card requirement assignments")
    requirements.add_argument("--admit", action="store_true")
    requirements.add_argument("--trace", type=Path)
    requirements.add_argument("--candidate-matrix", type=Path)
    requirements.add_argument("--routing", type=Path)
    requirements.add_argument("--trace-sha256")
    requirements.add_argument("--matrix-sha256")
    processing_order = commands.add_parser("processing-order")
    processing_order.add_argument(
        "action",
        choices=(
            "status",
            "check",
            "initialize",
            "begin-repair",
            "release-status",
            "clear-release-identity",
            "apply-release-identity",
            "claim-release-stage",
            "finish-release-stage",
            "reopen",
            "reopen-pre-freeze",
            "register-findings",
            "resolve-findings",
            "close-intake",
            "freeze-repair",
            "succession-status",
            "succession-recover",
        ),
    )
    processing_order.add_argument("--project", type=Path)
    processing_order.add_argument("--finding", action="append", default=[])
    processing_order.add_argument("--resolution", action="append", default=[])
    processing_order.add_argument("--admission-event-id")
    processing_order.add_argument("--authority")
    processing_order.add_argument("--evidence")
    processing_order.add_argument("--campaign-id")
    processing_order.add_argument("--source-freeze-reference", help="JSON exact final {path,sha256} source-freeze reference for current identity apply")
    processing_order.add_argument("--owner-policy", type=Path)
    processing_order.add_argument("--owner-authorization", type=Path)
    processing_order.add_argument("--authorization-signature", type=Path)
    processing_order.add_argument("--source-digest")
    processing_order.add_argument(
        "--release-stage",
        choices=(
            "sections",
            "full_profile",
            "validate",
            "package",
            "install",
            "installed_operational",
            "certify",
        ),
    )
    processing_order.add_argument("--claim-id")
    processing_order.add_argument("--result", choices=("passed", "failed"))
    processing_order.add_argument(
        "--stage",
        choices=(
            "diagnose", "repair", "focused_test", "governed_section",
            "operational_verification", "revision_reconciliation", "full_profile",
            "validate", "package", "install", "installed_operational_test", "certify",
        ),
    )
    doctor = commands.add_parser("doctor")
    doctor.add_argument("--format", choices=("json", "human"), default="json")
    doctor.add_argument("--health", type=Path)
    doctor.add_argument("--health-claims", type=Path)
    doctor.add_argument("--max-age-seconds", type=int, default=300)
    doctor.add_argument(
        "--require",
        choices=("syntax", "operable", "ready", "certification-ready"),
        default="operable",
        help="readiness contract that controls the process exit status",
    )
    doctor.add_argument(
        "--write-receipt",
        nargs="?",
        const=Path(".agentic_engineering_os_px/diagnostics"),
        type=Path,
        metavar="DIR",
        help="retain the diagnostic receipt below the project root (optional DIR)",
    )
    visibility = commands.add_parser("visibility")
    visibility.add_argument("action", choices=("routes", "coverage", "publish"))
    visibility.add_argument("--health", type=Path)
    visibility.add_argument(
        "--evidence-dir", type=Path, default=Path("evidence/punch-cards")
    )
    visibility.add_argument("--max-age-seconds", type=int, default=300)
    visibility.add_argument("--bus-root", type=Path)
    health = commands.add_parser("health")
    health_commands = health.add_subparsers(dest="health_action", required=True)
    health_commands.add_parser("catalog")
    health_assess = health_commands.add_parser("assess")
    health_assess.add_argument("--claims", type=Path, required=True)
    health_assess.add_argument("--at")
    health_assess.add_argument("--extension-projection", action="store_true")
    lifecycle = commands.add_parser("lifecycle")
    lifecycle.add_argument("action", choices=("status", "plan"))
    lifecycle.add_argument("--project", type=Path, required=True)
    resources = commands.add_parser("resources")
    resource_commands = resources.add_subparsers(dest="resources_action", required=True)
    resource_status_parser = resource_commands.add_parser("status")
    resource_status_parser.add_argument(
        "--ledger", type=Path, default=Path(".pacify-x/resource-ledger.json")
    )
    resource_status_parser.add_argument("--storage-path", type=Path)
    resource_reconcile = resource_commands.add_parser("reconcile")
    resource_reconcile.add_argument(
        "--ledger", type=Path, default=Path(".pacify-x/resource-ledger.json")
    )
    resource_reconcile.add_argument("--apply", action="store_true")
    gremlin = commands.add_parser("gremlin")
    gremlin_commands = gremlin.add_subparsers(dest="gremlin_action", required=True)
    gremlin_commission = gremlin_commands.add_parser(
        "commission",
        help="Explicitly commission a local machine-bound Gremlin runtime identity "
        "and write the signed host configuration for the model-group host caller",
    )
    gremlin_commission.add_argument("--project", type=Path, required=True)
    gremlin_commission.add_argument(
        "--nanny-authority-id", required=True,
        help="Explicit owner-supplied Nanny authority identity (never generated here)",
    )
    gremlin_commission.add_argument(
        "--recovery-authority-id", required=True,
        help="Explicit owner-supplied independent recovery authority identity",
    )
    recovery = commands.add_parser("recovery")
    recovery_commands = recovery.add_subparsers(dest="recovery_action", required=True)
    recovery_doctor = recovery_commands.add_parser("doctor")
    recovery_doctor.add_argument("--project", type=Path, default=Path("."))
    recovery_doctor.add_argument("--state", type=Path, action="append", default=[])
    recovery_doctor.add_argument("--wal", type=Path, action="append", default=[])
    recovery_doctor.add_argument("--ledger", type=Path)
    recovery_doctor.add_argument("--apply", action="store_true")
    hardware = commands.add_parser("hardware")
    hardware_commands = hardware.add_subparsers(dest="hardware_action", required=True)
    hardware_report = hardware_commands.add_parser("report")
    hardware_report.add_argument("--no-external-probe", action="store_true")
    hardware_report.add_argument("--no-library-probe", action="store_true")
    hardware_route = hardware_commands.add_parser("route")
    hardware_route.add_argument(
        "--kind",
        choices=(
            "filesystem_io",
            "database",
            "serialization",
            "hashing",
            "compression",
            "sorting",
            "text_analysis",
            "embedding",
            "model_inference",
            "vector_search",
            "dataframe",
            "image_inference",
            "numerical",
        ),
        required=True,
    )
    hardware_route.add_argument("--items", type=int, required=True)
    hardware_route.add_argument("--bytes", type=int, required=True)
    hardware_route.add_argument("--batchable", action="store_true")
    hardware_route.add_argument("--estimated-device-bytes", type=int)
    hardware_route.add_argument("--operation-id", default="cli-workload")
    hardware_route.add_argument(
        "--device", choices=("auto", "cpu", "cuda"), default="auto"
    )
    hardware_route.add_argument("--benchmark", type=Path)
    hardware_route.add_argument("--no-external-probe", action="store_true")
    hardware_route.add_argument("--no-library-probe", action="store_true")
    benchmark = commands.add_parser("benchmark")
    benchmark_commands = benchmark.add_subparsers(
        dest="benchmark_action", required=True
    )
    benchmark_freeze = benchmark_commands.add_parser("freeze")
    benchmark_freeze.add_argument("--profile", type=Path, required=True)
    benchmark_preflight = benchmark_commands.add_parser("preflight")
    benchmark_preflight.add_argument("--profile", type=Path, required=True)
    benchmark_preflight.add_argument("--checks", type=Path, required=True)
    benchmark_compare = benchmark_commands.add_parser("compare")
    benchmark_compare.add_argument("--on-profile", type=Path, required=True)
    benchmark_compare.add_argument("--off-profile", type=Path, required=True)
    placement = commands.add_parser("placement")
    placement_commands = placement.add_subparsers(
        dest="placement_action", required=True
    )
    for placement_operation in ("observe", "decide", "promote", "production", "reuse"):
        placement_parser = placement_commands.add_parser(placement_operation)
        placement_parser.add_argument("--input", type=Path, required=True)
    assurance = commands.add_parser("assurance")
    assurance_commands = assurance.add_subparsers(
        dest="assurance_action", required=True
    )
    assurance_attribute = assurance_commands.add_parser("attribute")
    assurance_attribute.add_argument("--signals", type=Path, required=True)
    assurance_score_parser = assurance_commands.add_parser("score")
    assurance_score_parser.add_argument("--axes", type=Path, required=True)
    assurance_score_parser.add_argument("--minimum-axis", type=float, default=0.70)
    contracts = commands.add_parser("contracts")
    contract_commands = contracts.add_subparsers(dest="contracts_action", required=True)
    contract_commands.add_parser("status")
    contract_validate = contract_commands.add_parser("validate")
    contract_validate.add_argument("--schema", type=Path, required=True)
    contract_validate.add_argument("--instance", type=Path, required=True)
    integrations = commands.add_parser("integrations")
    integrations.add_argument("action", choices=("status", "smoke"))
    graphs = commands.add_parser("graphs")
    graphs.add_argument("action", choices=("status",))
    audit = commands.add_parser("audit")
    audit.add_argument(
        "scope",
        nargs="?",
        choices=("release", "structure", "licensing"),
        default="release",
    )
    audit.add_argument("--strict-external-evidence", action="store_true")
    audit.add_argument("--write-report", action="store_true")
    audit.add_argument(
        "--summary",
        action="store_true",
        help="emit bounded decision metadata instead of the complete audit detail tree",
    )
    audit.add_argument(
        "--apply-hygiene",
        action="store_true",
        help="move proven generated caches into recoverable quarantine before auditing",
    )
    gates = commands.add_parser("gates")
    gate_commands = gates.add_subparsers(dest="gates_action", required=True)
    gate_run = gate_commands.add_parser("run")
    gate_run.add_argument("--gate", action="append", default=[])
    gate_run.add_argument("--receipt-dir", type=Path, required=True)
    gate_run.add_argument("--force", action="store_true")
    gate_status = gate_commands.add_parser("finalize")
    gate_status.add_argument("--receipt-dir", type=Path, required=True)
    process = commands.add_parser("process")
    process_commands = process.add_subparsers(dest="process_action", required=True)
    process_compile = process_commands.add_parser("compile")
    process_compile.add_argument("--record", type=Path, required=True)
    process_compile.add_argument("--project", type=Path, required=True)
    process_compile.add_argument("--apply", action="store_true")
    research = commands.add_parser("research")
    research_commands = research.add_subparsers(dest="research_action", required=True)
    research_validate = research_commands.add_parser("validate")
    research_validate.add_argument(
        "--kind",
        choices=(
            "research-record",
            "operationalization-record",
            "experiment-card",
            "bootstrap-status",
            "skill-manifest",
        ),
        required=True,
    )
    research_validate.add_argument("--record", type=Path, required=True)
    startup = commands.add_parser("startup")
    startup.add_argument("--project", type=Path, required=True)
    tooling = commands.add_parser("tooling")
    tooling_commands = tooling.add_subparsers(dest="tooling_action", required=True)
    tooling_assess = tooling_commands.add_parser("assess")
    tooling_assess.add_argument("--project", type=Path, required=True)
    classify = commands.add_parser("classify")
    classify.add_argument("--task", required=True)
    select = commands.add_parser("select")
    select.add_argument("--goal", required=True)
    select.add_argument("--input", action="append", default=[])
    select.add_argument("--tool", action="append", default=[])
    select.add_argument("--kind", action="append", default=[])
    select.add_argument(
        "--max-risk", choices=("R0", "R1", "R2", "R3", "R4"), default="R4"
    )
    select.add_argument("--max-candidates", type=int, default=3)
    route = commands.add_parser("route")
    route.add_argument("--task", required=True)
    route.add_argument("--project", type=Path)
    route.add_argument("--constraint", action="append", default=[])
    route.add_argument(
        "--max-risk", choices=("R0", "R1", "R2", "R3", "R4"), default="R4"
    )
    working_set = commands.add_parser("working-set")
    working_set.add_argument("--goal", required=True)
    hydrate = commands.add_parser("hydrate")
    hydrate.add_argument("--skill", required=True)
    hydrate.add_argument("--include-references", action="store_true")
    skill_query = commands.add_parser("skill-query")
    skill_query.add_argument("--goal", default="")
    skill_query.add_argument("--skill-id")
    skill_query.add_argument("--domain", action="append", default=[])
    skill_query.add_argument("--grant", action="append", default=[])
    skill_query.add_argument("--limit", type=int, default=3)
    skill_hydrate = commands.add_parser("skill-hydrate")
    skill_hydrate.add_argument("--skill", required=True)
    skill_hydrate.add_argument("--domain", action="append", default=[])
    skill_hydrate.add_argument("--grant", action="append", default=[])
    skill_compare = commands.add_parser("skill-compare")
    skill_compare.add_argument("--skill", required=True)
    skill_backup = commands.add_parser("skill-backup")
    skill_backup.add_argument("--verify", action="store_true")
    skill_backup.add_argument("--restore-source")
    skill_backup.add_argument("--destination", type=Path)
    skill_host_isolation = commands.add_parser("skill-host-isolation")
    skill_host_isolation.add_argument(
        "action", choices=("preview", "apply", "restore-preview", "restore")
    )
    skill_host_isolation.add_argument("--source", type=Path)
    skill_host_isolation.add_argument("--relocation-root", type=Path)
    intake = commands.add_parser("commission")
    intake.add_argument("--mode", choices=("new", "existing"), required=True)
    intake.add_argument("--project", type=Path, required=True)
    intake.add_argument("--questionnaire", type=Path)
    intake.add_argument("--apply", action="store_true")
    inspect = commands.add_parser("intake")
    inspect.add_argument("--project", type=Path, required=True)
    source_intake = commands.add_parser("source-intake")
    source_intake.add_argument(
        "action", choices=("status", "open", "snapshot", "close", "verify")
    )
    source_intake.add_argument("--source", type=Path, required=True)
    source_intake.add_argument("--state-dir", type=Path, required=True)
    source_intake.add_argument("--source-alias", required=True)
    source_intake.add_argument("--actor")
    source_intake.add_argument("--minimum-stability-seconds", type=float, default=30.0)
    project_map = commands.add_parser("project-map")
    project_map_commands = project_map.add_subparsers(
        dest="project_map_action", required=True
    )
    project_map_build = project_map_commands.add_parser("build")
    project_map_build.add_argument("--project", type=Path, required=True)
    project_map_build.add_argument("--output-dir", type=Path)
    project_map_build.add_argument("--max-files", type=int, default=100_000)
    project_map_build.add_argument("--max-depth", type=int, default=96)
    project_map_build.add_argument(
        "--max-bytes", type=int, default=2 * 1024 * 1024 * 1024
    )
    project_map_build.add_argument(
        "--max-text-bytes", type=int, default=2 * 1024 * 1024
    )
    project_map_build.add_argument("--no-incremental", action="store_true")
    project_map_validate = project_map_commands.add_parser("validate")
    project_map_validate.add_argument("--project", type=Path, required=True)
    project_map_validate.add_argument("--fresh", action="store_true")
    project_map_status = project_map_commands.add_parser("status")
    project_map_status.add_argument("--project", type=Path, required=True)
    project_map_query = project_map_commands.add_parser("query")
    project_map_query.add_argument("--project", type=Path, required=True)
    project_map_query.add_argument("--query", required=True)
    project_map_query.add_argument("--top-k", type=int, default=10)
    project_map_query.add_argument("--kind", action="append", default=[])
    project_map_query.add_argument("--language", action="append", default=[])
    project_map_query.add_argument("--path-prefix")
    project_map_query.add_argument("--relation-depth", type=int, default=1)
    project_map_query.add_argument("--max-hydration-files", type=int, default=8)
    project_map_impact = project_map_commands.add_parser("impact")
    project_map_impact.add_argument("--project", type=Path, required=True)
    project_map_impact.add_argument("--target", required=True)
    project_map_impact.add_argument(
        "--direction", choices=("upstream", "downstream", "both"), default="upstream"
    )
    project_map_impact.add_argument("--max-depth", type=int, default=4)
    project_map_impact.add_argument("--max-nodes", type=int, default=500)
    project_map_impact.add_argument("--allow-stale", action="store_true")
    project_map_diff = project_map_commands.add_parser("diff")
    project_map_diff.add_argument("--left", type=Path, required=True)
    project_map_diff.add_argument("--right", type=Path, required=True)
    commands.add_parser("profiles")
    test_profile = commands.add_parser("test-profile")
    test_profile.add_argument("action", choices=("show", "run"))
    test_profile.add_argument("name", choices=("fast", "full", "release"))
    test_section = commands.add_parser("test-section")
    test_section.add_argument("action", choices=("show", "run", "status"))
    test_section.add_argument(
        "name",
        nargs="?",
        help="Registered section name, validated by registry/test_profiles.json",
    )
    test_group = commands.add_parser("test-group")
    test_group.add_argument("action", choices=("show", "run", "status", "run-stale"))
    test_group.add_argument("name", nargs="?")
    test_group.add_argument("--workers", type=int, default=2)
    release = commands.add_parser("release")
    release_commands = release.add_subparsers(dest="release_action", required=True)
    release_verify = release_commands.add_parser("verify")
    release_verify.add_argument("--release")
    release_verify.add_argument("--artifact-dir", type=Path)
    release_finalize = release_commands.add_parser("finalize")
    release_finalize.add_argument("--release", default=VERSION)
    release_finalize.add_argument("--artifact-dir", type=Path)
    release_finalize.add_argument("--wheelhouse", type=Path)
    release_finalize.add_argument("--signing-key", type=Path)
    release_commands.add_parser("manifest")
    release_commands.add_parser("environment")
    release_readiness = release_commands.add_parser("readiness")
    release_readiness.add_argument("--extension-root", type=Path)
    release_readiness.add_argument("--python")
    release_readiness.add_argument("--node")
    release_readiness.add_argument("--npm")
    release_readiness.add_argument("--browser")
    release_readiness.add_argument("--vscode")
    release_preflight = release_commands.add_parser("preflight")
    release_preflight.add_argument("--release", default=VERSION)
    release_preflight.add_argument("--artifact", type=Path)
    release_preflight.add_argument("--deep", action="store_true")
    release_dry_run = release_commands.add_parser("dry-run")
    release_dry_run.add_argument("--release", default=VERSION)
    release_dry_run.add_argument("--artifact", type=Path)
    release_discover = release_commands.add_parser("discover")
    release_discover.add_argument("--release", default=VERSION)
    release_discover.add_argument("--artifact", type=Path)
    release_discover.add_argument("--deep", action="store_true")
    brief = commands.add_parser("brief")
    brief.add_argument("--project", type=Path, required=True)
    brief.add_argument("--questionnaire", type=Path, required=True)
    brief.add_argument("--apply", action="store_true")
    tool_intake = commands.add_parser("tool-intake")
    tool_intake.add_argument("action", choices=("scan", "record"))
    tool_intake.add_argument("--project", type=Path, required=True)
    tool_intake.add_argument("--execute-scanners", action="store_true")
    tools = commands.add_parser("tools")
    tools.add_argument("action", choices=("certify",))
    tool_intake.add_argument("--approve-scanners", action="store_true")
    tool_intake.add_argument("--approve-components", action="store_true")
    tool_intake.add_argument("--allow-license", action="append", default=[])
    tool_intake.add_argument("--apply", action="store_true")
    check = commands.add_parser("project-check")
    check.add_argument("--project", type=Path, required=True)
    check.add_argument("--rebind-framework", action="store_true")
    check.add_argument("--apply", action="store_true")
    specialties = commands.add_parser("specialties")
    specialties.add_argument("--category")
    plan = commands.add_parser("plan")
    plan.add_argument("--goal", required=True)
    plan.add_argument("--input", action="append", default=[])
    plan.add_argument("--effect", action="append", default=["read_local"])
    candidate = commands.add_parser("review-candidate")
    candidate.add_argument("--manifest", type=Path, required=True)
    candidate.add_argument("--evidence", type=Path, required=True)
    candidate_claims = commands.add_parser("evaluate-admission-claims")
    candidate_claims.add_argument("--manifest", type=Path, required=True)
    candidate_claims.add_argument("--evidence", type=Path, required=True)
    authorization = commands.add_parser("authorize")
    authorization.add_argument("--request", type=Path, required=True)
    simulate = commands.add_parser("simulate-authorization")
    simulate.add_argument("--capability", required=True)
    simulate.add_argument("--effect", action="append", default=[])
    simulate.add_argument("--timeout", type=int, default=30)
    simulate.add_argument("--max-tool-calls", type=int, default=0)
    simulate.add_argument("--policy-allowed", action="store_true")
    simulate.add_argument("--approval-id")
    simulate.add_argument("--idempotency-key")
    outcome = commands.add_parser("verify-outcome")
    outcome.add_argument("--request", type=Path, required=True)
    outcome_claims = commands.add_parser("evaluate-outcome-claims")
    outcome_claims.add_argument("--request", type=Path, required=True)
    retry = commands.add_parser("retry-decision")
    retry.add_argument("--failure", type=Path, required=True)
    retry.add_argument("--attempt", type=int, required=True)
    retry.add_argument("--evidence-id", action="append", default=[])
    retry.add_argument("--max-retries", type=int, default=None)
    workspace = commands.add_parser("workspace")
    workspace_commands = workspace.add_subparsers(
        dest="workspace_action", required=True
    )
    workspace_init = workspace_commands.add_parser("init")
    workspace_init.add_argument("--workspace", type=Path, required=True)
    workspace_init.add_argument("--workspace-id")
    workspace_init.add_argument("--apply", action="store_true")
    workspace_discover = workspace_commands.add_parser("discover")
    workspace_discover.add_argument("--workspace", type=Path, required=True)
    workspace_discover.add_argument("--apply", action="store_true")
    workspace_discover.add_argument("--max-files", type=int, default=100_000)
    workspace_create = workspace_commands.add_parser("create-project")
    workspace_create.add_argument("--workspace", type=Path, required=True)
    workspace_create.add_argument("--name", required=True)
    workspace_create.add_argument("--apply", action="store_true")
    workspace_status_parser = workspace_commands.add_parser("status")
    workspace_status_parser.add_argument("--workspace", type=Path, required=True)
    workspace_monitor_parser = workspace_commands.add_parser("monitor")
    workspace_monitor_parser.add_argument("--workspace", type=Path, required=True)
    workspace_rebuild = workspace_commands.add_parser("rebuild")
    workspace_rebuild.add_argument("--workspace", type=Path, required=True)
    workspace_rebuild.add_argument("--apply", action="store_true")
    project = commands.add_parser("project")
    project_commands = project.add_subparsers(dest="project_action", required=True)
    project_activate = project_commands.add_parser("activate")
    project_activate.add_argument("--workspace", type=Path, required=True)
    project_activate.add_argument("--project-id", required=True)
    project_activate.add_argument("--agent-id", default="agent_operator")
    project_activate.add_argument("--session-id", default="session_operator")
    project_activate.add_argument("--context-reset-confirmed", action="store_true")
    project_current = project_commands.add_parser("current")
    project_current.add_argument("--workspace", type=Path, required=True)
    project_current.add_argument("--session-id", default="session_operator")
    project_release = project_commands.add_parser("release")
    project_release.add_argument("--workspace", type=Path, required=True)
    project_release.add_argument("--context-reset-confirmed", action="store_true")
    project_release.add_argument("--session-id", default="session_operator")
    project_list = project_commands.add_parser("list")
    project_list.add_argument("--workspace", type=Path, required=True)
    project_show = project_commands.add_parser("show")
    project_show.add_argument("--workspace", type=Path, required=True)
    project_show.add_argument("--project-id", required=True)
    project_renew = project_commands.add_parser("renew")
    project_renew.add_argument("--workspace", type=Path, required=True)
    project_renew.add_argument("--minutes", type=int, default=60)
    project_renew.add_argument("--session-id", default="session_operator")
    project_transition = project_commands.add_parser("transition")
    project_transition.add_argument("--workspace", type=Path, required=True)
    project_transition.add_argument("--project-id", required=True)
    project_transition.add_argument(
        "--action", choices=("pause", "resume", "archive"), required=True
    )
    project_transition.add_argument("--evidence", action="append", default=[])
    project_transition.add_argument("--apply", action="store_true")
    memory = commands.add_parser("memory")
    memory_commands = memory.add_subparsers(dest="memory_action", required=True)
    memory_ingest = memory_commands.add_parser("ingest")
    memory_ingest.add_argument("--workspace", type=Path, required=True)
    memory_ingest.add_argument("--project-id", required=True)
    memory_ingest.add_argument("--source", type=Path, action="append", required=True)
    memory_ingest.add_argument("--apply", action="store_true")
    memory_ingest.add_argument("--session-id", default="session_operator")
    memory_ingest.add_argument("--actor-id", default="agent_operator")
    memory_capture = memory_commands.add_parser("capture")
    memory_capture.add_argument("--workspace", type=Path, required=True)
    memory_capture.add_argument("--project-id", required=True)
    memory_capture.add_argument("--source", type=Path, required=True)
    memory_capture.add_argument(
        "--source-kind",
        choices=(
            "conversation",
            "tool_result",
            "document",
            "code",
            "workflow",
            "human_review",
            "external_import",
        ),
        required=True,
    )
    memory_capture.add_argument("--apply", action="store_true")
    memory_capture.add_argument("--session-id", default="session_operator")
    memory_capture.add_argument("--actor-id", default="agent_operator")
    memory_transition = memory_commands.add_parser("transition")
    memory_transition.add_argument("--workspace", type=Path, required=True)
    memory_transition.add_argument("--project-id", required=True)
    memory_transition.add_argument("--memory-id", required=True)
    memory_transition.add_argument(
        "--target",
        choices=(
            "validated",
            "certified",
            "trusted",
            "disputed",
            "expired",
            "quarantined",
            "revoked",
            "superseded",
        ),
        required=True,
    )
    memory_transition.add_argument("--evidence", action="append", default=[])
    memory_transition.add_argument("--apply", action="store_true")
    memory_transition.add_argument("--session-id", default="session_operator")
    memory_transition.add_argument("--actor-id", default="agent_operator")
    memory_correct = memory_commands.add_parser("correct")
    memory_correct.add_argument("--workspace", type=Path, required=True)
    memory_correct.add_argument("--project-id", required=True)
    memory_correct.add_argument("--previous-memory-id", required=True)
    memory_correct.add_argument("--memory-id", required=True)
    memory_correct.add_argument("--source", type=Path, required=True)
    memory_correct.add_argument("--title", required=True)
    memory_correct.add_argument("--summary", required=True)
    memory_correct.add_argument(
        "--type",
        dest="memory_type",
        choices=(
            "fact",
            "decision",
            "failure",
            "pattern",
            "preference",
            "skill",
            "architecture",
            "risk",
            "assumption",
            "lesson",
            "relationship",
            "procedure",
            "constraint",
            "instruction",
            "event",
            "negative_knowledge",
            "work_task",
            "skill_candidate",
        ),
        default="fact",
    )
    memory_correct.add_argument("--confidence", type=float, default=0.8)
    memory_correct.add_argument("--apply", action="store_true")
    memory_correct.add_argument("--session-id", default="session_operator")
    memory_correct.add_argument("--actor-id", default="agent_operator")
    memory_search = memory_commands.add_parser("search")
    memory_search.add_argument("--workspace", type=Path, required=True)
    memory_search.add_argument("--project-id", required=True)
    memory_search.add_argument("--query", required=True)
    memory_search.add_argument("--actor-id", default="agent_operator")
    memory_search.add_argument("--limit", type=int, default=5)
    memory_search.add_argument("--session-id", default="session_operator")
    memory_maintain = memory_commands.add_parser("maintain")
    memory_maintain.add_argument("--workspace", type=Path, required=True)
    memory_maintain.add_argument("--project-id", required=True)
    memory_maintain.add_argument("--apply", action="store_true")
    memory_maintain.add_argument("--session-id", default="session_operator")
    memory_maintain.add_argument("--actor-id", default="agent_operator")
    memory_status_parser = memory_commands.add_parser("status")
    memory_status_parser.add_argument("--workspace", type=Path, required=True)
    memory_status_parser.add_argument("--project-id", required=True)
    memory_status_parser.add_argument("--actor-id", default="agent_operator")
    memory_status_parser.add_argument("--session-id", default="session_operator")
    memory_reconcile = memory_commands.add_parser("reconcile")
    memory_reconcile.add_argument("--workspace", type=Path, required=True)
    memory_reconcile.add_argument("--project-id", required=True)
    memory_reconcile.add_argument("--apply", action="store_true")
    memory_reconcile.add_argument("--session-id", default="session_operator")
    memory_reconcile.add_argument("--actor-id", default="agent_operator")
    workflow = commands.add_parser("workflow")
    workflow_commands = workflow.add_subparsers(dest="workflow_action", required=True)
    workflow_commands.add_parser("list")
    workflow_run = workflow_commands.add_parser("run")
    workflow_run.add_argument("--workspace", type=Path, required=True)
    workflow_run.add_argument("--request", type=Path, required=True)
    workflow_run.add_argument("--apply", action="store_true")
    declared = commands.add_parser("declared-suite")
    declared_commands = declared.add_subparsers(dest="declared_action", required=True)
    declared_list = declared_commands.add_parser("list")
    declared_list.add_argument("--kind", choices=("skill", "script", "orchestration"))
    declared_list.add_argument("--owner")
    declared_describe = declared_commands.add_parser("describe")
    declared_describe.add_argument(
        "--kind", choices=("skill", "script", "orchestration"), required=True
    )
    declared_describe.add_argument("--id", required=True)
    declared_plan = declared_commands.add_parser("plan")
    declared_plan.add_argument(
        "--kind", choices=("skill", "script", "orchestration"), required=True
    )
    declared_plan.add_argument("--id", required=True)
    declared_plan.add_argument("--input", type=Path, required=True)
    declared_run = declared_commands.add_parser("run-script")
    declared_run.add_argument("--id", required=True)
    declared_run.add_argument("--input", type=Path, required=True)
    declared_commands.add_parser("validate")
    metacognitive = commands.add_parser("metacognitive")
    metacognitive_commands = metacognitive.add_subparsers(
        dest="metacognitive_action", required=True
    )
    metacognitive_list = metacognitive_commands.add_parser("list")
    metacognitive_list.add_argument("--domain")
    metacognitive_describe = metacognitive_commands.add_parser("describe")
    metacognitive_describe.add_argument("--id", required=True)
    metacognitive_run = metacognitive_commands.add_parser("run")
    metacognitive_run.add_argument("--operation", required=True)
    metacognitive_run.add_argument("--input", type=Path, required=True)
    metacognitive_commands.add_parser("validate")
    scheduling = commands.add_parser("scheduling")
    scheduling_commands = scheduling.add_subparsers(
        dest="scheduling_action", required=True
    )
    scheduling_commands.add_parser("list")
    scheduling_describe = scheduling_commands.add_parser("describe")
    scheduling_describe.add_argument("--id", required=True)
    scheduling_simulate = scheduling_commands.add_parser("simulate")
    scheduling_simulate.add_argument("--input", type=Path, required=True)
    scheduling_commands.add_parser("validate")
    cognitive = commands.add_parser("cognitive")
    cognitive_commands = cognitive.add_subparsers(
        dest="cognitive_action", required=True
    )
    cognitive_commands.add_parser("status")
    cognitive_query = cognitive_commands.add_parser("query")
    cognitive_query.add_argument("--query", required=True)
    cognitive_query.add_argument("--limit", type=int, default=8)
    cognitive_query.add_argument("--selectable-only", action="store_true")
    cognitive_plan = cognitive_commands.add_parser("hydrate-plan")
    cognitive_plan.add_argument("--key", action="append", required=True)
    cognitive_plan.add_argument("--dependency-depth", type=int, default=2)
    cognitive_plan.add_argument("--max-records", type=int, default=16)
    cognitive_run = cognitive_commands.add_parser("run")
    cognitive_run.add_argument("--operation", required=True)
    cognitive_run.add_argument("--input", type=Path, required=True)
    agents = commands.add_parser("agents")
    agent_commands = agents.add_subparsers(dest="agents_action", required=True)
    agent_commands.add_parser("status")
    agent_list = agent_commands.add_parser("list")
    agent_list.add_argument("--division")
    agent_list.add_argument(
        "--lifecycle", choices=("active", "advisory", "reference_only")
    )
    agent_list.add_argument("--limit", type=int, default=25)
    agent_route = agent_commands.add_parser("route")
    agent_route.add_argument("--task", required=True)
    agent_route.add_argument("--constraint", action="append", default=[])
    agent_route.add_argument("--limit", type=int, default=8)
    agent_route.add_argument("--max-reviewers", type=int, default=3)
    agent_hydrate = agent_commands.add_parser("hydrate")
    agent_hydrate.add_argument("--agent-id", action="append", required=True)
    agent_hydrate.add_argument("--project-id", required=True)
    agent_hydrate.add_argument("--max-total-bytes", type=int, default=512_000)
    agent_compile = agent_commands.add_parser("compile")
    agent_compile.add_argument("--task", type=Path, required=True)
    agent_compile.add_argument("--route", type=Path, required=True)
    agent_compile.add_argument("--project-id", required=True)
    agent_compile.add_argument("--skill", action="append", default=[])
    agent_compile.add_argument("--tool", action="append", default=[])
    agent_compile.add_argument("--max-total-bytes", type=int, default=512_000)
    reasoning = commands.add_parser("reasoning")
    reasoning_commands = reasoning.add_subparsers(
        dest="reasoning_action", required=True
    )
    reasoning_frontier = reasoning_commands.add_parser("frontier")
    reasoning_frontier.add_argument("--input", type=Path, required=True)
    reasoning_glossary = reasoning_commands.add_parser("glossary-audit")
    reasoning_glossary.add_argument("--glossary", type=Path, required=True)
    reasoning_glossary.add_argument("--project", type=Path, required=True)
    reasoning_glossary.add_argument("--path", type=Path, action="append", required=True)
    reasoning_depth = reasoning_commands.add_parser("module-depth")
    reasoning_depth.add_argument("--project", type=Path, required=True)
    reasoning_depth.add_argument("--path", type=Path, required=True)
    reasoning_commands.add_parser("validate")
    refinery = commands.add_parser("refinery")
    refinery_commands = refinery.add_subparsers(dest="refinery_action", required=True)
    for action in ("inventory", "admit"):
        refinery_source = refinery_commands.add_parser(action)
        refinery_source.add_argument("--source", type=Path, required=True)
        refinery_source.add_argument("--max-files", type=int, default=100_000)
        refinery_source.add_argument("--max-depth", type=int, default=40)
        refinery_source.add_argument(
            "--max-bytes", type=int, default=4 * 1024 * 1024 * 1024
        )
    refinery_classify = refinery_commands.add_parser("classify")
    refinery_classify.add_argument("--candidates", type=Path, required=True)
    refinery_classify.add_argument("--canonical", type=Path, required=True)
    refinery_plan = refinery_commands.add_parser("plan")
    refinery_plan.add_argument("--novelty", type=Path, required=True)
    refinery_plan.add_argument("--fingerprints", type=Path, required=True)
    refinery_graph = refinery_commands.add_parser("graph-audit")
    refinery_graph.add_argument("--nodes", type=Path, required=True)
    refinery_graph.add_argument("--edges", type=Path, required=True)
    refinery_simulate = refinery_commands.add_parser("simulate")
    refinery_simulate.add_argument("--cases", type=Path, required=True)
    refinery_simulate.add_argument("--rankings", type=Path, required=True)
    refinery_calibrate = refinery_commands.add_parser("calibrate")
    for name in (
        "baseline-train",
        "baseline-holdout",
        "candidate-train",
        "candidate-holdout",
    ):
        refinery_calibrate.add_argument(f"--{name}", type=Path, required=True)
    refinery_calibrate.add_argument("--train-case-id", action="append", required=True)
    refinery_calibrate.add_argument("--holdout-case-id", action="append", required=True)
    refinery_certify = refinery_commands.add_parser("certify")
    refinery_certify.add_argument("--components", type=Path, required=True)
    refinery_stage = refinery_commands.add_parser("stage-approved")
    refinery_stage.add_argument("--project", type=Path, required=True)
    refinery_stage.add_argument("--plan", type=Path, required=True)
    refinery_stage.add_argument("--approval-evidence", action="append", default=[])
    refinery_stage.add_argument("--apply", action="store_true")
    refinery_commands.add_parser("validate")
    services = commands.add_parser("service-capability")
    service_commands = services.add_subparsers(
        dest="service_capability_action", required=True
    )
    service_commands.add_parser("status")
    service_route = service_commands.add_parser("route")
    service_route.add_argument("--query", required=True)
    service_route.add_argument("--limit", type=int, default=6)
    service_hydrate = service_commands.add_parser("hydrate")
    service_hydrate.add_argument("--id", action="append", required=True)
    service_hydrate.add_argument("--max-records", type=int, default=3)
    service_hydrate.add_argument("--max-bytes", type=int, default=65_536)
    service_commands.add_parser("validate")
    service_commands.add_parser("golden-queries")
    external = commands.add_parser("external-capability")
    external_commands = external.add_subparsers(
        dest="external_capability_action", required=True
    )
    external_commands.add_parser("status")
    external_search = external_commands.add_parser("search")
    external_search.add_argument("--query", required=True)
    external_search.add_argument("--kind", action="append", default=[])
    external_search.add_argument("--limit", type=int, default=8)
    external_hydrate = external_commands.add_parser("hydrate")
    external_hydrate.add_argument("--id", action="append", required=True)
    external_hydrate.add_argument("--max-records", type=int, default=3)
    external_hydrate.add_argument("--max-bytes", type=int, default=32_768)
    for action in ("plan-stage", "stage"):
        external_stage = external_commands.add_parser(action)
        external_stage.add_argument("--project", type=Path, required=True)
        external_stage.add_argument("--project-id", required=True)
        external_stage.add_argument("--bundle", action="append", required=True)
        if action == "stage":
            external_stage.add_argument(
                "--approval-evidence", action="append", default=[]
            )
            external_stage.add_argument("--apply", action="store_true")
    external_revoke = external_commands.add_parser("revoke")
    external_revoke.add_argument("--project", type=Path, required=True)
    external_revoke.add_argument("--plan-id", required=True)
    external_revoke.add_argument("--evidence", action="append", default=[])
    external_revoke.add_argument("--apply", action="store_true")
    external_hook = external_commands.add_parser("hook-evaluate")
    external_hook.add_argument("--profile", type=Path, required=True)
    external_hook.add_argument("--event", required=True)
    external_hook.add_argument("--authority", action="append", default=[])
    external_hook.add_argument("--chain", action="append", default=[])
    external_session = external_commands.add_parser("session-normalize")
    external_session.add_argument("--adapter-id", required=True)
    external_session.add_argument("--input", type=Path, required=True)
    external_parity = external_commands.add_parser("session-compare")
    external_parity.add_argument("--left", type=Path, required=True)
    external_parity.add_argument("--right", type=Path, required=True)
    external_route = external_commands.add_parser("route")
    external_route.add_argument("--input", type=Path, required=True)
    external_route.add_argument("--minimum-quality", type=float, required=True)
    external_route.add_argument("--maximum-cost", type=float, required=True)
    external_route.add_argument("--maximum-latency-ms", type=float, required=True)
    external_route.add_argument("--privacy-class", required=True)
    security = commands.add_parser("security-capability")
    security_commands = security.add_subparsers(
        dest="security_capability_action", required=True
    )
    security_commands.add_parser("status")
    security_search = security_commands.add_parser("search")
    security_search.add_argument("--query", required=True)
    security_search.add_argument("--limit", type=int, default=10)
    security_search.add_argument(
        "--include-descriptions",
        action="store_true",
        help="include untrusted external descriptions in output; omitted by default",
    )
    security_authority = security_commands.add_parser("authority")
    security_authority.add_argument(
        "--risk", choices=("R0", "R1", "R2", "R3", "R4"), required=True
    )
    security_authority.add_argument("--engagement", type=Path, required=True)
    security_package = security_commands.add_parser("package")
    security_package.add_argument("--query", required=True)
    security_package.add_argument("--engagement", type=Path, required=True)
    security_package.add_argument("--max-bodies", type=int, default=5)
    security_package.add_argument(
        "--max-risk", choices=("R0", "R1", "R2", "R3", "R4"), default="R4"
    )
    security_hydrate = security_commands.add_parser("hydrate")
    security_hydrate.add_argument("--archive", type=Path, required=True)
    security_hydrate.add_argument("--id", action="append", required=True)
    security_hydrate.add_argument("--max-bodies", type=int, default=5)
    security_hydrate.add_argument("--max-bytes", type=int, default=262_144)
    security_graph = security_commands.add_parser("graph")
    security_graph.add_argument("--skill", action="append", required=True)
    security_graph.add_argument("--depth", type=int, default=2)
    security_graph.add_argument("--max-nodes", type=int, default=250)
    security_graph.add_argument("--max-edges", type=int, default=1000)
    security_finding = security_commands.add_parser("finding-validate")
    security_finding.add_argument("--input", type=Path, required=True)
    security_commands.add_parser("golden-queries")
    security_commands.add_parser("validate")
    clean_room = commands.add_parser("capability-control")
    clean_room_commands = clean_room.add_subparsers(
        dest="capability_control_action", required=True
    )
    clean_room_commands.add_parser("status")
    clean_room_commands.add_parser("validate")
    clean_room_run = clean_room_commands.add_parser("run")
    clean_room_run.add_argument("--operation", required=True)
    clean_room_run.add_argument("--input", type=Path, required=True)
    transcripts = commands.add_parser("transcripts")
    transcript_commands = transcripts.add_subparsers(
        dest="transcripts_action", required=True
    )
    transcript_profile = transcript_commands.add_parser("profile")
    transcript_profile.add_argument("--profile", type=Path)
    transcript_profile.add_argument("--project", type=Path)
    transcript_profile.add_argument("--queue-id")
    transcript_adapter = transcript_commands.add_parser("adapter-plan")
    transcript_adapter.add_argument("--profile", type=Path, required=True)
    transcript_adapter.add_argument("--input", type=Path, required=True)
    transcript_adapter.add_argument("--output", type=Path, required=True)
    transcript_ingest = transcript_commands.add_parser("ingest")
    transcript_ingest.add_argument("--input", type=Path, action="append", required=True)
    transcript_ingest.add_argument("--output-root", type=Path, required=True)
    transcript_ingest.add_argument("--queue-id", required=True)
    transcript_ingest.add_argument("--run-id")
    transcript_ingest.add_argument("--apply", action="store_true")
    transcript_records = transcript_commands.add_parser("records")
    transcript_records.add_argument("--run", type=Path, required=True)
    transcript_records.add_argument("--input", type=Path, required=True)
    transcript_records.add_argument("--apply", action="store_true")
    transcript_validate = transcript_commands.add_parser("validate")
    transcript_validate.add_argument("--run", type=Path, required=True)
    transcript_export = transcript_commands.add_parser("export")
    transcript_export.add_argument("--run", type=Path, required=True)
    transcript_export.add_argument("--conversation-id", action="append", required=True)
    transcript_export.add_argument("--output", type=Path, required=True)
    transcript_export.add_argument("--apply", action="store_true")
    return result


def main(argv: list[str] | None = None) -> int:
    from time import monotonic
    args = parser().parse_args(argv)
    orchestration_lock: object | None = None
    previous_orchestration_owner: str | None = None
    release_stage_claim: dict[str, object] | None = None
    release_stage_finish_deferred = False
    try:
        from .paths import framework_root

        root = args.root or framework_root()
        orchestration_lock, previous_orchestration_owner = (
            _claim_test_orchestration_single_flight(root, args)
        )
        if args.command == "plan-readiness":
            from .plan_registry import readiness_report

            output = readiness_report(root)
        elif args.command == "plan-waves":
            from .plan_registry import wave_report

            output = wave_report(root)
        elif args.command == "plan-start":
            from .plan_registry import begin_plan_campaign

            output = begin_plan_campaign(root)
        elif args.command == "plan-foundation":
            from .plan_registry import foundation_report, register_foundation_readiness

            output = (register_foundation_readiness(root, reference_root=args.reference_root,
                git_deferral_authority=args.git_deferral_authority)
                if args.register_readiness else foundation_report(root, reference_root=args.reference_root))
        elif args.command == "plan-corpus":
            from .plan_registry import admit_current_corpus, inventory_current_corpus

            output = (admit_current_corpus(args.reference_root, root) if args.admit
                      else inventory_current_corpus(args.reference_root))
        elif args.command == "plan-requirements":
            from .plan_registry import admit_current_requirement_trace, requirement_report

            if args.admit:
                if not all([args.trace, args.candidate_matrix, args.routing, args.trace_sha256, args.matrix_sha256]):
                    raise ValueError("requirement admission needs exact trace, candidate matrix, routing and source hashes")
                output = admit_current_requirement_trace(root, trace_path=args.trace,
                    candidate_path=args.candidate_matrix, routing_path=args.routing,
                    trace_sha256=args.trace_sha256, candidate_sha256=args.matrix_sha256)
            else:
                output = requirement_report(root)
        elif args.command == "processing-order":
            from .release_campaign import (
                apply_release_identity,
                claim_release_stage,
                clear_release_identity,
                finish_release_stage,
                release_campaign_status,
            )
            from .test_profiles import (
                begin_repair_phase,
                initialize_project_repair_campaign,
                reopen_invalid_repair_campaign,
                reopen_pre_freeze_repair_campaign,
                register_repair_findings,
                resolve_repair_findings,
                close_repair_intake,
                freeze_repair_campaign,
                repair_campaign_status,
                require_processing_stage,
            )

            processing_root = args.project or root
            if args.action in {"succession-status", "succession-recover"}:
                from .project_revision_succession import SuccessionLedger
                ledger = SuccessionLedger(processing_root)
                if args.action == "succession-status":
                    output = ledger.status()
                else:
                    if not args.admission_event_id:
                        raise ValueError("succession-recover requires --admission-event-id")
                    output = ledger.recover(admission_event_id=args.admission_event_id)
            elif args.action == "initialize":
                if args.project is None:
                    raise ValueError("processing-order initialize requires --project")
                output = initialize_project_repair_campaign(processing_root)
            elif args.action == "begin-repair":
                if args.project is None or not args.admission_event_id:
                    raise ValueError(
                        "processing-order begin-repair requires --project and --admission-event-id"
                    )
                output = begin_repair_phase(
                    processing_root, admission_event_id=args.admission_event_id
                )
            elif args.action == "reopen":
                if args.project is None or not args.admission_event_id or not args.finding:
                    raise ValueError(
                        "processing-order reopen requires --project, --admission-event-id, and --finding"
                    )
                output = reopen_invalid_repair_campaign(
                    processing_root,
                    finding_ids=args.finding,
                    admission_event_id=args.admission_event_id,
                )
            elif args.action == "reopen-pre-freeze":
                if args.project is None or not args.admission_event_id or not args.finding:
                    raise ValueError(
                        "processing-order reopen-pre-freeze requires --project, --admission-event-id, and --finding"
                    )
                output = reopen_pre_freeze_repair_campaign(
                    processing_root,
                    finding_ids=args.finding,
                    admission_event_id=args.admission_event_id,
                )
            elif args.action == "resolve-findings":
                if args.project is None or not args.admission_event_id or not args.resolution:
                    raise ValueError("processing-order resolve-findings requires --project, --admission-event-id, and --resolution FINDING=EVIDENCE")
                resolutions = {}
                for item in args.resolution:
                    finding, separator, evidence = item.partition("=")
                    if not separator or not finding or not evidence or finding in resolutions:
                        raise ValueError("each --resolution must be a unique FINDING=EVIDENCE pair")
                    resolutions[finding] = evidence
                output = resolve_repair_findings(
                    processing_root, evidence_by_finding=resolutions,
                    admission_event_id=args.admission_event_id,
                )
            elif args.action == "register-findings":
                if args.project is None or not args.admission_event_id or not args.finding:
                    raise ValueError(
                        "processing-order register-findings requires --project, --admission-event-id, and --finding"
                    )
                output = register_repair_findings(
                    processing_root,
                    finding_ids=args.finding,
                    admission_event_id=args.admission_event_id,
                )
            elif args.action == "close-intake":
                if args.project is None or not args.admission_event_id or not args.authority:
                    raise ValueError(
                        "processing-order close-intake requires --project, --admission-event-id, and --authority"
                    )
                output = close_repair_intake(
                    processing_root,
                    admission_event_id=args.admission_event_id,
                    closure_authority=args.authority,
                )
            elif args.action == "freeze-repair":
                if args.project is None or not args.admission_event_id or not args.evidence:
                    raise ValueError(
                        "processing-order freeze-repair requires --project, --admission-event-id, and --evidence"
                    )
                output = freeze_repair_campaign(
                    processing_root,
                    admission_event_id=args.admission_event_id,
                    evidence_path=args.evidence,
                )
            elif args.action == "check":
                if not args.stage:
                    raise ValueError("processing-order check requires --stage")
                output = require_processing_stage(processing_root, args.stage)
            elif args.action == "release-status":
                output = release_campaign_status(processing_root, verify_source=True)
            elif args.action == "clear-release-identity":
                if not args.campaign_id:
                    raise ValueError("clear-release-identity requires --campaign-id")
                output = clear_release_identity(
                    processing_root, campaign_id=args.campaign_id
                )
            elif args.action == "apply-release-identity":
                output = apply_release_identity(processing_root, source_freeze_reference=json.loads(args.source_freeze_reference) if args.source_freeze_reference else None)
            elif args.action == "claim-release-stage":
                if not args.release_stage:
                    raise ValueError("claim-release-stage requires --release-stage")
                output = claim_release_stage(processing_root, args.release_stage)
            elif args.action == "finish-release-stage":
                if not args.release_stage or not args.claim_id or not args.result:
                    raise ValueError(
                        "finish-release-stage requires --release-stage, --claim-id, and --result"
                    )
                output = finish_release_stage(
                    processing_root,
                    stage=args.release_stage,
                    claim_id=args.claim_id,
                    passed=args.result == "passed",
                )
            else:
                output = repair_campaign_status(processing_root)
        elif args.command == "validate":
            from .release_campaign import claim_release_stage
            from .test_profiles import require_processing_stage
            from .registry import validate_registry

            from .release_campaign import release_state_relative

            release_state = root / release_state_relative(root)
            # Source certification owns an ordered, one-shot validate stage.
            # An installed wheel has no source campaign pointer and its public
            # ``validate`` command must remain a read-only registry check.
            if release_state.is_file():
                require_processing_stage(root, "validate")
                release_stage_claim = claim_release_stage(root, "validate")
            output = validate_registry(root)
            try:
                from scripts.build_completion_status import build as build_completion_status

                completion = build_completion_status(root)
                operational_state = {
                    "known": True,
                    "operationally_complete": completion.get("operationally_complete") is True,
                    "certified": completion.get("certified") is True,
                    "blocking_reasons": list(completion.get("blocking_reasons", ())),
                }
            except (
                ImportError,
                OSError,
                ValueError,
                PermissionError,
                json.JSONDecodeError,
            ) as error:
                operational_state = {
                    "known": False,
                    "operationally_complete": False,
                    "certified": False,
                    "blocking_reasons": [
                        f"completion projection unavailable: {type(error).__name__}: {error}"
                    ],
                }
            output = {
                **output,
                "validation_scope": "registry structure and declared contracts only",
                "operational_state": operational_state,
                "certification_claim": False,
                "limitations": [
                    "valid=true does not mean the product is operationally complete, release-ready, or certified",
                    "use doctor --require operable/ready/certification-ready for the corresponding host contract",
                ],
            }
        elif args.command == "visibility":
            if args.action == "routes":
                from .operational_visibility import validate_route_registry

                output = validate_route_registry(root)
            elif args.action == "coverage":
                from .operation_coverage import reconcile_operation_coverage

                health = args.health
                if health is not None and not health.is_absolute():
                    health = root / health
                output = reconcile_operation_coverage(
                    root,
                    health_snapshot=health,
                    evidence_dir=args.evidence_dir,
                    max_age_seconds=args.max_age_seconds,
                )
            else:
                from .operational_event_bus import OperationalEventBus

                if args.bus_root is None:
                    raise ValueError("visibility publish requires --bus-root")
                raw = sys.stdin.buffer.read(4 * 1024 * 1024 + 1)
                if len(raw) > 4 * 1024 * 1024:
                    raise ValueError("operation ingress exceeds 4 MiB")
                document = json.loads(raw.decode("utf-8"))
                if (
                    not isinstance(document, dict)
                    or document.get("schema_version") != "px.operation-batch/1.0"
                    or not isinstance(document.get("events"), list)
                    or not all(isinstance(event, dict) for event in document["events"])
                ):
                    raise ValueError("operation ingress batch is invalid")
                bus_root = args.bus_root
                if not bus_root.is_absolute():
                    bus_root = root / bus_root
                bus_root = bus_root.resolve()
                allowed_root = bus_root.parent
                allowed_root.mkdir(parents=True, exist_ok=True)
                receipts = OperationalEventBus(
                    root, bus_root, allowed_root
                ).publish_batch(document["events"], link_current_head=True)
                output = {
                    "valid": True,
                    "schema_version": "px.operation-ingress-result/1.0",
                    "published": len(receipts),
                    "receipts": receipts,
                }
        elif args.command == "health":
            from .health_model import (
                assess_health_report,
                health_catalog,
                project_health_for_extension,
            )

            if args.health_action == "catalog":
                output = health_catalog(root)
            else:
                claims_path = args.claims
                if not claims_path.is_absolute():
                    claims_path = root / claims_path
                document = json.loads(claims_path.read_text(encoding="utf-8"))
                if isinstance(document, dict) and set(document) == {"claims"}:
                    claims = document["claims"]
                else:
                    claims = document
                if not isinstance(claims, list) or not all(
                    isinstance(claim, dict) for claim in claims
                ):
                    raise ValueError("health claims must be an array of objects")
                output = assess_health_report(root, claims, evaluated_at=args.at)
                if args.extension_projection:
                    output = project_health_for_extension(root, output)
        elif args.command == "doctor":
            from .px_doctor import render_doctor_human, run_px_doctor

            health = args.health
            if health is not None and not health.is_absolute():
                health = root / health
            claims = None
            if args.health_claims is not None:
                claims_path = args.health_claims
                if not claims_path.is_absolute():
                    claims_path = root / claims_path
                claims_document = json.loads(claims_path.read_text(encoding="utf-8"))
                claims = (
                    claims_document.get("claims")
                    if isinstance(claims_document, dict)
                    else claims_document
                )
                if not isinstance(claims, list) or not all(
                    isinstance(claim, dict) for claim in claims
                ):
                    raise ValueError("doctor health claims must be an array of objects")
            output = run_px_doctor(
                root,
                health_snapshot=health,
                health_claims=claims,
                max_age_seconds=args.max_age_seconds,
                receipt_dir=args.write_receipt,
            )
            requirements = {
                "syntax": bool(output["valid"]),
                "operable": bool(output["operable"]),
                "ready": bool(output["ready"]),
                "certification-ready": bool(output["certification_ready"]),
            }
            output["requested_contract"] = args.require
            output["contract_satisfied"] = requirements[args.require]
            output["_exit_code"] = 0 if requirements[args.require] else 2
            if args.format == "human":
                output["_human_output"] = render_doctor_human(output)
        elif args.command == "lifecycle":
            from .engineering_lifecycle import lifecycle_status

            status = lifecycle_status(root, args.project)
            if args.action == "status":
                output = status
            else:
                output = {
                    "valid": status["valid"],
                    "complete": status["complete"],
                    "next_stage": status["next_stage"],
                    "next_stage_contract": status["next_stage_contract"],
                    "remaining": [
                        item for item in status["checks"] if not item["complete"]
                    ],
                    "metadata_only": True,
                }
        elif args.command == "resources":
            from .resource_lifecycle import ResourceManager, resource_status

            ledger = args.ledger if args.ledger.is_absolute() else root / args.ledger
            if args.resources_action == "status":
                storage_path = args.storage_path
                if storage_path is not None and not storage_path.is_absolute():
                    storage_path = root / storage_path
                output = resource_status(ledger, storage_path=storage_path)
            else:
                output = ResourceManager(ledger).reconcile(apply=args.apply)
        elif args.command == "gremlin":
            output = _gremlin_command(args)
        elif args.command == "recovery":
            from .recovery import RecoveryConfiguration, RecoveryCoordinator
            from .resource_lifecycle import ResourceManager

            project = (
                args.project if args.project.is_absolute() else root / args.project
            )
            states = tuple(
                path if path.is_absolute() else project / path for path in args.state
            )
            wal_targets = tuple(
                (path if path.is_absolute() else project / path, project)
                for path in args.wal
            )
            resource_reconcilers = ()
            if args.ledger is not None:
                ledger = (
                    args.ledger if args.ledger.is_absolute() else project / args.ledger
                )
                manager = ResourceManager(ledger)
                resource_reconcilers = (lambda apply: manager.reconcile(apply=apply),)
            output = RecoveryCoordinator(
                RecoveryConfiguration(
                    project.resolve(),
                    wal_targets=wal_targets,
                    durable_state_paths=states,
                    resource_reconcilers=resource_reconcilers,
                )
            ).reconcile(apply=args.apply)
        elif args.command == "hardware":
            from .hardware_routing import (
                BenchmarkEvidence,
                WorkloadKind,
                WorkloadProfile,
                discover_hardware,
                hardware_report,
                route_workload,
            )
            from .work_admission import RuntimeWorkPlane

            probe_external = not args.no_external_probe
            probe_libraries = not args.no_library_probe
            def hardware_operation():
                if args.hardware_action == "report":
                    return hardware_report(
                        probe_external=probe_external,
                        probe_libraries=probe_libraries,
                    )
                profile = discover_hardware(
                    probe_external=probe_external,
                    probe_libraries=probe_libraries,
                )
                benchmark = (
                    BenchmarkEvidence(
                        **json.loads(args.benchmark.read_text(encoding="utf-8"))
                    )
                    if args.benchmark
                    else None
                )
                decision = route_workload(
                    WorkloadProfile(
                        kind=WorkloadKind(args.kind),
                        item_count=args.items,
                        total_bytes=args.bytes,
                        batchable=args.batchable,
                        estimated_device_bytes=args.estimated_device_bytes,
                        operation_id=args.operation_id,
                    ),
                    profile,
                    benchmark=benchmark,
                    requested_device=args.device,
                )
                return {
                    "valid": True,
                    "hardware_fingerprint": profile.fingerprint,
                    "routing_decision": asdict(decision),
                    "probe_errors": profile.probe_errors,
                }
            hardware_input = {
                "action": args.hardware_action,
                "external": probe_external,
                "libraries": probe_libraries,
                "kind": getattr(args, "kind", None),
                "items": getattr(args, "items", None),
                "bytes": getattr(args, "bytes", None),
                "device": getattr(args, "device", None),
                "benchmark_sha256": hashlib.sha256(args.benchmark.read_bytes()).hexdigest()
                if getattr(args, "benchmark", None)
                else None,
            }
            hardware_work = RuntimeWorkPlane(root).execute(
                f"hardware.cli.{args.hardware_action}",
                hardware_operation,
                reason="explicit hardware CLI request",
                input_fingerprint=hardware_input,
                domains=("hardware", "runtime"),
                lane="light",
                cache_seconds=60 if args.hardware_action == "report" else 0,
                timeout_seconds=10,
            )
            output = {**hardware_work["result"], "work_admission": hardware_work["admission"]}
        elif args.command == "benchmark":
            from .benchmark_operations import (
                evaluate_preflight,
                freeze_execution_profile,
                matched_control_comparison,
                verify_frozen_profile,
            )

            if args.benchmark_action == "freeze":
                profile = json.loads(args.profile.read_text(encoding="utf-8"))
                frozen = freeze_execution_profile(profile)
                valid, reasons = verify_frozen_profile(frozen)
                output = {"valid": valid, "profile": frozen, "errors": reasons}
            elif args.benchmark_action == "preflight":
                profile = json.loads(args.profile.read_text(encoding="utf-8"))
                checks = json.loads(args.checks.read_text(encoding="utf-8"))
                decision = evaluate_preflight(profile, checks)
                output = {"valid": decision.scoreable, **asdict(decision)}
            else:
                on_profile = json.loads(args.on_profile.read_text(encoding="utf-8"))
                off_profile = json.loads(args.off_profile.read_text(encoding="utf-8"))
                output = matched_control_comparison(on_profile, off_profile)
        elif args.command == "placement":
            from .execution_placement import (
                decide_observed_placement,
                decide_placement,
                observe_workload,
                observed_promotion_gate,
                production_promotion_gate,
                promotion_gate,
                publish_placement_artifact,
                reusable_pattern_gate,
            )

            payload = json.loads(args.input.read_text(encoding="utf-8"))
            if args.placement_action == "observe":
                output = observe_workload(**payload)
            elif args.placement_action == "decide":
                output = (
                    decide_observed_placement(**payload)
                    if "observation" in payload
                    else decide_placement(**payload)
                )
                if "observation" not in payload:
                    output["integration_status"] = "unobserved-advisory-only"
            elif args.placement_action == "promote":
                decision = payload.pop("decision")
                output = (
                    observed_promotion_gate(decision, **payload)
                    if decision.get("observed_workload") is True
                    else promotion_gate(decision, **payload)
                )
            elif args.placement_action == "production":
                tier3 = payload.pop("tier3")
                output = production_promotion_gate(tier3, **payload)
            else:
                tier4 = payload.pop("tier4")
                output = reusable_pattern_gate(tier4, **payload)
            output["artifact"] = publish_placement_artifact(root, output)
        elif args.command == "assurance":
            from .behavioral_assurance import (
                FailureSignals,
                assurance_score,
                attribute_failure,
            )

            if args.assurance_action == "attribute":
                signals = json.loads(args.signals.read_text(encoding="utf-8"))
                output = {
                    "valid": True,
                    **attribute_failure(FailureSignals(**signals)),
                }
            else:
                axes = json.loads(args.axes.read_text(encoding="utf-8"))
                result = assurance_score(axes, minimum_axis=args.minimum_axis)
                output = {"valid": result["admissible"], **result}
        elif args.command == "contracts":
            from .contracts import validate_contract_corpus, validate_instance

            if args.contracts_action == "status":
                output = validate_contract_corpus(root)
            else:
                schema = (
                    args.schema if args.schema.is_absolute() else root / args.schema
                )
                instance = json.loads(args.instance.read_text(encoding="utf-8"))
                validate_instance(instance, schema)
                output = {
                    "valid": True,
                    "schema": schema.resolve().as_posix(),
                    "instance": args.instance.resolve().as_posix(),
                }
        elif args.command == "integrations":
            from .integration_registry import validate_integrations

            output = validate_integrations(root, smoke=args.action == "smoke")
        elif args.command == "graphs":
            from .graph_registry import validate_graph_artifacts

            output = validate_graph_artifacts(root)
        elif args.command == "audit":
            audit_hygiene = _prepare_certification_hygiene(
                root, apply=args.apply_hygiene
            )
            if args.scope == "structure":
                from .structural_integrity import audit_structural_integrity

                output = audit_structural_integrity(root)
            elif args.scope == "licensing":
                from .licensing import validate_licensing, write_licensing_report

                output = (
                    write_licensing_report(root)
                    if args.write_report
                    else validate_licensing(root)
                )
            else:
                from .release_audit import audit_framework

                output = audit_framework(
                    root, require_external_manifests=args.strict_external_evidence
                )
            output["audit_hygiene"] = audit_hygiene
            if args.summary:
                output = _summarize_audit(args.scope, output)
        elif args.command == "gates":
            from .gate_runner import finalize_gates, run_gates

            if args.gates_action == "run":
                output = run_gates(
                    root, args.receipt_dir, args.gate or None, force=args.force
                )
            else:
                output = finalize_gates(root, args.receipt_dir)
        elif args.command == "process":
            from .process_memory import record_process_candidate

            record = json.loads(args.record.read_text(encoding="utf-8"))
            output = record_process_candidate(
                root, args.project, record, apply=args.apply
            )
        elif args.command == "research":
            from .research_assimilation import validate_research_candidate

            record = json.loads(args.record.read_text(encoding="utf-8"))
            output = validate_research_candidate(root, args.kind, record)
        elif args.command == "startup":
            from .startup import bounded_startup

            snapshot = bounded_startup(root, args.project)
            output = {
                "valid": True,
                "capability_metadata_count": len(snapshot.capabilities),
                "policy_summary_count": len(snapshot.policy_summaries),
                "tools": dict(snapshot.tools),
                "models": list(snapshot.models),
                "project_profile": snapshot.project_profile,
                "skill_catalog_metadata_count": len(snapshot.skill_catalog_metadata),
                "hydrated_skill_bodies": list(snapshot.hydrated_skill_bodies),
                "tooling_assessment": {
                    "schema_version": "1.0",
                    "valid": True,
                    "deferred": True,
                    "reason": "project inventory is excluded from bounded startup",
                    "command": "python -m runtime.cli tooling assess --project <path>",
                    "read_only": True,
                    "executed_changes": False,
                },
            }
        elif args.command == "tooling":
            from .tool_recommendations import assess_project_tooling

            output = assess_project_tooling(root, args.project)
        elif args.command == "classify":
            from .classifier import classify_task

            output = {"valid": True, **asdict(classify_task(args.task))}
        elif args.command == "select":
            from .registry import skill_navigation_index
            from .skill_navigator import navigate

            selected = navigate(
                args.goal,
                skill_navigation_index(root),
                {name: True for name in args.input},
                max_candidates=args.max_candidates,
                constraints={"max_risk": args.max_risk, "available_tools": args.tool}
                if args.tool
                else {"max_risk": args.max_risk},
                include_kinds=args.kind,
            )
            output = {
                "valid": True,
                "examined": selected.examined,
                "truncated": selected.truncated,
                "reason": selected.reason,
                "index_revision": selected.index_revision,
                "candidates": [asdict(item) for item in selected.candidates],
                "excluded": [
                    {"capability_id": capability_id, "reason": reason}
                    for capability_id, reason in selected.excluded
                ],
            }
        elif args.command == "working-set":
            from .registry import skill_navigation_index
            from .skill_navigator import select_working_set

            selected = select_working_set(args.goal, skill_navigation_index(root))
            output = {"valid": bool(selected.capability_ids), **asdict(selected)}
        elif args.command == "route":
            from .capability_routing import as_jsonable, route_task
            from .registry import skill_discovery_sources, skill_navigation_index

            canonical = {
                item.capability_id: item for item in skill_navigation_index(root)
            }
            routed = route_task(
                args.task,
                skill_discovery_sources(root),
                project=args.project,
                constraints=args.constraint,
                max_risk=args.max_risk,
                canonical_records=canonical,
            )
            output = {"valid": routed.package.complete, **as_jsonable(routed)}
        elif args.command == "hydrate":
            from .lazy_loader import LazySkillLoader

            loader = LazySkillLoader.from_catalog(root)
            selected = loader.hydrate(
                args.skill, include_references=args.include_references
            )
            output = {
                "valid": True,
                "skill": selected.capability_id,
                "body": selected.body,
                "references": [
                    {"path": path, "content": content}
                    for path, content in selected.references
                ],
                "bytes_loaded": selected.bytes_loaded,
                "active_ids": list(loader.active_ids),
                "release": "process_exit_releases_hydrated_context",
            }
        elif args.command == "skill-query":
            from .native_skills import query_skills

            output = {
                "valid": True,
                **query_skills(
                    root,
                    args.goal,
                    skill_id=args.skill_id,
                    domains=args.domain or ("px-standard",),
                    grants=args.grant,
                    limit=args.limit,
                ),
            }
        elif args.command == "skill-hydrate":
            from .native_skills import hydrate_skill

            output = {
                "valid": True,
                **hydrate_skill(
                    root,
                    args.skill,
                    domains=args.domain or ("px-standard",),
                    grants=args.grant,
                ),
            }
        elif args.command == "skill-compare":
            from .native_skills import compare_skill

            output = {"valid": True, **compare_skill(root, args.skill)}
        elif args.command == "skill-backup":
            from .native_skills import restore_backup, verify_backup

            snapshot = root / ".px" / "preserved-skills" / "initial"
            if args.restore_source:
                if args.destination is None:
                    raise ValueError("--destination is required with --restore-source")
                output = {
                    "valid": True,
                    **restore_backup(snapshot, args.restore_source, args.destination),
                }
            else:
                output = verify_backup(snapshot)
        elif args.command == "skill-host-isolation":
            from .global_skill_isolation import (
                isolate_global_skills,
                restore_global_skills,
            )

            if args.action in {"restore-preview", "restore"}:
                output = restore_global_skills(
                    root, apply=args.action == "restore"
                )
            else:
                output = isolate_global_skills(
                    root,
                    source=args.source,
                    relocation_root=args.relocation_root,
                    apply=args.action == "apply",
                )
        elif args.command == "commission":
            from .commissioning import commission

            result = commission(
                args.project,
                args.mode,
                apply=args.apply,
                source_root=root,
                questionnaire=args.questionnaire,
            )
            output = result
        elif args.command == "intake":
            from .intake import inspect_existing_project

            output = {"valid": True, **inspect_existing_project(args.project)}
        elif args.command == "source-intake":
            from .intake_lifecycle import (
                close_intake,
                intake_status,
                open_intake,
                record_snapshot,
                require_closed_stable,
            )

            if args.action == "status":
                output = {"valid": True, **intake_status(args.state_dir)}
            elif args.action == "open":
                event = open_intake(
                    args.state_dir,
                    source_alias=args.source_alias,
                    opened_by=args.actor or "",
                )
                output = {
                    "valid": True,
                    "event": event["event"],
                    "sequence": event["sequence"],
                    "status": "open",
                }
            elif args.action == "snapshot":
                event = record_snapshot(
                    args.source, args.state_dir, source_alias=args.source_alias
                )
                snapshot = event["snapshot"]
                output = {
                    "valid": True,
                    "event": "snapshot",
                    "sequence": event["sequence"],
                    **{
                        key: snapshot[key]
                        for key in ("file_count", "byte_count", "tree_sha256")
                    },
                }
            elif args.action == "close":
                event = close_intake(
                    args.source,
                    args.state_dir,
                    source_alias=args.source_alias,
                    approved_by=args.actor or "",
                    minimum_stability_seconds=args.minimum_stability_seconds,
                )
                snapshot = event["accepted_snapshot"]
                output = {
                    "valid": True,
                    "event": "close",
                    "sequence": event["sequence"],
                    "status": "closed",
                    **{
                        key: snapshot[key]
                        for key in ("file_count", "byte_count", "tree_sha256")
                    },
                }
            else:
                snapshot = require_closed_stable(
                    args.source, args.state_dir, source_alias=args.source_alias
                )
                output = {
                    "valid": True,
                    "status": "closed_stable",
                    **{
                        key: snapshot[key]
                        for key in ("file_count", "byte_count", "tree_sha256")
                    },
                }
        elif args.command == "project-map":
            from .project_intelligence import (
                build_project_map,
                diff_project_maps,
                project_map_status,
                validate_project_map,
            )
            from .project_map_retrieval import query_project_map

            if args.project_map_action == "build":
                output = build_project_map(
                    args.project,
                    output_dir=args.output_dir,
                    max_files=args.max_files,
                    max_depth=args.max_depth,
                    max_bytes=args.max_bytes,
                    max_text_bytes=args.max_text_bytes,
                    incremental=not args.no_incremental,
                )
            elif args.project_map_action == "validate":
                output = validate_project_map(args.project, check_freshness=args.fresh)
            elif args.project_map_action == "status":
                output = project_map_status(args.project)
            elif args.project_map_action == "query":
                output = query_project_map(
                    args.project,
                    args.query,
                    top_k=args.top_k,
                    kinds=args.kind,
                    languages=args.language,
                    path_prefix=args.path_prefix,
                    relation_depth=args.relation_depth,
                    max_hydration_files=args.max_hydration_files,
                )
            elif args.project_map_action == "impact":
                from .project_impact import analyze_project_impact

                output = analyze_project_impact(
                    args.project,
                    args.target,
                    direction=args.direction,
                    max_depth=args.max_depth,
                    max_nodes=args.max_nodes,
                    require_fresh=not args.allow_stale,
                )
            else:
                output = diff_project_maps(args.left, args.right)
        elif args.command == "profiles":
            from .profiles import validate_profile_set

            output = validate_profile_set(root / "bootstrap" / "profiles")
        elif args.command == "test-section":
            from .test_profiles import resolve_test_section, section_status

            if args.action == "status":
                output = section_status(root)
            else:
                if not args.name:
                    raise ValueError("test section name is required for show or run")
                section_started = monotonic() if args.action == "run" else None
                output = resolve_test_section(root, args.name)
                if args.action == "run":
                    from .section_scheduler import run_section
                    output = run_section(root, output, args.name, section_started)
        elif args.command == "test-profile":
            from uuid import uuid4

            from .resource_lifecycle import ResourceManager
            from .test_profiles import resolve_test_profile
            from .test_runner import run_test_command

            output = resolve_test_profile(root, args.name)
            if args.action == "run":
                import os

                if args.name in {"full", "release"}:
                    from .release_campaign import claim_release_stage
                    from .test_profiles import require_processing_stage
                    from .test_profiles import (
                        cross_group_certification,
                        group_status,
                        section_status,
                    )

                    require_processing_stage(root, "full_profile")
                    release_stage_claim = claim_release_stage(root, "full_profile")
                    gate = section_status(root)
                    if not gate["valid"]:
                        stale = [
                            row["section"]
                            for row in gate["sections"]
                            if not row["current"]
                        ]
                        raise ValueError(
                            "whole certification requires current section receipts: "
                            + ", ".join(stale)
                        )
                    groups = group_status(root)
                    if not groups["valid"]:
                        group_refresh = _refresh_stale_groups_for_full_profile(
                            root, timeout_seconds=output["timeout_seconds"]
                        )
                        groups = group_refresh["status"]
                        output["group_refresh"] = group_refresh
                    coexistence = cross_group_certification(root)
                    output["certification_mode"] = (
                        "current_group_receipts_plus_cross_group"
                    )
                    output["group_status"] = groups
                    output["command"] = coexistence["command"]
                    output["timeout_seconds"] = coexistence["timeout_seconds"]
                    output["environment"].update(coexistence["environment"])

                    output["certification_hygiene"] = _prepare_certification_hygiene(
                        root, apply=True
                    )

                environment = dict(os.environ)
                environment.update(output["environment"])
                run_id = f"test-profile-{args.name}-{uuid4().hex}"
                resource_manager = ResourceManager(
                    root
                    / ".agentic_engineering_os_px"
                    / "resource-lifecycle"
                    / "ledger.json"
                )
                execution = run_test_command(
                    output["command"],
                    cwd=root,
                    environment=environment,
                    timeout_seconds=output["timeout_seconds"],
                    resource_manager=resource_manager,
                    run_id=run_id,
                    lane_id=args.name,
                    manage_process_temp=True,
                )
                output = {
                    **output,
                    **execution,
                    "profile_budget_seconds": output["timeout_seconds"],
                }
                if args.name in {"full", "release"}:
                    failed_groups = list(
                        output.get("group_refresh", {}).get("failed_groups", [])
                    )
                    if failed_groups:
                        output["valid"] = False
                        output.setdefault("errors", []).append(
                            "complete stale-group failure denominator: "
                            + ", ".join(failed_groups)
                        )
        elif args.command == "test-group":
            from concurrent.futures import ThreadPoolExecutor, as_completed
            from uuid import uuid4
            import os

            from .resource_lifecycle import ResourceManager
            from .test_profiles import (
                group_receipt,
                group_status,
                resolve_test_group,
                resolve_test_groups,
                write_group_receipt,
            )
            from .test_runner import run_test_command

            if args.workers < 1 or args.workers > 3:
                raise ValueError("test-group workers must be between 1 and 3")
            if args.action == "status":
                output = group_status(root)
            elif args.action == "show":
                if not args.name:
                    output = {
                        "schema_version": "px.test-groups/1.0",
                        "groups": resolve_test_groups(root),
                    }
                else:
                    output = resolve_test_group(root, args.name)
            else:
                from .test_profiles import MANAGED_PROJECT_MARKER

                if (root / MANAGED_PROJECT_MARKER).is_file():
                    _require_claimed_full_profile_campaign(root)
                if args.action == "run":
                    if not args.name:
                        raise ValueError("test group name is required for run")
                    selected = [resolve_test_group(root, args.name)]
                else:
                    current = {
                        row["group"]: row for row in group_status(root)["groups"]
                    }
                    selected = [
                        group
                        for group in resolve_test_groups(root)
                        if current[group["group"]]["current"] is not True
                    ]

                certification_hygiene = None
                if any(group["group"] == "release-audit" for group in selected):
                    certification_hygiene = _prepare_certification_hygiene(
                        root, apply=True
                    )

                manager = ResourceManager(
                    root / ".agentic_engineering_os_px/resource-lifecycle/ledger.json"
                )

                def execute_group(group):
                    if group.get("index_current") is not True:
                        raise ValueError(
                            f"test group index is stale for {group['group']}; run python scripts/build_test_group_index.py --admission-event-id <current-admission-event-id>"
                        )
                    environment = dict(os.environ)
                    environment.update(group["environment"])
                    execution = run_test_command(
                        group["command"],
                        cwd=root,
                        environment=environment,
                        timeout_seconds=group["timeout_seconds"],
                        resource_manager=manager,
                        run_id=f"test-group-{group['group']}-{uuid4().hex}",
                        lane_id=f"group:{group['group']}",
                        disk_consumption_limit_bytes=int(
                            group["disk_consumption_limit_bytes"]
                        ),
                        manage_process_temp=True,
                    )
                    receipt = group_receipt(group, execution)
                    path = write_group_receipt(root, receipt)
                    return {
                        **group,
                        **execution,
                        "group_receipt": receipt,
                        "receipt_path": path.as_posix(),
                    }

                def refresh_completion_projection() -> dict[str, object]:
                    # The completion projection summarizes gate receipts.  Refresh it
                    # immediately before the group that verifies it, after all earlier
                    # serial receipts are settled, and once more after that group's own
                    # receipt is published.  This avoids a self-referential stale
                    # snapshot without weakening the equality assertion.
                    from scripts.build_completion_status import write

                    projection = write(root)
                    return {
                        "path": "registry/completion_status.json",
                        "complete": bool(projection.get("complete")),
                        "certified": bool(projection.get("certified")),
                        "blocking_reason_count": len(
                            projection.get("blocking_reasons", ())
                        ),
                    }

                safe = [group for group in selected if group["parallel_safe"]]
                serial = [group for group in selected if not group["parallel_safe"]]
                results = []
                if safe:
                    with ThreadPoolExecutor(
                        max_workers=min(args.workers, len(safe)),
                        thread_name_prefix="px-test-group",
                    ) as pool:
                        futures = {
                            pool.submit(execute_group, group): group["group"]
                            for group in safe
                        }
                        for future in as_completed(futures):
                            results.append(future.result())
                completion_projection_refreshes = []
                for group in serial:
                    if "tests/test_completion_status.py" in group["members"]:
                        completion_projection_refreshes.append(
                            {
                                "phase": "before-derived-integrity",
                                **refresh_completion_projection(),
                            }
                        )
                    results.append(execute_group(group))
                if any(
                    "tests/test_completion_status.py" in group["members"]
                    for group in selected
                ):
                    completion_projection_refreshes.append(
                        {
                            "phase": "after-derived-integrity-receipt",
                            **refresh_completion_projection(),
                        }
                    )
                results.sort(key=lambda item: item["group"])
                output = {
                    "schema_version": "px.test-group-run/1.0",
                    "valid": all(item["valid"] for item in results),
                    "workers": args.workers,
                    "selected_count": len(selected),
                    "parallel_count": len(safe),
                    "serial_count": len(serial),
                    "results": results,
                    "status": group_status(root),
                    "completion_projection_refreshes": completion_projection_refreshes,
                }
                if certification_hygiene is not None:
                    output["certification_hygiene"] = certification_hygiene
        elif args.command == "release":
            from .release_artifacts import classify_tree
            from .release_certification import (
                finalize_release,
                verify_release_certificate,
            )
            from .release_environment import validate_release_environment

            if args.release_action == "verify":
                output = verify_release_certificate(
                    root, release=args.release, artifact_dir=args.artifact_dir
                )
            elif args.release_action == "manifest":
                output = classify_tree(root)
            elif args.release_action == "environment":
                output = validate_release_environment(root)
            elif args.release_action == "readiness":
                from .certification_readiness import assess_certification_readiness

                output = assess_certification_readiness(
                    root,
                    args.extension_root,
                    python=args.python,
                    node=args.node,
                    npm=args.npm,
                    browser=args.browser,
                    vscode=args.vscode,
                )
            elif args.release_action in {"preflight", "dry-run", "discover"}:
                from .release_preflight import (
                    run_discovery,
                    run_dry_run,
                    run_preflight,
                )

                if args.release_action == "preflight":
                    from .release_campaign import claim_release_stage
                    from .test_profiles import require_processing_stage

                    # Installed equivalence is a certification prerequisite, so
                    # authoritative preflight cannot consume package before the
                    # later install and installed-operational stages.  Claim the
                    # one certify attempt here and retain a successful claim for
                    # crash-resumable finalization below.
                    require_processing_stage(root, "certify")
                    release_stage_claim = claim_release_stage(root, "certify")
                if args.release_action == "preflight":
                    output = run_preflight(
                        root,
                        release=args.release,
                        artifact=args.artifact,
                        deep=args.deep,
                    )
                    release_stage_finish_deferred = output.get("valid") is True
                elif args.release_action == "dry-run":
                    output = run_dry_run(
                        root, release=args.release, artifact=args.artifact
                    )
                else:
                    output = run_discovery(
                        root, release=args.release, artifact=args.artifact
                    )
            else:
                from .release_campaign import (
                    claim_release_stage,
                    release_campaign_status,
                )
                from .test_profiles import require_processing_stage

                require_processing_stage(root, "certify")
                release_status = release_campaign_status(root, verify_source=True)
                active_claim = release_status.get("active_claim")
                if (
                    isinstance(active_claim, dict)
                    and active_claim.get("stage") == "certify"
                    and active_claim.get("claim_id")
                    == release_status.get("stages", {})
                    .get("certify", {})
                    .get("claim_id")
                ):
                    release_stage_claim = active_claim
                else:
                    release_stage_claim = claim_release_stage(root, "certify")
                output = finalize_release(
                    root,
                    args.release,
                    artifact_dir=args.artifact_dir,
                    wheelhouse=args.wheelhouse,
                    signing_key=args.signing_key,
                )
        elif args.command == "brief":
            from .commissioning import apply_project_brief

            output = apply_project_brief(
                args.project, args.questionnaire, source_root=root, apply=args.apply
            )
        elif args.command == "tool-intake":
            from .tool_intake import record_tool_intake

            output = record_tool_intake(
                args.project,
                root,
                apply=args.apply if args.action == "record" else False,
                execute_scanners=args.execute_scanners,
                scanner_approval=args.approve_scanners,
                component_approval=args.approve_components,
                allowed_licenses=args.allow_license,
            )
        elif args.command == "project-check":
            from .commissioning import project_check, rebind_commissioning_framework

            if args.rebind_framework:
                output = rebind_commissioning_framework(
                    args.project, source_root=root, apply=args.apply
                )
            elif args.apply:
                output = {
                    "valid": False,
                    "errors": ["--apply requires --rebind-framework"],
                }
            else:
                output = project_check(args.project, source_root=root)
        elif args.command == "specialties":
            from .registry import load_json

            specialty_map = load_json(root / "registry" / "specialty_map.json")
            categories = specialty_map["categories"]
            if args.category:
                categories = [
                    item for item in categories if item["id"] == args.category
                ]
            output = {
                "valid": bool(categories),
                **{
                    key: specialty_map[key]
                    for key in (
                        "loading_rule",
                        "candidate_count",
                        "active_candidate_count",
                        "deferred_candidate_count",
                        "framework_only_active",
                    )
                },
                "categories": categories,
            }
            if not categories:
                output["errors"] = [f"unknown specialty category: {args.category}"]
        elif args.command == "plan":
            from .registry import skill_navigation_index
            from .skill_navigator import navigate

            selected = navigate(
                args.goal,
                skill_navigation_index(root),
                {name: True for name in args.input},
            )
            output = {
                "valid": bool(selected.candidates),
                "goal": args.goal,
                "declared_effects": sorted(set(args.effect)),
                "candidate_bundle": [asdict(item) for item in selected.candidates],
                "activation_limit": 1,
                "unload_plan": "release the selected handler and task context after its checkpointed step",
                "errors": [] if selected.candidates else [selected.reason],
            }
        elif args.command == "review-candidate":
            from .admission_controller import review_authoritative
            from .exit_codes import decision_exit_code
            from .trusted_evidence import load_evidence_request_file as load_json

            decision = review_authoritative(
                root, load_json(args.manifest), load_json(args.evidence)
            )
            output = {
                "valid": decision.accepted,
                **asdict(decision),
                "_exit_code": decision_exit_code(decision.disposition),
            }
        elif args.command == "evaluate-admission-claims":
            from .admission_controller import (
                evaluate_claims as evaluate_admission_claims,
            )
            from .registry import load_json

            decision = evaluate_admission_claims(
                load_json(args.manifest), load_json(args.evidence)
            )
            output = {"valid": True, **asdict(decision)}
        elif args.command == "authorize":
            from .execution_contract import authorize_with_policy_evidence
            from .registry import load_json

            active = load_json(root / "registry" / "capability_map.json")[
                "active_capabilities"
            ]
            request = load_json(args.request)
            item = next(
                (
                    record
                    for record in active
                    if record["id"] == request.get("capability_id")
                ),
                None,
            )
            if item is None:
                output = {
                    "valid": False,
                    "approved": False,
                    "authoritative": False,
                    "errors": ["capability is not active"],
                }
            else:
                manifest = load_json(root / item["contract"])
                output = authorize_with_policy_evidence(root, manifest, request)
                output["valid"] = output["approved"]
        elif args.command == "simulate-authorization":
            from .execution_contract import (
                ExecutionRequest,
                PolicyDecision,
                simulate_authorization,
            )
            from .registry import load_json

            active = load_json(root / "registry" / "capability_map.json")[
                "active_capabilities"
            ]
            item = next(
                (record for record in active if record["id"] == args.capability), None
            )
            if item is None:
                output = {
                    "valid": False,
                    "approved": False,
                    "authoritative": False,
                    "errors": ["capability is not active"],
                }
            else:
                manifest = load_json(root / item["contract"])
                effects = tuple(args.effect or ["read_local"])
                output = simulate_authorization(
                    ExecutionRequest(
                        args.capability,
                        effects,
                        args.timeout,
                        args.max_tool_calls,
                        args.idempotency_key,
                    ),
                    PolicyDecision(
                        args.policy_allowed,
                        effects if args.policy_allowed else (),
                        args.approval_id,
                    ),
                    manifest,
                )
                output["valid"] = True
        elif args.command == "verify-outcome":
            from .exit_codes import decision_exit_code
            from .outcome_verifier import verify_authoritative
            from .trusted_evidence import load_evidence_request_file as load_json

            request = load_json(args.request)
            output = verify_authoritative(root, request)
            output["valid"] = output["verified"]
            output["_exit_code"] = decision_exit_code(output["decision"])
        elif args.command == "evaluate-outcome-claims":
            from .outcome_verifier import evaluate_claims as evaluate_outcome_claims
            from .registry import load_json

            request = load_json(args.request)
            decision = evaluate_outcome_claims(
                request.get("postconditions", {}),
                request.get("evidence", []),
                policy_allowed=request.get("policy_allowed") is True,
                executor_claimed_complete=request.get("executor_claimed_complete")
                is True,
            )
            output = {"valid": True, **asdict(decision)}
        elif args.command == "retry-decision":
            from .config import load_startup_config
            from .lifecycle import FailureRecord, decide_retry
            from .registry import load_json

            data = load_json(args.failure)
            previous = FailureRecord(
                data["task_id"],
                data.get("capability_id"),
                data["fingerprint"],
                int(data["attempt"]),
                tuple(data.get("evidence_ids", ())),
                data["message"],
            )
            config = load_startup_config(root / "bootstrap" / "startup.toml")
            decision = decide_retry(
                previous,
                candidate_attempt=args.attempt,
                evidence_ids=args.evidence_id,
                max_retries=config.lifecycle.max_retries
                if args.max_retries is None
                else args.max_retries,
                require_new_evidence=config.lifecycle.retry_requires_new_evidence,
            )
            output = {"valid": decision.allowed, **asdict(decision)}
        elif args.command == "workspace":
            from .workspace_manager import (
                create_project,
                discover_projects,
                initialize_workspace,
                rebuild_workspace_projections,
                workspace_monitor,
                workspace_status,
            )

            if args.workspace_action == "init":
                output = initialize_workspace(
                    args.workspace, workspace_id=args.workspace_id, apply=args.apply
                )
            elif args.workspace_action == "discover":
                output = discover_projects(
                    args.workspace,
                    source_root=root,
                    apply=args.apply,
                    max_files=args.max_files,
                )
            elif args.workspace_action == "create-project":
                output = create_project(
                    args.workspace, args.name, source_root=root, apply=args.apply
                )
            elif args.workspace_action == "rebuild":
                output = rebuild_workspace_projections(args.workspace, apply=args.apply)
            elif args.workspace_action == "monitor":
                output = workspace_monitor(args.workspace, source_root=root)
            else:
                output = workspace_status(args.workspace, source_root=root)
        elif args.command == "project":
            from .workspace_manager import (
                activate_project,
                current_project,
                list_projects,
                release_project,
                renew_project,
                show_project,
                transition_project,
            )

            if args.project_action == "activate":
                output = activate_project(
                    args.workspace,
                    args.project_id,
                    agent_id=args.agent_id,
                    session_id=args.session_id,
                    context_reset_confirmed=args.context_reset_confirmed,
                )
            elif args.project_action == "release":
                output = release_project(
                    args.workspace,
                    session_id=args.session_id,
                    context_reset_confirmed=args.context_reset_confirmed,
                )
            elif args.project_action == "list":
                output = list_projects(args.workspace)
            elif args.project_action == "show":
                output = show_project(args.workspace, args.project_id)
            elif args.project_action == "renew":
                output = renew_project(
                    args.workspace, session_id=args.session_id, minutes=args.minutes
                )
            elif args.project_action == "transition":
                output = transition_project(
                    args.workspace,
                    args.project_id,
                    args.action,
                    args.evidence,
                    apply=args.apply,
                )
            else:
                output = current_project(args.workspace, session_id=args.session_id)
        elif args.command == "memory":
            from .workspace_manager import (
                correct_memory,
                capture_memory_source,
                ingest_memory,
                maintain_memory,
                memory_status,
                reconcile_memory,
                search_memory,
                transition_memory,
            )

            if args.memory_action == "capture":
                output = capture_memory_source(
                    args.workspace,
                    args.project_id,
                    args.source,
                    source_kind=args.source_kind,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            elif args.memory_action == "ingest":
                output = ingest_memory(
                    args.workspace,
                    args.project_id,
                    args.source,
                    source_root=root,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            elif args.memory_action == "transition":
                output = transition_memory(
                    args.workspace,
                    args.project_id,
                    args.memory_id,
                    args.target,
                    args.evidence,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            elif args.memory_action == "correct":
                output = correct_memory(
                    args.workspace,
                    args.project_id,
                    args.previous_memory_id,
                    args.memory_id,
                    args.source,
                    title=args.title,
                    summary=args.summary,
                    memory_type=args.memory_type,
                    confidence=args.confidence,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            elif args.memory_action == "search":
                output = search_memory(
                    args.workspace,
                    args.project_id,
                    args.query,
                    actor_id=args.actor_id,
                    session_id=args.session_id,
                    limit=args.limit,
                )
            elif args.memory_action == "maintain":
                output = maintain_memory(
                    args.workspace,
                    args.project_id,
                    source_root=root,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            elif args.memory_action == "reconcile":
                output = reconcile_memory(
                    args.workspace,
                    args.project_id,
                    session_id=args.session_id,
                    actor_id=args.actor_id,
                    apply=args.apply,
                )
            else:
                output = memory_status(
                    args.workspace,
                    args.project_id,
                    actor_id=args.actor_id,
                    session_id=args.session_id,
                )
        elif args.command == "workflow":
            from .workspace_manager import list_workflows, run_workflow_request

            if args.workflow_action == "list":
                output = list_workflows(root)
            else:
                output = run_workflow_request(
                    args.workspace, args.request, source_root=root, apply=args.apply
                )
        elif args.command == "tools":
            from .exact_tool_certification import certify_exact_tools
            from .python_surface_certification import certify_python_surfaces

            output = certify_exact_tools(root)
            output["python_surfaces"] = certify_python_surfaces(root, output)
            output["errors"] = [
                *output.get("errors", []),
                *output["python_surfaces"].get("errors", []),
            ]
            output["valid"] = output["valid"] and output["python_surfaces"]["valid"]
        elif args.command == "declared-suite":
            from .registry import load_json
            from .declared_suite import (
                describe_outcome,
                list_outcomes,
                plan_outcome,
                run_script_outcome,
                validate_declared_suite,
            )

            if args.declared_action == "list":
                output = list_outcomes(root, kind=args.kind, owner=args.owner)
            elif args.declared_action == "describe":
                output = describe_outcome(root, args.kind, args.id)
            elif args.declared_action == "plan":
                output = plan_outcome(root, args.kind, args.id, load_json(args.input))
            elif args.declared_action == "run-script":
                output = run_script_outcome(root, args.id, load_json(args.input))
            else:
                output = validate_declared_suite(root)
        elif args.command == "metacognitive":
            from .registry import load_json
            from .metacognitive_evolution.facade import (
                describe_capability,
                list_capabilities,
                run_operation,
                validate_layer,
            )

            if args.metacognitive_action == "list":
                output = list_capabilities(root, domain=args.domain)
            elif args.metacognitive_action == "describe":
                output = describe_capability(root, args.id)
            elif args.metacognitive_action == "run":
                output = run_operation(args.operation, load_json(args.input))
            else:
                output = validate_layer(root)
        elif args.command == "scheduling":
            from .registry import load_json
            from .capability_scheduler import (
                describe_scheduling_capability,
                list_scheduling_capabilities,
                simulate_schedule,
                validate_scheduling_layer,
            )

            if args.scheduling_action == "list":
                output = list_scheduling_capabilities(root)
            elif args.scheduling_action == "describe":
                output = describe_scheduling_capability(root, args.id)
            elif args.scheduling_action == "simulate":
                output = simulate_schedule(load_json(args.input))
            else:
                output = validate_scheduling_layer(root)
        elif args.command == "cognitive":
            from .cognitive_core.facade import (
                integration_healthcheck,
                run_cognitive_operation,
            )
            from .cognitive_core.index_builder import validate_cognitive_index
            from .cognitive_core.navigator import CognitiveNavigator

            index_path = root / "registry" / "cognitive_map_index.json"
            index = json.loads(index_path.read_text(encoding="utf-8"))
            if args.cognitive_action == "status":
                validation = validate_cognitive_index(root, index)
                health = integration_healthcheck()
                output = {
                    "valid": validation["valid"] and health["valid"],
                    "index": validation,
                    "facade": health,
                }
            elif args.cognitive_action == "query":
                result = CognitiveNavigator(index).search(
                    args.query,
                    limit=args.limit,
                    selectable_only=args.selectable_only,
                )
                output = {"valid": bool(result.hits), **asdict(result)}
            elif args.cognitive_action == "hydrate-plan":
                output = CognitiveNavigator(index).hydration_plan(
                    args.key,
                    dependency_depth=args.dependency_depth,
                    max_records=args.max_records,
                )
            else:
                payload = json.loads(args.input.read_text(encoding="utf-8"))
                output = run_cognitive_operation(args.operation, payload)
        elif args.command == "agents":
            from .agent_provider import (
                compile_agent_prompt,
                hydrate_agents,
                load_registry,
                route_agents,
                validate_provider,
            )

            if args.agents_action == "status":
                output = validate_provider(root)
            elif args.agents_action == "list":
                registry = load_registry(root)
                records = [
                    {
                        key: item[key]
                        for key in (
                            "agent_id",
                            "name",
                            "division",
                            "role_mode",
                            "risk_tier",
                            "lifecycle_state",
                            "source_audit_status",
                            "capabilities",
                        )
                    }
                    for item in registry["agents"]
                    if (not args.division or item["division"] == args.division)
                    and (
                        not args.lifecycle or item["lifecycle_state"] == args.lifecycle
                    )
                ]
                output = {
                    "valid": bool(records),
                    "provider_id": registry["provider_id"],
                    "matched_count": len(records),
                    "returned_count": min(len(records), max(0, args.limit)),
                    "eager_body_hydration": 0,
                    "agents": records[: max(0, args.limit)],
                }
            elif args.agents_action == "route":
                output = route_agents(
                    root,
                    args.task,
                    constraints=args.constraint,
                    limit=args.limit,
                    max_reviewers=args.max_reviewers,
                )
            elif args.agents_action == "hydrate":
                output = hydrate_agents(
                    root,
                    args.agent_id,
                    project_id=args.project_id,
                    max_total_bytes=args.max_total_bytes,
                )
            else:
                task = json.loads(args.task.read_text(encoding="utf-8"))
                route = json.loads(args.route.read_text(encoding="utf-8"))
                output = compile_agent_prompt(
                    root,
                    task,
                    route,
                    project_id=args.project_id,
                    selected_skills=args.skill,
                    permitted_tools=args.tool,
                    max_total_bytes=args.max_total_bytes,
                )
        elif args.command == "reasoning":
            from .project_reasoning import (
                audit_glossary,
                decision_frontier,
                inspect_python_module,
                validate_reasoning_orchestration,
            )

            if args.reasoning_action == "frontier":
                output = decision_frontier(
                    json.loads(args.input.read_text(encoding="utf-8"))
                )
            elif args.reasoning_action == "glossary-audit":
                output = audit_glossary(
                    json.loads(args.glossary.read_text(encoding="utf-8")),
                    args.path,
                    project_root=args.project,
                )
            elif args.reasoning_action == "module-depth":
                output = inspect_python_module(args.path, project_root=args.project)
            else:
                output = validate_reasoning_orchestration(root)
        elif args.command == "refinery":
            from .knowledge_refinery import (
                assess_calibration_proposal,
                audit_graph,
                certify_refinery_run,
                classify_novelty,
                evaluate_retrieval,
                plan_merges,
                portable_inventory,
                stage_merge_plan,
                validate_refinery_orchestration,
            )

            action = args.refinery_action
            if action in {"inventory", "admit"}:
                output = portable_inventory(
                    args.source,
                    max_files=args.max_files,
                    max_depth=args.max_depth,
                    max_bytes=args.max_bytes,
                )
                if action == "admit":
                    output = {
                        **output,
                        "admission": "admit" if output["valid"] else "quarantine",
                        "license_review_required": True,
                    }
            elif action == "classify":
                output = classify_novelty(
                    json.loads(args.candidates.read_text(encoding="utf-8")),
                    json.loads(args.canonical.read_text(encoding="utf-8")),
                )
            elif action == "plan":
                output = plan_merges(
                    json.loads(args.novelty.read_text(encoding="utf-8")),
                    json.loads(args.fingerprints.read_text(encoding="utf-8")),
                )
            elif action == "graph-audit":
                output = audit_graph(
                    json.loads(args.nodes.read_text(encoding="utf-8")),
                    json.loads(args.edges.read_text(encoding="utf-8")),
                )
            elif action == "simulate":
                output = evaluate_retrieval(
                    json.loads(args.cases.read_text(encoding="utf-8")),
                    json.loads(args.rankings.read_text(encoding="utf-8")),
                )
            elif action == "calibrate":
                output = assess_calibration_proposal(
                    json.loads(args.baseline_train.read_text(encoding="utf-8")),
                    json.loads(args.baseline_holdout.read_text(encoding="utf-8")),
                    json.loads(args.candidate_train.read_text(encoding="utf-8")),
                    json.loads(args.candidate_holdout.read_text(encoding="utf-8")),
                    train_case_ids=args.train_case_id,
                    holdout_case_ids=args.holdout_case_id,
                )
            elif action == "certify":
                output = certify_refinery_run(
                    json.loads(args.components.read_text(encoding="utf-8"))
                )
            elif action == "stage-approved":
                output = stage_merge_plan(
                    args.project,
                    json.loads(args.plan.read_text(encoding="utf-8")),
                    approval_evidence=args.approval_evidence,
                    apply=args.apply,
                )
            else:
                output = validate_refinery_orchestration(root)
        elif args.command == "service-capability":
            from .service_capability_provider import (
                evaluate_service_golden_queries,
                hydrate_service_skills,
                load_service_catalog,
                route_service_capabilities,
                validate_service_workflows,
            )

            action = args.service_capability_action
            if action == "status":
                catalog = load_service_catalog(root)
                output = {
                    key: value for key, value in catalog.items() if key != "records"
                }
            elif action == "route":
                output = route_service_capabilities(root, args.query, limit=args.limit)
            elif action == "hydrate":
                output = hydrate_service_skills(
                    root,
                    args.id,
                    max_records=args.max_records,
                    max_bytes=args.max_bytes,
                )
            elif action == "golden-queries":
                output = evaluate_service_golden_queries(root)
            else:
                output = validate_service_workflows(root)
        elif args.command == "external-capability":
            from .external_capability_provider import (
                apply_selective_stage,
                compare_session_parity,
                external_catalog_status,
                govern_hook_invocation,
                hydrate_external_metadata,
                normalize_session_snapshot,
                plan_selective_stage,
                rank_execution_routes,
                revoke_selective_stage,
                search_external_candidates,
            )

            action = args.external_capability_action
            if action == "status":
                output = external_catalog_status(root)
            elif action == "search":
                output = search_external_candidates(
                    root, args.query, limit=args.limit, kinds=args.kind
                )
            elif action == "hydrate":
                output = hydrate_external_metadata(
                    root,
                    args.id,
                    max_records=args.max_records,
                    max_bytes=args.max_bytes,
                )
            elif action in {"plan-stage", "stage"}:
                plan = plan_selective_stage(
                    root,
                    args.project,
                    project_id=args.project_id,
                    bundle_ids=args.bundle,
                )
                output = (
                    {"valid": True, "plan": asdict(plan)}
                    if action == "plan-stage"
                    else apply_selective_stage(
                        args.project,
                        plan,
                        approval_evidence=args.approval_evidence,
                        apply=args.apply,
                    )
                )
            elif action == "revoke":
                output = revoke_selective_stage(
                    args.project,
                    args.plan_id,
                    evidence=args.evidence,
                    apply=args.apply,
                )
            elif action == "hook-evaluate":
                profile = json.loads(args.profile.read_text(encoding="utf-8"))
                output = {
                    "valid": True,
                    "decision": asdict(
                        govern_hook_invocation(
                            profile,
                            event=args.event,
                            granted_authorities=args.authority,
                            invocation_chain=args.chain,
                        )
                    ),
                }
            elif action == "session-normalize":
                payload = json.loads(args.input.read_text(encoding="utf-8"))
                output = {
                    "valid": True,
                    "snapshot": normalize_session_snapshot(args.adapter_id, payload),
                }
            elif action == "session-compare":
                left = json.loads(args.left.read_text(encoding="utf-8"))
                right = json.loads(args.right.read_text(encoding="utf-8"))
                output = compare_session_parity(left, right)
            else:
                routes = json.loads(args.input.read_text(encoding="utf-8"))
                if not isinstance(routes, list):
                    raise ValueError("route input must be a JSON array")
                output = rank_execution_routes(
                    routes,
                    minimum_quality=args.minimum_quality,
                    maximum_cost=args.maximum_cost,
                    maximum_latency_ms=args.maximum_latency_ms,
                    privacy_class=args.privacy_class,
                )
        elif args.command == "security-capability":
            from .cybersecurity_provider import (
                build_security_execution_package,
                evaluate_security_golden_queries,
                evaluate_security_authority,
                expand_security_graph,
                hydrate_security_bodies,
                search_security_capabilities,
                security_provider_status,
                validate_security_finding,
                validate_security_orchestration,
            )

            action = args.security_capability_action
            if action == "status":
                output = security_provider_status(root)
            elif action == "search":
                output = search_security_capabilities(
                    root,
                    args.query,
                    limit=args.limit,
                    include_descriptions=args.include_descriptions,
                )
            elif action == "authority":
                engagement = json.loads(args.engagement.read_text(encoding="utf-8"))
                output = {
                    "valid": True,
                    "decision": asdict(
                        evaluate_security_authority(args.risk, engagement)
                    ),
                }
            elif action == "package":
                engagement = json.loads(args.engagement.read_text(encoding="utf-8"))
                output = build_security_execution_package(
                    root,
                    args.query,
                    engagement,
                    max_bodies=args.max_bodies,
                    max_risk=args.max_risk,
                )
            elif action == "hydrate":
                output = hydrate_security_bodies(
                    root,
                    args.archive,
                    args.id,
                    max_bodies=args.max_bodies,
                    max_bytes=args.max_bytes,
                )
            elif action == "graph":
                output = expand_security_graph(
                    root,
                    args.skill,
                    depth=args.depth,
                    max_nodes=args.max_nodes,
                    max_edges=args.max_edges,
                )
            elif action == "finding-validate":
                finding = json.loads(args.input.read_text(encoding="utf-8"))
                output = validate_security_finding(finding)
            elif action == "golden-queries":
                output = evaluate_security_golden_queries(root)
            else:
                output = validate_security_orchestration(root)
        elif args.command == "capability-control":
            from .clean_room_capabilities import (
                OPERATIONS,
                run_clean_room_operation,
                validate_clean_room_capability_workflow,
            )

            if args.capability_control_action == "status":
                output = {
                    "valid": True,
                    "operation_count": len(OPERATIONS),
                    "operations": sorted(OPERATIONS),
                    "metadata_only": True,
                    "hydrated_skill_bodies": 0,
                    "authority_granted": False,
                }
            elif args.capability_control_action == "validate":
                output = validate_clean_room_capability_workflow(root)
            else:
                payload = json.loads(args.input.read_text(encoding="utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("capability-control input must be a JSON object")
                output = run_clean_room_operation(args.operation, payload)
        elif args.command == "transcripts":
            from .transcript_analysis import (
                build_queue_adapter_plan,
                export_selected_summary,
                ingest_transcripts,
                load_profile,
                validate_run,
                write_canonical_records,
            )

            if args.transcripts_action == "profile":
                output = {
                    "valid": True,
                    "profile": load_profile(
                        root,
                        profile=args.profile,
                        project=args.project,
                        queue_id=args.queue_id,
                    ),
                }
            elif args.transcripts_action == "adapter-plan":
                profile = load_profile(root, profile=args.profile)
                output = build_queue_adapter_plan(profile, args.input, args.output)
            elif args.transcripts_action == "ingest":
                output = ingest_transcripts(
                    root,
                    args.input,
                    args.output_root,
                    queue_id=args.queue_id,
                    run_id=args.run_id,
                    apply=args.apply,
                )
            elif args.transcripts_action == "records":
                records = [
                    json.loads(line)
                    for line in args.input.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                output = write_canonical_records(
                    root, args.run, records, apply=args.apply
                )
            elif args.transcripts_action == "validate":
                output = validate_run(root, args.run)
            else:
                output = export_selected_summary(
                    root,
                    args.run,
                    args.conversation_id,
                    args.output,
                    apply=args.apply,
                )
        else:  # pragma: no cover
            raise AssertionError(args.command)
        if release_stage_claim is not None and release_stage_finish_deferred:
            from .release_campaign import release_campaign_status

            release_state = release_campaign_status(root, verify_source=True)
            output["release_campaign"] = {
                "campaign_id": release_state.get("campaign_id"),
                "state": release_state.get("state"),
                "release_identity_sha256": release_state.get("identity", {}).get(
                    "release_identity_sha256"
                )
                if isinstance(release_state.get("identity"), dict)
                else None,
                "stage": release_stage_claim["stage"],
                "stage_status": release_state.get("stages", {})
                .get(str(release_stage_claim["stage"]), {})
                .get("status"),
                "completion_deferred_to": "release finalize",
            }
            release_stage_claim = None
        elif release_stage_claim is not None:
            from .release_campaign import finish_release_stage

            release_state = finish_release_stage(
                root,
                stage=str(release_stage_claim["stage"]),
                claim_id=str(release_stage_claim["claim_id"]),
                passed=output.get("valid") is True,
            )
            output["release_campaign"] = {
                "campaign_id": release_state.get("campaign_id"),
                "state": release_state.get("state"),
                "release_identity_sha256": release_state.get("identity", {}).get(
                    "release_identity_sha256"
                )
                if isinstance(release_state.get("identity"), dict)
                else None,
                "stage": release_stage_claim["stage"],
                "stage_status": release_state.get("stages", {})
                .get(str(release_stage_claim["stage"]), {})
                .get("status"),
            }
            release_stage_claim = None
    except (OSError, ValueError, KeyError, RuntimeError, json.JSONDecodeError) as error:
        if release_stage_claim is not None:
            try:
                from .release_campaign import finish_release_stage

                finish_release_stage(
                    root,
                    stage=str(release_stage_claim["stage"]),
                    claim_id=str(release_stage_claim["claim_id"]),
                    passed=False,
                )
            except (OSError, ValueError, json.JSONDecodeError):
                pass
        output = {"valid": False, "errors": [f"{type(error).__name__}: {error}"]}
    finally:
        _release_test_orchestration_single_flight(
            orchestration_lock, previous_orchestration_owner
        )
    exit_code = int(output.pop("_exit_code", 0 if output.get("valid", True) else 1))
    human_output = output.pop("_human_output", None)
    print(human_output if human_output is not None else json.dumps(output, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
