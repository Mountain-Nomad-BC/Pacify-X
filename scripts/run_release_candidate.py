"""Plan, check, advance one step, or run an ordered PACIFY-X release candidate.

The default mode prints a plan and has no effects. ``--check`` is read-only.
``--execute-next`` journals and runs exactly one next pending owner, then exits.
``--execute-all`` owns the full remaining campaign in one process, creating and
closing a distinct governed work session for every stage and writing one report.
Failed or indeterminate owners are never replayed.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any, Mapping, Protocol
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from runtime.certification_contract import (  # noqa: E402
    CONTRACT_BY_STEP,
    STAGE_TIMEOUT_LIMITS,
    PHASE_AFTER,
    PHASE_ORDER,
    RELEASE_STAGE_PHASES,
    STAGE_AFTER,
    STEP_ORDER,
)


CONFIG_SCHEMA = "px.release-candidate-automation/1.0"
CURRENT_CONFIG_SCHEMA = "px.release-candidate-automation/2.0"
STATE_SCHEMA = "px.release-candidate-automation-state/1.0"
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
DATE_RE = re.compile(r"^20\d{6}$")


class AutomationBlocked(RuntimeError):
    """The candidate cannot advance without risking a replay or phase skip."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256(path: Path) -> str:
    from runtime.hash_utils import file_sha256
    return file_sha256(path)


def _git_tag_target(root: Path, tag: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", tag) is None:
        raise AutomationBlocked("release tag identity is invalid")
    result = subprocess.run(
        ["git", "-C", str(root), "rev-list", "-n", "1", tag],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    target = result.stdout.strip()
    if result.returncode != 0 or re.fullmatch(r"[a-f0-9]{40}", target) is None:
        raise AutomationBlocked("annotated release tag target is unavailable")
    return target


def _validate_prior_tag_target(config: Config) -> None:
    command = config.owners["identity"][0]
    positions = [index for index, token in enumerate(command) if token == "--config"]
    if len(positions) != 1 or positions[0] + 1 >= len(command):
        raise AutomationBlocked("identity owner has no unique stage configuration")
    stage_path = _inside(config.root, command[positions[0] + 1], "identity stage config")
    if config.identity_kind=="standalone_current_campaign":
        from scripts.run_release_stage_owner import Config as StageConfig
        stage=StageConfig.load(stage_path)
        if stage.identity_kind!=config.identity_kind or stage.source_freeze_reference!=config.source_freeze_reference or stage.candidate_id!=config.candidate_id or stage.artifact!=config.artifact:
            raise AutomationBlocked("current automation and identity owner bindings differ")
        _prepare_identity_manifest(config)
        return
    stage = _object(stage_path)
    identity = stage.get("identity")
    if not isinstance(identity, dict):
        raise AutomationBlocked("identity stage configuration is missing")
    tag = _required(identity, "release_tag")
    expected = _required(identity, "prior_tag_target")
    if _git_tag_target(config.root, tag) != expected:
        raise AutomationBlocked("configured prior tag target is stale")


def _validate_empty_git_index(config: Config) -> None:
    """Require identity staging custody before consuming reconciliation."""
    result = subprocess.run(
        ["git", "-C", str(config.root), "diff", "--cached", "--quiet", "--exit-code"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        timeout=30,
        check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    if result.returncode == 1:
        raise AutomationBlocked("Git index is not empty before identity staging")
    if result.returncode != 0:
        raise AutomationBlocked("Git index state is unavailable")


def _git_output(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise AutomationBlocked(
            f"Git {' '.join(args)} failed" + (f": {detail}" if detail else "")
        )
    return result.stdout.strip()


def _validate_git_convergence(config: Config) -> None:
    """Require the frozen source HEAD to equal its configured upstream.

    Candidate control files may exist as release-identity mutable-control state,
    but no blocking source drift or staged change is allowed at campaign start.
    """

    if config.identity_kind=="standalone_current_campaign":
        _prepare_identity_manifest(config)
        return
    _validate_empty_git_index(config)
    head = _git_output(config.root, "rev-parse", "HEAD")
    upstream = _git_output(config.root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    upstream_head = _git_output(config.root, "rev-parse", "@{u}")
    if not re.fullmatch(r"[a-f0-9]{40}", head):
        raise AutomationBlocked("Git HEAD is not a canonical 40-hex commit")
    if not upstream or not re.fullmatch(r"[a-f0-9]{40}", upstream_head):
        raise AutomationBlocked("Git upstream identity is unavailable")
    if head != upstream_head:
        raise AutomationBlocked(
            f"local HEAD differs from upstream {upstream}: {head} != {upstream_head}"
        )
    from runtime.release_identity import _release_dirty_state

    dirty = _release_dirty_state(config.root)
    if dirty.get("classifier_errors"):
        raise AutomationBlocked("release source classification is invalid")
    blocking = sorted(set(dirty.get("blocking_paths", ())), key=str.casefold)
    if blocking:
        raise AutomationBlocked(
            "blocking source drift exists after Git convergence: "
            + ", ".join(blocking[:16])
        )


def _atomic_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.parent.is_symlink():
        raise AutomationBlocked(f"state parent is a symlink: {path.parent}")
    temporary = path.with_name(f"{path.name}.{uuid4().hex}.new")
    with temporary.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def _object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AutomationBlocked(f"expected a JSON object: {path}")
    return value


def _required(value: Mapping[str, Any], key: str) -> str:
    result = str(value.get(key) or "").strip()
    if not result or "\x00" in result:
        raise AutomationBlocked(f"configuration field {key} is required")
    return result


def _inside(root: Path, value: str | Path, key: str) -> Path:
    candidate = Path(value)
    target = (candidate if candidate.is_absolute() else root / candidate).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise AutomationBlocked(f"{key} must remain inside the repository") from exc
    return target


@dataclass(frozen=True)
class Config:
    root: Path
    candidate_id: str
    candidate_date: str
    predecessor_campaign_id: str
    repair_campaign_id: str
    evidence_prefix: str
    artifact: Path
    artifact_sha256: str
    artifact_size: int
    artifact_mtime_ns: int
    automation_state: Path
    log_root: Path
    installed_summary: Path
    installed_exhaustive_receipt: Path
    cohesion_dag: Path
    identity_path_manifest: Path
    timeouts_seconds: Mapping[str, int]
    fresh_paths: tuple[Path, ...]
    owners: Mapping[str, tuple[tuple[str, ...], ...]]
    identity_kind: str = "git"
    source_freeze_reference: dict | None = None
    artifact_state: str = "committed_legacy"

    @classmethod
    def load(cls, path: Path) -> "Config":
        raw = _object(path)
        if raw.get("schema_version") not in (CONFIG_SCHEMA,CURRENT_CONFIG_SCHEMA):
            raise AutomationBlocked(f"configuration must use {CONFIG_SCHEMA}")
        root_value = Path(_required(raw, "root"))
        root = (root_value if root_value.is_absolute() else path.parent / root_value).resolve()
        from runtime.release_source_identity import require_release_configuration_mode
        require_release_configuration_mode(root, current=raw["schema_version"] == CURRENT_CONFIG_SCHEMA)
        automation_state = _inside(
            root, _required(raw, "automation_state"), "automation_state"
        )
        installed_summary = _inside(
            root, _required(raw, "installed_summary"), "installed_summary"
        )
        installed_exhaustive_receipt = _inside(
            root,
            _required(raw, "installed_exhaustive_receipt"),
            "installed_exhaustive_receipt",
        )
        candidate_id = _required(raw, "candidate_id")
        candidate_date = _required(raw, "candidate_date")
        if not DATE_RE.fullmatch(candidate_date) or candidate_date not in candidate_id:
            raise AutomationBlocked("candidate_date must be YYYYMMDD and occur in candidate_id")
        predecessor = _required(raw, "predecessor_campaign_id")
        if predecessor == candidate_id:
            raise AutomationBlocked("candidate and predecessor IDs must differ")
        current=raw["schema_version"]==CURRENT_CONFIG_SCHEMA
        reference=None
        artifact = raw.get("artifact")
        if current:
            from runtime.release_source_identity import release_configuration_relative
            if path.resolve()!=root/release_configuration_relative(candidate_id,"automation"):
                raise AutomationBlocked("current automation config must migrate to its closed native derived-control locator")
            from runtime.release_source_identity import current_campaign
            identity=raw.get("identity")
            if not current_campaign(root) or type(identity) is not dict or set(identity)!={"identity_kind","source_freeze"} or identity["identity_kind"]!="standalone_current_campaign":
                raise AutomationBlocked("current automation requires exact native source identity")
            reference=identity["source_freeze"]
            if type(reference) is not dict or set(reference)!={"path","sha256"}:
                raise AutomationBlocked("current automation requires exact final source reference")
            if type(artifact) is not dict or set(artifact)!={"state","path","type","build_owner"} or artifact.get("state")!="planned" or artifact.get("type")!="vsix" or artifact.get("build_owner")!="extension/scripts/package-vsix.js":
                raise AutomationBlocked("current automation requires exact planned VSIX producer")
            if {"artifact_sha256","artifact_size","artifact_mtime_ns","identity_manifest"}&raw.keys():
                raise AutomationBlocked("planned current automation cannot include invented artifact or Git manifest fields")
        digest = "" if current else _required(raw, "artifact_sha256").lower()
        if not current and not SHA256_RE.fullmatch(digest):
            raise AutomationBlocked("artifact_sha256 is invalid")
        if current:
            if not isinstance(artifact, dict):
                raise AutomationBlocked("current automation requires an exact planned artifact object")
            artifact_path = artifact["path"]
        else:
            artifact_path = _required(raw, "artifact")
        prefix = _required(raw, "evidence_prefix")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", prefix):
            raise AutomationBlocked("evidence_prefix is not path-safe")
        owner_values = raw.get("owners")
        if not isinstance(owner_values, dict) or set(owner_values) != set(STEP_ORDER):
            raise AutomationBlocked("owners must contain every canonical step exactly once")
        owners: dict[str, tuple[tuple[str, ...], ...]] = {}
        for step in STEP_ORDER:
            value = owner_values.get(step)
            commands = value.get("commands") if isinstance(value, dict) else None
            if not isinstance(commands, list) or not commands:
                raise AutomationBlocked(f"owner {step} must define nonempty commands")
            parsed: list[tuple[str, ...]] = []
            for command in commands:
                if (not isinstance(command, list) or not command or any(
                    not isinstance(token, str) or not token or "\x00" in token
                    for token in command
                )):
                    raise AutomationBlocked(f"owner {step} command must be non-shell argv")
                parsed.append(tuple(command))
            expected_count = CONTRACT_BY_STEP[step].owner_command_count
            if len(parsed) != expected_count:
                raise AutomationBlocked(
                    f"owner {step} must have exactly {expected_count} command"
                    + ("s" if expected_count != 1 else "")
                )
            owners[step] = tuple(parsed)
        cards = owners["card_reconcile"]
        if any("python" not in Path(command[0]).name.lower() for command in cards):
            raise AutomationBlocked("card_reconcile commands must use Python")
        installed_relative = installed_summary.relative_to(root).as_posix()
        exhaustive_relative = installed_exhaustive_receipt.relative_to(root).as_posix()
        state_relative = automation_state.relative_to(root).as_posix()
        expected_tails = (
            (
                "-B", "scripts/reconcile_unverified_operational_controls.py",
                "--root", ".", "--check", "--walk-receipt", exhaustive_relative,
                "--reconcile-cards",
            ),
            (
                "-B", "scripts/reconcile_cohesion_cards.py", "--root", ".",
                "--target", "closed", "--installed-proof", installed_relative,
                "--automation-state", state_relative,
            ),
            (
                "-B", "scripts/reconcile_unverified_operational_controls.py",
                "--root", ".", "--walk-receipt", exhaustive_relative,
                "--reconcile-cards",
            ),
            (
                "-B", "scripts/reconcile_cohesion_cards.py", "--root", ".",
                "--target", "closed", "--installed-proof", installed_relative,
                "--automation-state", state_relative, "--apply",
            ),
        )
        if any(command[1:] != expected for command, expected in zip(cards, expected_tails)):
            raise AutomationBlocked(
                "card_reconcile commands differ from the exact installed-proof sequence"
            )
        fresh_values = raw.get("fresh_paths")
        if not isinstance(fresh_values, list) or not fresh_values:
            raise AutomationBlocked("fresh_paths must be a nonempty list")
        fresh_paths = tuple(_inside(root, item, "fresh_paths") for item in fresh_values)
        if len(set(fresh_paths)) != len(fresh_paths):
            raise AutomationBlocked("fresh_paths contains a duplicate")
        timeout_values = raw.get("timeouts_seconds")
        if not isinstance(timeout_values, dict) or set(timeout_values) != set(STEP_ORDER):
            raise AutomationBlocked("timeouts_seconds must bind every canonical step")
        timeouts_seconds = {step: int(timeout_values[step]) for step in STEP_ORDER}
        if any(value <= 0 or value > STAGE_TIMEOUT_LIMITS[step] for step,value in timeouts_seconds.items()):
            raise AutomationBlocked("step timeout exceeds its bounded stage owner limit")
        identity_manifest = reference if current else raw.get("identity_manifest")
        if not isinstance(identity_manifest, dict):
            raise AutomationBlocked("identity_manifest must be an object")
        identity_path_manifest = _inside(
            root,
            _required(identity_manifest, "path"),
            "identity_manifest.path",
        )
        if current and identity_path_manifest in fresh_paths:
            raise AutomationBlocked("final source freeze is an immutable input, not a fresh output")
        if not current and identity_path_manifest not in fresh_paths:
            raise AutomationBlocked(
                "fresh_paths must include identity_manifest.path so stale manifests cannot be reused"
            )
        log_root = _inside(root, _required(raw, "log_root"), "log_root")
        artifact_size = int(raw.get("artifact_size") or 0)
        artifact_mtime_ns = int(raw.get("artifact_mtime_ns") or 0)
        if not current and (artifact_size <= 0 or artifact_mtime_ns <= 0):
            raise AutomationBlocked("artifact size and mtime_ns must be positive")
        result = cls(
            root=root,
            candidate_id=candidate_id,
            candidate_date=candidate_date,
            predecessor_campaign_id=predecessor,
            repair_campaign_id=_required(raw, "repair_campaign_id"),
            evidence_prefix=prefix,
            artifact=_inside(root, artifact_path, "artifact"),
            artifact_sha256=digest,
            artifact_size=artifact_size,
            artifact_mtime_ns=artifact_mtime_ns,
            automation_state=automation_state,
            log_root=log_root,
            installed_summary=installed_summary,
            installed_exhaustive_receipt=installed_exhaustive_receipt,
            cohesion_dag=_inside(root, _required(raw, "cohesion_dag"), "cohesion_dag"),
            identity_path_manifest=identity_path_manifest,
            timeouts_seconds=timeouts_seconds,
            fresh_paths=fresh_paths,
            owners=owners,
            identity_kind="standalone_current_campaign" if current else "git",
            source_freeze_reference=dict(reference) if reference is not None else None,
            artifact_state="planned" if current else "committed_legacy",
        )
        return current_observed_configuration(result) if current else result

    def relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()


def paired_stage_configuration(config: Config):
    from scripts.run_release_stage_owner import Config as StageConfig
    command = config.owners["identity"][0]
    positions = [i for i, token in enumerate(command) if token == "--config"]
    if len(positions) != 1 or positions[0] + 1 >= len(command):
        raise AutomationBlocked("current candidate has no exact paired stage configuration")
    path = _inside(config.root, command[positions[0] + 1], "stage configuration")
    stage = StageConfig.load(path)
    if (stage.identity_kind != config.identity_kind or stage.source_freeze_reference != config.source_freeze_reference
        or stage.candidate_id != config.candidate_id or stage.artifact != config.artifact
        or stage.log_dir != config.log_root):
        raise AutomationBlocked("current candidate and stage owner configurations differ")
    return stage


def validate_current_realization_plan(config: Config) -> None:
    """Check the real planned producer and commissioned host before consuming a stage."""
    if config.identity_kind != "standalone_current_campaign":
        raise AutomationBlocked("package/install realization owner requires current campaign identity")
    from runtime.release_process_custody import require_release_host
    from runtime.release_source_identity import release_configuration_relative
    from scripts.run_release_stage_owner import current_realization_preflight
    stage = paired_stage_configuration(config)
    relative = release_configuration_relative(config.candidate_id, "stage-owner").as_posix()
    for step in STEP_ORDER[:8]:
        expected = ("-B", "scripts/run_release_stage_owner.py", "--config", relative, "--step", step, "--execute")
        commands = config.owners[step]
        if len(commands) != 1 or commands[0][1:] != expected or Path(commands[0][0]).resolve() != Path(sys.executable).resolve():
            raise AutomationBlocked("current stage owner argv differs from its exact native binding: " + step)
    operational = config.owners["installed_operational"][0]
    if (operational[1:3] != ("-B", "scripts/run_installed_operational_owner.py")
            or Path(operational[0]).resolve() != Path(sys.executable).resolve()
            or operational.count("--stage-owner-config") != 1
            or "--artifact-sha256" in operational or "--artifact-size" in operational or "--artifact-mtime-ns" in operational):
        raise AutomationBlocked("current operational owner must consume authenticated stage observations")
    index = operational.index("--stage-owner-config")
    if index + 1 >= len(operational) or operational[index + 1] != relative:
        raise AutomationBlocked("current operational owner stage configuration differs")
    current_realization_preflight(stage, "package")
    require_release_host(config.root)


def current_observed_configuration(config: Config) -> Config:
    if config.identity_kind != "standalone_current_campaign":
        return config
    stage = paired_stage_configuration(config)
    return replace(config, artifact_state=stage.artifact_state, artifact_sha256=stage.artifact_sha256,
                   artifact_size=stage.artifact_size, artifact_mtime_ns=stage.artifact_mtime_ns)


def plan(config: Config) -> dict[str, Any]:
    return {
        "schema_version": "px.release-candidate-plan/1.0",
        "candidate_id": config.candidate_id,
        "candidate_date": config.candidate_date,
        "default_mode": "plan-only",
        "no_retry": True,
        "steps": [
            {
                "ordinal": index,
                "step": step,
                "owner_commands": [list(command) for command in config.owners[step]],
                "expected_release_stage": STAGE_AFTER.get(step),
                "expected_phase_after": PHASE_AFTER.get(step),
            }
            for index, step in enumerate(STEP_ORDER, 1)
        ],
        "artifact": {
            "path": config.relative(config.artifact),
            "sha256": config.artifact_sha256,
            "size": config.artifact_size,
            "mtime_ns": config.artifact_mtime_ns,
        },
        "outputs": {
            "automation_state": config.relative(config.automation_state),
            "log_root": config.relative(config.log_root),
            "fresh_paths": [config.relative(item) for item in config.fresh_paths],
            "installed_summary": config.relative(config.installed_summary),
            "installed_exhaustive_receipt": config.relative(
                config.installed_exhaustive_receipt
            ),
            "cohesion_dag": config.relative(config.cohesion_dag),
            "identity_path_manifest": config.relative(config.identity_path_manifest),
            "timeouts_seconds": dict(config.timeouts_seconds),
        },
    }


def _release(config: Config) -> dict[str, Any]:
    from runtime.release_campaign import release_state_relative
    return _object(config.root / release_state_relative(config.root))


def _repair(config: Config) -> dict[str, Any]:
    from runtime.project_revision_succession import current_campaign_path
    return _object(current_campaign_path(config.root))


def _invalid_active_predecessor_kind(
    config: Config, release: Mapping[str, Any]
) -> str | None:
    """Classify only structurally valid campaigns invalidated by source drift."""

    if (
        release.get("state") != "active"
        or release.get("apply_count") != 1
        or not isinstance(release.get("identity"), dict)
        or release.get("active_claim") is not None
    ):
        return None
    stages = release.get("stages")
    if not isinstance(stages, dict) or set(stages) != set(RELEASE_STAGE_PHASES):
        return None
    statuses = [
        stages[name].get("status") if isinstance(stages.get(name), dict) else None
        for name in RELEASE_STAGE_PHASES
    ]
    from runtime.release_campaign import release_campaign_status

    structural = release_campaign_status(config.root, verify_source=False)
    source = release_campaign_status(config.root, verify_source=True)
    if (
        structural.get("valid") is not True
        or source.get("valid") is not False
        or not source.get("errors")
    ):
        return None
    if all(status == "pending" for status in statuses):
        return "unused_invalid_identity"
    passed = next(
        (index for index, status in enumerate(statuses) if status != "passed"),
        len(statuses),
    )
    if 0 < passed < len(statuses) and statuses == (
        ["passed"] * passed + ["pending"] * (len(statuses) - passed)
    ):
        return "invalid_active_with_retained_passes"
    return None


def _validate_pre_candidate_hygiene(config: Config) -> None:
    """Require a current certificate-backed hygiene report before a successor."""
    from scripts.pre_candidate_hygiene import validate_report_for_candidate

    validate_report_for_candidate(
        config.root,
        predecessor_campaign_id=config.predecessor_campaign_id,
        artifact=config.artifact,
        artifact_sha256=config.artifact_sha256,
        artifact_size=config.artifact_size,
    )


def readiness(config: Config) -> dict[str, Any]:
    from runtime.release_campaign import cleared_campaign_can_be_superseded
    from runtime.test_profiles import (
        governed_full_profile_timeout_envelope,
        governed_section_timeout_envelope,
    )

    errors: list[str] = []
    initial = not config.automation_state.exists()
    if not config.root.is_dir():
        errors.append("repository root is missing")
    try:
        minimum = governed_section_timeout_envelope(config.root)["__sequential_stage__"]
        if config.timeouts_seconds["sections"] < minimum:
            errors.append(
                "sections owner timeout is smaller than its sequential child envelope: "
                f"{config.timeouts_seconds['sections']} < {minimum}"
            )
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        errors.append(f"section timeout envelope is unavailable: {type(exc).__name__}")
    try:
        minimum = governed_full_profile_timeout_envelope(config.root)[
            "__sequential_stage__"
        ]
        if config.timeouts_seconds["full_profile"] < minimum:
            errors.append(
                "full-profile owner timeout is smaller than its sequential child "
                f"envelope: {config.timeouts_seconds['full_profile']} < {minimum}"
            )
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        errors.append(
            f"full-profile timeout envelope is unavailable: {type(exc).__name__}"
        )
    if config.artifact_state=="planned":
        try:
            validate_current_realization_plan(config)
            # The exact native custody/effect-admission binding IS the realized plan:
            # validate_current_realization_plan verifies each stage owner argv against
            # its closed native role and commissions the Gremlin host verifier, and
            # the operational owner runs under its stage-owner configuration with
            # native process custody (run_installed_operational_owner refuses the
            # legacy raw-launch path when the stage-owner config is present).
            # A blanket refusal here contradicts that binding, so readiness passes
            # when the plan validates and the commissioned host is available.
        except (OSError, ValueError, RuntimeError, PermissionError) as exc:
            errors.append("package/install realization owner preflight failed: " + str(exc))
    elif not config.artifact.is_file() or config.artifact.is_symlink():
        errors.append("immutable artifact is not an exact non-symlink file")
    else:
        info = config.artifact.stat()
        observed = (_sha256(config.artifact), info.st_size, info.st_mtime_ns)
        expected = (
            config.artifact_sha256,
            config.artifact_size,
            config.artifact_mtime_ns,
        )
        if observed != expected:
            errors.append("immutable artifact identity differs from configuration")
    if initial and any(path.exists() for path in config.fresh_paths):
        errors.append("one or more fresh output paths already exist before the first step")
    if initial:
        repair_phase: str | None = None
        try:
            _validate_pre_candidate_hygiene(config)
        except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
            errors.append(f"pre-candidate hygiene gate failed: {exc}")
        try:
            _validate_prior_tag_target(config)
        except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
            errors.append(f"prior tag target gate failed: {exc}")
        try:
            _validate_git_convergence(config)
        except (OSError, ValueError, json.JSONDecodeError, RuntimeError) as exc:
            errors.append(f"Git convergence gate failed: {exc}")
        try:
            repair = _repair(config)
            repair_phase = str(repair.get("phase") or "")
            if repair.get("campaign_id") != config.repair_campaign_id:
                errors.append("repair campaign ID differs from configuration")
            if (
                repair_phase not in {"repair_frozen", *RELEASE_STAGE_PHASES.values()}
                or repair.get("intake_open") is not False
                or repair.get("unresolved") != []
            ):
                errors.append("repair campaign is not frozen with an empty denominator")
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"repair campaign is unreadable: {type(exc).__name__}")
        try:
            from scripts.run_release_stage_owner import (
                already_established_successor,
            )

            release = _release(config)
            established = already_established_successor(config, release)
            if (
                not established
                and release.get("campaign_id") != config.predecessor_campaign_id
            ):
                errors.append("predecessor campaign ID differs from configuration")
            predecessor_ready = established
            if not established and release.get("state") == "failed":
                failed_stages = [
                    name
                    for name, record in release.get("stages", {}).items()
                    if isinstance(record, dict) and record.get("status") == "failed"
                ]
                predecessor_ready = (
                    len(failed_stages) == 1
                    and failed_stages[0] in RELEASE_STAGE_PHASES
                    and repair_phase
                    in {
                        "repair_frozen",
                        RELEASE_STAGE_PHASES[failed_stages[0]],
                    }
                )
            elif not established and release.get("state") == "cleared":
                predecessor_ready = (
                    release.get("apply_count") == 0
                    and release.get("identity") is None
                    and repair_phase in {"repair_frozen", "revision_reconciled"}
                    and cleared_campaign_can_be_superseded(release)
                )
            active_kind = (
                _invalid_active_predecessor_kind(config, release)
                if not established
                else None
            )
            if not established and release.get("state") == "active":
                retained_passes = [
                    name
                    for name in RELEASE_STAGE_PHASES
                    if isinstance(release.get("stages", {}).get(name), dict)
                    and release["stages"][name].get("status") == "passed"
                ]
                predecessor_ready = (
                    active_kind == "unused_invalid_identity"
                    and repair_phase in {"repair_frozen", "revision_reconciled"}
                ) or (
                    active_kind == "invalid_active_with_retained_passes"
                    and bool(retained_passes)
                    and repair_phase
                    in {
                        "repair_frozen",
                        RELEASE_STAGE_PHASES[
                            tuple(RELEASE_STAGE_PHASES)[len(retained_passes)]
                        ],
                    }
                )
            if not predecessor_ready or release.get("active_claim") is not None:
                errors.append(
                    "predecessor is not terminal failed, unused cleared, or an "
                    "source-invalid active predecessor"
                )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"release campaign is unreadable: {type(exc).__name__}")
    else:
        try:
            state = _object(config.automation_state)
            if state.get("schema_version") != STATE_SCHEMA or state.get("candidate_id") != config.candidate_id:
                errors.append("automation state identity is invalid")
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"automation state is unreadable: {type(exc).__name__}")
    return {
        "schema_version": "px.release-candidate-readiness/1.0",
        "candidate_id": config.candidate_id,
        "valid": not errors,
        "errors": errors,
    }


class Journal:
    def __init__(self, config: Config):
        self.path = config.automation_state
        if self.path.exists():
            self.value = _object(self.path)
            if (
                self.value.get("schema_version") != STATE_SCHEMA
                or self.value.get("candidate_id") != config.candidate_id
            ):
                raise AutomationBlocked("automation state identity is invalid")
        else:
            self.value = {
                "schema_version": STATE_SCHEMA,
                "candidate_id": config.candidate_id,
                "created_utc": _now(),
                "steps": {},
            }
            _atomic_json(self.path, self.value)

    def status(self, step: str) -> str | None:
        record = self.value["steps"].get(step)
        return str(record.get("status")) if isinstance(record, dict) else None

    def start(self, step: str, *, admission_event_id: str, gap_id: str) -> None:
        if self.status(step) is not None:
            raise AutomationBlocked(f"owner cannot be replayed: {step}")
        self.value["steps"][step] = {
            "status": "running",
            "attempt_count": 1,
            "attempt_id": uuid4().hex,
            "runner_pid": os.getpid(),
            "parent_pid": os.getppid(),
            "started_utc": _now(),
            "gap_id": gap_id,
            "admission_event_id": admission_event_id,
            "retry_policy": "no-replay; inspect canonical state",
        }
        _atomic_json(self.path, self.value)

    def finish(self, step: str, *, passed: bool, details: Mapping[str, Any]) -> None:
        record = self.value["steps"].get(step)
        if not isinstance(record, dict) or record.get("status") != "running":
            raise AutomationBlocked(f"owner has no running attempt: {step}")
        record.update(
            status="passed" if passed else "failed",
            finished_utc=_now(),
            details=dict(details),
        )
        _atomic_json(self.path, self.value)


class OwnerRunner(Protocol):
    def run(
        self, step: str, commands: tuple[tuple[str, ...], ...]
    ) -> Mapping[str, Any]: ...

    def verify(self, step: str) -> None: ...


def _evidence_file(config: Config, value: object, label: str) -> Path:
    if not isinstance(value, dict):
        raise AutomationBlocked(f"{label} must be a path/hash object")
    path = _inside(config.root, _required(value, "path"), label)
    digest = _required(value, "sha256").lower()
    if not path.is_file() or path.is_symlink() or not SHA256_RE.fullmatch(digest):
        raise AutomationBlocked(f"{label} is not an exact evidence file")
    if _sha256(path) != digest:
        raise AutomationBlocked(f"{label} hash differs from the summary")
    return path


def _iso_utc(value: object) -> None:
    text = str(value or "")
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise AutomationBlocked("installed summary finished_utc is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise AutomationBlocked("installed summary finished_utc must be UTC")


def _find_named(value: object, wanted: str) -> list[object]:
    matches: list[object] = []
    if isinstance(value, dict):
        for key, child in value.items():
            if re.sub(r"[^a-z0-9]", "", str(key).lower()) == wanted:
                matches.append(child)
            matches.extend(_find_named(child, wanted))
    elif isinstance(value, list):
        for child in value:
            matches.extend(_find_named(child, wanted))
    return matches


def _derived_count(receipt: object, key: str) -> int:
    values = _find_named(receipt, re.sub(r"[^a-z0-9]", "", key.lower()))
    if not values:
        raise AutomationBlocked(f"exhaustive receipt omits {key}")
    counts: list[int] = []
    for value in values:
        if isinstance(value, list):
            count = len(value)
        elif isinstance(value, int) and not isinstance(value, bool):
            count = value
        elif isinstance(value, str):
            try:
                count = int(value)
            except ValueError as exc:
                raise AutomationBlocked(f"exhaustive receipt has an invalid {key} value") from exc
        else:
            raise AutomationBlocked(f"exhaustive receipt has an invalid {key} value")
        if count < 0:
            raise AutomationBlocked(f"exhaustive receipt has a negative {key} value")
        counts.append(count)
    if len(set(counts)) != 1:
        raise AutomationBlocked(f"exhaustive receipt has conflicting {key} values")
    return counts[0]


def _validate_stage_receipt(
    config: Config,
    reference: object,
    *,
    label: str,
    identity: Mapping[str, Any],
    expected_claim_id: str,
) -> dict[str, Any]:
    path = _evidence_file(config, reference, f"{label}_receipt")
    receipt = _object(path)
    current = config.identity_kind == "standalone_current_campaign"
    if current:
        from runtime.studio_authority import StudioAuthorityStore
        receipt = StudioAuthorityStore.open_existing(config.root).verify_receipt(receipt)
        mode = receipt.get("realization", {})
        if (mode.get("schema_version") != "px.current-release-realization/1.0" or mode.get("stage") != label
            or mode.get("source_freeze") != config.source_freeze_reference
            or mode.get("owner_command", {}).get("valid") is not True):
            raise AutomationBlocked("current stage lacks its authenticated realization owner")
    expected = {
        "campaign_id": config.candidate_id,
        "release_identity_sha256": identity.get("release_identity_sha256"),
        "source_product_digest": identity.get("source_product_digest"),
        "source_harness_digest": identity.get("source_harness_digest"),
    }
    for key, value in expected.items():
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value) and key != "campaign_id":
            raise AutomationBlocked(f"live release identity {key} is invalid")
        if receipt.get(key) != value:
            raise AutomationBlocked(f"{label} receipt {key} differs from release identity")
    artifact = receipt.get("artifact")
    if not isinstance(artifact, dict):
        raise AutomationBlocked(f"{label} receipt artifact binding is missing")
    if (
        _inside(config.root, _required(artifact, "path"), f"{label}.artifact")
        != config.artifact
        or artifact.get("sha256") != config.artifact_sha256
        or artifact.get("size") != config.artifact_size
    ):
        raise AutomationBlocked(f"{label} receipt artifact differs from the candidate")
    claim = receipt.get("claim_id")
    if label == "install" and claim is None:
        claim = receipt.get("install_claim_id")
    if claim != expected_claim_id:
        raise AutomationBlocked(f"{label} receipt claim differs from the release stage")
    expected_schema = (
        "px.release-stage-evidence/1.0"
        if label == "package"
        else "px.install-audit-denominator/1.0"
    )
    if receipt.get("schema_version") != expected_schema or receipt.get("valid") is not True:
        raise AutomationBlocked(f"{label} receipt is not valid canonical evidence")
    if label == "package":
        exact = {
            "stage": "package",
            "status": "passed",
            "attempt_count": 1,
            "artifact_mtime_ns": config.artifact_mtime_ns,
            "crc_clean": True,
            "unsafe_path_count": 0,
            "encrypted_count": 0,
            "symlink_count": 0,
            "artifact_unchanged": True,
            "artifact_rebuilt": current,
            "artifact_touched": current,
            "resource_count": 0,
            "active_processes": 0,
            "cleanup_failures": 0,
        }
        if any(receipt.get(key) != value for key, value in exact.items()):
            raise AutomationBlocked("package receipt contradicts the passed exact audit")
        entry_count = receipt.get("entry_count")
        if (
            not isinstance(entry_count, int)
            or entry_count <= 0
            or receipt.get("unique_entry_count") != entry_count
        ):
            raise AutomationBlocked("package receipt entry denominator is invalid")
    else:
        exact = {
            "install_claim_id": expected_claim_id,
            "exact_version_count": 1,
            "normalized_package_json_entries": receipt.get("normalized_package_json_entries") if current else 1,
            "missing": [],
            "extra": [],
            "mismatches": [],
            "crc_failures": [],
            "installed_symlinks_before": [],
            "installed_symlinks_after": [],
            "installed_tree_unchanged": True,
            "machine_mutated": current,
            "install_command_executed": current,
            "release_stage": "passed",
            "processing_phase": "installed",
            "resource_count": 0,
            "active_processes": 0,
            "cleanup_failures": 0,
            "audit_valid": True,
        }
        if any(receipt.get(key) != value for key, value in exact.items()):
            raise AutomationBlocked("install receipt contradicts the passed exact audit")
        count = receipt.get("installable_entry_count")
        before = receipt.get("tree_digest_before")
        if (
            not isinstance(count, int)
            or count <= 0
            or receipt.get("installed_file_count") != count
            or type(receipt.get("normalized_package_json_entries")) is not int
            or receipt["normalized_package_json_entries"] not in (0, 1)
            or receipt.get("verified_byte_identical_entries") != count - receipt["normalized_package_json_entries"]
            or receipt.get("tree_digest_after") != before
            or not isinstance(before, str)
            or not SHA256_RE.fullmatch(before)
        ):
            raise AutomationBlocked("install receipt denominator is invalid")
    return receipt


def validate_installed_summary(config: Config) -> dict[str, Any]:
    """Validate hash-bound installed evidence before downstream certification."""

    if not config.installed_summary.is_file() or config.installed_summary.is_symlink():
        raise AutomationBlocked("installed operational summary is missing")
    summary = _object(config.installed_summary)
    if summary.get("schema_version") != "px.installed-operational-run-summary/1.1":
        raise AutomationBlocked("installed operational summary schema must be 1.1")
    if summary.get("campaign_id") != config.candidate_id:
        raise AutomationBlocked("installed summary campaign differs from the candidate")
    release = _release(config)
    identity = release.get("identity")
    if not isinstance(identity, dict):
        raise AutomationBlocked("live release identity is missing")
    for key in (
        "release_identity_sha256", "source_product_digest", "source_harness_digest"
    ):
        expected = identity.get(key)
        if not isinstance(expected, str) or not SHA256_RE.fullmatch(expected):
            raise AutomationBlocked(f"live release identity {key} is invalid")
        if summary.get(key) != expected:
            raise AutomationBlocked(f"installed summary {key} differs from release identity")
    installed_claim = release.get("stages", {}).get("installed_operational", {}).get("claim_id")
    if (
        not isinstance(installed_claim, str)
        or summary.get("claim_id") != installed_claim
        or not installed_claim.startswith(
            f"release-stage:{config.candidate_id}:installed_operational:"
        )
    ):
        raise AutomationBlocked("installed summary claim is not candidate-bound")
    _iso_utc(summary.get("finished_utc"))
    for key, expected in {
        "all_passed": True,
        "retries": 0,
        "cross_platform_smokes_parallel": True,
        "windows_hosts_serialized": True,
    }.items():
        if summary.get(key) != expected:
            raise AutomationBlocked(f"installed summary {key} is not {expected!r}")
    artifact = summary.get("artifact")
    if not isinstance(artifact, dict):
        raise AutomationBlocked("installed summary artifact is invalid")
    artifact_path = _inside(config.root, _required(artifact, "path"), "artifact")
    if artifact_path != config.artifact or artifact.get("sha256") != config.artifact_sha256:
        raise AutomationBlocked("installed summary artifact identity differs")
    if artifact.get("size") != config.artifact_size:
        raise AutomationBlocked("installed summary artifact size differs")
    observed = config.artifact.stat()
    if (_sha256(config.artifact), observed.st_size, observed.st_mtime_ns) != (
        config.artifact_sha256, config.artifact_size, config.artifact_mtime_ns
    ):
        raise AutomationBlocked("immutable artifact changed during installed proof")
    stages = release.get("stages")
    if not isinstance(stages, dict):
        raise AutomationBlocked("live release stages are missing")
    package_claim = stages.get("package", {}).get("claim_id")
    install_claim = stages.get("install", {}).get("claim_id")
    if not isinstance(package_claim, str) or not isinstance(install_claim, str):
        raise AutomationBlocked("package/install release claims are missing")
    _validate_stage_receipt(
        config, summary.get("package_receipt"), label="package",
        identity=identity, expected_claim_id=package_claim,
    )
    _validate_stage_receipt(
        config, summary.get("install_receipt"), label="install",
        identity=identity, expected_claim_id=install_claim,
    )
    members = summary.get("members")
    expected_names = {
        "windows-exact-vsix-smoke",
        "ubuntu-exact-vsix-smoke",
        "exhaustive-installed-exact-vsix-host-walk",
    }
    if not isinstance(members, list) or len(members) != 3:
        raise AutomationBlocked("installed summary must contain exactly three members")
    by_name = {
        str(item.get("member")): item for item in members if isinstance(item, dict)
    }
    if set(by_name) != expected_names:
        raise AutomationBlocked("installed summary member set is incomplete")
    for name in expected_names:
        member = by_name[name]
        if member.get("exit_code") != 0 or member.get("artifact_unchanged") is not True:
            raise AutomationBlocked(f"installed member is not successful: {name}")
        if member.get("process_tree_closed_verified") is not True:
            raise AutomationBlocked(f"installed member process tree is not closed: {name}")
        _evidence_file(config, member.get("log"), f"{name}.log")
        _evidence_file(config, member.get("receipt"), f"{name}.receipt")
        if name != "exhaustive-installed-exact-vsix-host-walk":
            _evidence_file(
                config, member.get("process_lifecycle_receipt"),
                f"{name}.process_lifecycle_receipt",
            )
    exhaustive = by_name["exhaustive-installed-exact-vsix-host-walk"]
    for key, expected in {
        "terminal_state": "completed",
        "scope_complete": True,
        "operationally_complete": True,
        "issue_count": 0,
        "blocking_issue_count": 0,
        "host_error_count": 0,
        "profile_failure_count": 0,
        "workspace_reclaimed": True,
    }.items():
        if exhaustive.get(key) != expected:
            raise AutomationBlocked(f"exhaustive installed proof {key} is not {expected!r}")
    report_path = _evidence_file(config, exhaustive.get("report"), "exhaustive.report")
    receipt_path = _evidence_file(config, exhaustive.get("receipt"), "exhaustive.receipt")
    report = _object(report_path)
    receipt = _object(receipt_path)
    truth = report.get("status_truth", {})
    status = report.get("child_lifecycle", {}).get("operational_status", {})
    derived = {
        "terminal_state": truth.get("terminal_state"),
        "operationally_complete": truth.get("operationally_complete"),
        "issue_count": truth.get("summary", {}).get("issue_count"),
        "blocking_issue_count": truth.get("summary", {}).get("blocking_issue_count"),
        "scope_complete": status.get("scope_complete"),
        "process_tree_closed_verified": report.get("owner_lifecycle", {}).get(
            "process_tree_closed_verified"
        ),
        "workspace_reclaimed": report.get("cleanup", {}).get("reclaimed"),
        "artifact_unchanged": report.get("child_lifecycle", {}).get(
            "installed_artifact", {}
        ).get("unchanged_after_install"),
    }
    for key, value in derived.items():
        if exhaustive.get(key) != value:
            raise AutomationBlocked(f"exhaustive summary disagrees with report: {key}")
    if exhaustive.get("host_error_count") != _derived_count(receipt, "host_errors"):
        raise AutomationBlocked("exhaustive host error count disagrees with receipt")
    if exhaustive.get("profile_failure_count") != _derived_count(receipt, "profile_failures"):
        raise AutomationBlocked("exhaustive profile failure count disagrees with receipt")
    return summary


def _prepare_identity_manifest(config: Config) -> dict[str, Any]:
    """Freeze the exact Git-visible source and mutable-control path sets."""

    if config.identity_kind=="standalone_current_campaign":
        from runtime.release_repository_context import verify_source_anchor
        reference = config.source_freeze_reference
        if reference is None:
            raise AutomationBlocked("current identity requires a source-freeze reference")
        if config.identity_path_manifest!=config.root/reference["path"]:
            raise AutomationBlocked("current source input locator differs from native reference")
        verified=verify_source_anchor(config.root,reference,require_live=True)
        return {"identity_kind":config.identity_kind,"source_freeze":verified["reference"],"git_acceptance":{"state":"deferred_by_owner","satisfied":False}}
    from runtime.release_identity import _release_dirty_state

    if config.identity_path_manifest.exists():
        raise AutomationBlocked(
            f"identity path manifest already exists: {config.identity_path_manifest}"
        )
    dirty = _release_dirty_state(config.root)
    if dirty.get("classifier_errors"):
        raise AutomationBlocked("release source classification is invalid")
    def path_set(value: object, label: str) -> set[str]:
        if not isinstance(value, (list, tuple, set)):
            raise AutomationBlocked(f"release source {label} must be a path collection")
        result: set[str] = set()
        for path in value:
            if not isinstance(path, str) or not path:
                raise AutomationBlocked(f"release source {label} contains an invalid path")
            result.add(path)
        return result

    source_paths = sorted(path_set(dirty.get("blocking_paths", ()), "blocking_paths"), key=str.casefold)
    manifest_path = config.relative(config.identity_path_manifest)
    mutable_paths = sorted(
        path_set(dirty.get("mutable_control_paths", ()), "mutable_control_paths"),
        key=str.casefold,
    )
    if manifest_path not in mutable_paths:
        mutable_paths.append(manifest_path)
        mutable_paths.sort(key=str.casefold)
    if set(source_paths) & set(mutable_paths):
        raise AutomationBlocked("identity source and mutable path sets overlap")
    value = {
        "schema_version": "px.release-identity-path-manifest/1.0",
        "candidate_id": config.candidate_id,
        "paths": source_paths,
        "mutable_paths": mutable_paths,
    }
    _atomic_json(config.identity_path_manifest, value)
    return value


class SubprocessOwners:
    def __init__(self, config: Config, manager: Any | None = None):
        self.config = config
        if manager is None:
            from runtime.resource_lifecycle import ResourceManager

            manager = ResourceManager(
                config.root / ".agentic_engineering_os_px/resource-lifecycle/ledger.json",
                receipt_dir=config.root
                / ".agentic_engineering_os_px/resource-lifecycle/cleanup-receipts",
            )
        self.manager = manager

    def run(
        self, step: str, commands: tuple[tuple[str, ...], ...], *,
        admission_event_id: str | None = None, install_admission_event_id: str | None = None,
    ) -> Mapping[str, Any]:
        if self.config.identity_kind == "standalone_current_campaign":
            from runtime.release_process_custody import require_release_admission
            require_release_admission(self.config.root, admission_event_id, (
                ("read", str(self.config.root)), ("execute", "scripts"),
                ("write", str(self.config.log_root)),
            ))
            if step == "install":
                from runtime.release_source_identity import release_private_installation_relative
                require_release_admission(self.config.root, install_admission_event_id,
                    (("install", str(self.config.root / release_private_installation_relative(self.config.candidate_id))),))
        self.config.log_root.mkdir(parents=True, exist_ok=True)
        if step == "identity":
            _prepare_identity_manifest(self.config)
        environment = dict(os.environ)
        environment.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(self.config.root))
        if self.config.identity_kind == "standalone_current_campaign":
            if not admission_event_id:
                raise AutomationBlocked("current release owner requires a native admission event")
            environment["PX_RELEASE_ADMISSION_EVENT_ID"] = admission_event_id
            environment.pop("PX_RELEASE_INSTALL_ADMISSION_EVENT_ID", None)
            if install_admission_event_id:
                environment["PX_RELEASE_INSTALL_ADMISSION_EVENT_ID"] = install_admission_event_id
        evidence: list[dict[str, Any]] = []
        valid = True
        timeout_seconds = self.config.timeouts_seconds[step]
        deadline = time.monotonic() + timeout_seconds
        for index, argv in enumerate(commands, 1):
            suffix = "" if len(commands) == 1 else f"-{index:02d}"
            log = self.config.log_root / f"{self.config.evidence_prefix}-{step}{suffix}.log"
            if log.exists():
                raise AutomationBlocked(f"owner log already exists: {log}")
            started = time.monotonic()
            with log.open("x", encoding="utf-8", newline="\n") as stream:
                record, process = self.manager.spawn_owned_process(
                    list(argv),
                    cwd=self.config.root,
                    project_id="pacify-x",
                    run_id=self.config.candidate_id,
                    lane_id=f"{step}-{index:02d}",
                    creator="scripts.run_release_candidate",
                    ownership="supervised",
                    environment={
                        **environment,
                        "PX_RELEASE_OWNER_RUN_ID": self.config.candidate_id,
                        "PX_RELEASE_OWNER_LANE_ID": f"{step}-{index:02d}",
                    },
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    text=True,
                )
                remaining = max(0.0, deadline - time.monotonic())
                cleanup: dict[str, Any] | None = None
                owner_closed = False
                try:
                    returncode = process.wait(timeout=remaining)
                    completed_record = self.manager.complete_process(record.resource_id)
                    owner_closed = True
                    from runtime.resource_lifecycle import resource_status

                    post_resources = resource_status(
                        self.config.root
                        / ".agentic_engineering_os_px/resource-lifecycle/ledger.json"
                    )
                    if any(
                        post_resources.get(field) != 0
                        for field in (
                            "active_processes",
                            "active_paths",
                            "reclaimable_paths",
                            "cleanup_failures",
                        )
                    ):
                        raise AutomationBlocked(
                            f"owner resources did not close after exit: {step}"
                        )
                    lifecycle = {
                        "status": completed_record.status,
                        "run_state": completed_record.run_state,
                        "cleanup_result": completed_record.cleanup_result,
                        "process_tree_closed_verified": True,
                        "resource_status_after_exit": post_resources,
                    }
                except subprocess.TimeoutExpired as exc:
                    try:
                        receipt = self.manager.terminate_owned_process(record.resource_id)
                    except BaseException:
                        self.manager.settle_failed_launch(record.resource_id, exc)
                        raise AutomationBlocked(
                            f"owner exceeded its bounded deadline and cleanup remains unresolved: {step}; resource={record.resource_id}"
                        ) from exc
                    cleanup = {
                        "cleanup_id": receipt.cleanup_id,
                        "resources_reclaimed": receipt.resources_reclaimed,
                        "resources_failed": receipt.resources_failed,
                        "errors": list(receipt.errors),
                    }
                    if receipt.resources_failed or receipt.errors:
                        raise AutomationBlocked(
                            f"owner timeout cleanup did not close its process tree: {step}; resource={record.resource_id}; cleanup={receipt.cleanup_id}"
                        ) from exc
                    raise AutomationBlocked(
                        f"owner exceeded its {timeout_seconds}s bounded deadline: {step}; resource={record.resource_id}; cleanup={receipt.cleanup_id}"
                    ) from exc
                except BaseException as error:
                    if not owner_closed:
                        self.manager.settle_failed_launch(record.resource_id, error)
                    raise
            evidence.append({
                "exit_code": returncode,
                "log": self.config.relative(log),
                "log_sha256": _sha256(log),
                "resource_id": record.resource_id,
                "pid": record.pid,
                "timeout_seconds": timeout_seconds,
                "duration_seconds": round(time.monotonic() - started, 3),
                "lifecycle": lifecycle,
                "timeout_cleanup": cleanup,
            })
            if returncode != 0:
                valid = False
                break
        details = {
            "valid": valid,
            "commands": evidence,
        }
        if valid:
            self.verify(step)
        return details

    def verify(self, step: str) -> None:
        self.config = current_observed_configuration(self.config)
        if step in {"installed_operational", "card_reconcile", "preflight", "finalize"}:
            validate_installed_summary(self.config)
        release = _release(self.config)
        repair = _repair(self.config)
        phase = repair.get("phase")

        def phase_at_least(expected: str) -> bool:
            return (
                phase in PHASE_ORDER
                and PHASE_ORDER.index(str(phase)) >= PHASE_ORDER.index(expected)
            )

        if step == "archive_clear":
            valid = (
                release.get("campaign_id") == self.config.candidate_id
                and (
                    (
                        release.get("state") == "cleared"
                        and
                        release.get("apply_count") == 0
                        and release.get("active_claim") is None
                        and all(
                            row.get("status") == "pending"
                            for row in release.get("stages", {}).values()
                            if isinstance(row, dict)
                        )
                    )
                    or (
                        release.get("state") in {"active", "certified"}
                        and release.get("apply_count") == 1
                    )
                )
            )
        elif step == "reconcile":
            valid = (
                release.get("campaign_id") == self.config.candidate_id
                and release.get("state") in {"cleared", "active", "certified"}
                and phase_at_least("revision_reconciled")
            )
        elif step == "identity":
            valid = (
                release.get("campaign_id") == self.config.candidate_id
                and release.get("state") in {"active", "certified"}
                and release.get("apply_count") == 1
                and isinstance(release.get("identity"), dict)
            )
        elif step == "card_reconcile":
            from scripts.reconcile_unverified_operational_controls import (
                operational_reconciliation_status,
            )

            dag = _object(self.config.cohesion_dag)
            progress = dag.get("progress", {})
            operational = operational_reconciliation_status(
                self.config.root, self.config.installed_exhaustive_receipt
            )
            valid = (
                release.get("campaign_id") == self.config.candidate_id
                and release.get("state") in {"active", "certified"}
                and phase_at_least("installed_operational")
                and release.get("stages", {}).get("installed_operational", {}).get("status")
                == "passed"
                and progress.get("closed_source_or_proof_cards") == 37
                and progress.get("remaining_source_or_proof_cards") == 0
                and operational.get("valid") is True
            )
        elif step == "preflight":
            claim = release.get("active_claim")
            certify_status = release.get("stages", {}).get("certify", {}).get("status")
            valid = (
                certify_status == "passed"
                or (
                    certify_status == "claimed"
                    and isinstance(claim, dict)
                    and claim.get("stage") == "certify"
                )
            )
        else:
            stage = STAGE_AFTER[step]
            valid = release.get("stages", {}).get(stage, {}).get("status") == "passed"
            if step in PHASE_AFTER:
                valid = valid and phase_at_least(PHASE_AFTER[step])
            if step == "finalize":
                valid = valid and release.get("state") == "certified"
        if not valid:
            raise AutomationBlocked(f"owner exited zero without its postcondition: {step}")


def next_pending_step(config: Config, owners: OwnerRunner) -> str | None:
    """Return the sole step that may run, verifying all earlier postconditions."""

    if not config.automation_state.exists():
        return STEP_ORDER[0]
    value = _object(config.automation_state)
    if value.get("schema_version") != STATE_SCHEMA or value.get("candidate_id") != config.candidate_id:
        raise AutomationBlocked("automation state identity is invalid")
    from runtime.release_recovery import verify_journal_history
    verify_journal_history(config, value)
    steps = value.get("steps")
    if not isinstance(steps, dict):
        raise AutomationBlocked("automation state steps are invalid")
    for step in STEP_ORDER:
        record = steps.get(step)
        status = record.get("status") if isinstance(record, dict) else None
        if status == "passed":
            owners.verify(step)
            continue
        if status is not None:
            raise AutomationBlocked(
                f"owner {step} is {status}; no retry is allowed for this candidate"
            )
        later = STEP_ORDER[STEP_ORDER.index(step) + 1 :]
        if any(name in steps for name in later):
            raise AutomationBlocked("automation journal skips canonical order")
        return step
    return None


def execute_next(
    config: Config, owners: OwnerRunner, *, admission_event_id: str, gap_id: str,
    install_admission_event_id: str | None = None,
) -> dict[str, Any]:
    if config.identity_kind == "standalone_current_campaign" and config.automation_state.exists():
        journal_value = _object(config.automation_state)
        steps = journal_value.get("steps", {})
        interrupted = [
            step for step in STEP_ORDER
            if isinstance(steps.get(step), dict)
            and steps[step].get("status") in {"failed", "running"}
        ]
        if interrupted:
            if len(interrupted) != 1:
                raise AutomationBlocked("one failed or interrupted step is required for recovery")
            from runtime.release_recovery import prepare_resume, stage_config
            prepare_resume(config, admission_event_id=admission_event_id, gap_id=gap_id)
            recovered_step = interrupted[0]
            config = stage_config(config, recovered_step)
            if isinstance(owners, SubprocessOwners):
                owners.config = config
    step = next_pending_step(config, owners)
    if step is None:
        raise AutomationBlocked("candidate already has every step passed")
    journal = Journal(config)
    journal.start(step, admission_event_id=admission_event_id, gap_id=gap_id)
    try:
        if isinstance(owners, SubprocessOwners):
            details = dict(owners.run(step, config.owners[step], admission_event_id=admission_event_id,
                                     install_admission_event_id=install_admission_event_id))
        else:
            details = dict(owners.run(step, config.owners[step]))
        details.update(
            admission_event_id=admission_event_id,
            gap_id=gap_id,
            executed_step=step,
            install_admission_event_id=install_admission_event_id,
        )
        passed = details.get("valid") is True
    except Exception as exc:
        journal.finish(step, passed=False, details={
            "error": f"{type(exc).__name__}: {exc}",
            "admission_event_id": admission_event_id,
            "gap_id": gap_id,
            "executed_step": step,
        })
        raise
    journal.finish(step, passed=passed, details=details)
    if not passed:
        raise AutomationBlocked(f"owner failed and cannot be retried: {step}")
    return {
        "schema_version": "px.release-candidate-step-result/1.0",
        "candidate_id": config.candidate_id,
        "executed_step": step,
        "next_step": next_pending_step(config, owners),
        "admission_event_id": admission_event_id,
        "valid": True,
    }


class ReadOnlyOwners(SubprocessOwners):
    """Postcondition verifier that never constructs the resource manager."""

    def __init__(self, config: Config):
        self.config = config

    def run(
        self,
        step: str,
        commands: tuple[tuple[str, ...], ...],
        *,
        admission_event_id: str | None = None,
        install_admission_event_id: str | None = None,
    ) -> Mapping[str, Any]:
        _ = (step, commands, admission_event_id, install_admission_event_id)
        raise AutomationBlocked("read-only verifier cannot execute owners")

    def verify(self, step: str) -> None:
        super().verify(step)


class LedgerCampaignGovernance:
    """Open, close, and checkpoint one exact ledger session per campaign step."""

    def __init__(self, config: Config, gap_id: str):
        self.config = config
        self.gap_id = gap_id

    def _snapshot(self) -> dict[str, Any]:
        from runtime.operational_gap_ledger import read_snapshot

        return read_snapshot(self.config.root)

    def admit(self, step: str) -> dict[str, str]:
        from runtime.operational_gap_ledger import append_event

        snapshot = self._snapshot()
        checkpoint = snapshot.get("work_checkpoints", [])[-1]
        if checkpoint.get("active_gap_id") != self.gap_id:
            raise AutomationBlocked("campaign gap differs from the active checkpoint")
        session_id = (
            f"release-campaign:{self.config.evidence_prefix}:{step}:{uuid4().hex[:12]}"
        )
        expires = datetime.now(timezone.utc) + timedelta(
            seconds=self.config.timeouts_seconds[step] + 3600
        )
        current = self.config.identity_kind == "standalone_current_campaign"
        if current:
            from runtime.archive_io import reject_path_links
            reference = self.config.source_freeze_reference
            if type(reference) is not dict or set(reference) != {"path", "sha256"}:
                raise AutomationBlocked("current admission requires the exact source-freeze reference")
            reject_path_links(self.config.root / reference["path"])
            source = _inside(self.config.root, reference["path"], "source freeze")
            if not source.is_file() or _sha256(source) != reference["sha256"]:
                raise AutomationBlocked("current admission source-freeze bytes differ")
            writes = [self.config.root / ".agentic_engineering_os_px",
                      self.config.root / "registry", self.config.root / "evidence",
                      self.config.log_root, self.config.automation_state, *self.config.fresh_paths]
            if step == "package":
                writes += [self.config.artifact, self.config.root / "extension/SHA256SUMS.txt"]
            for output in writes:
                reject_path_links(output)
                _inside(self.config.root, output, "current stage output")
            effect_scopes = [
                {"effect": "read", "scope": [str(self.config.root.resolve())]},
                {"effect": "write", "scope": sorted({str(p.resolve()) for p in writes})},
                {"effect": "execute", "scope": [str((self.config.root / p).resolve())
                    for p in ("runtime", "scripts", "extension/scripts")] + [str(Path(sys.executable).resolve())]},
            ]
            from runtime.studio_authority import studio_authority_locator_environment
            effect_scopes[0]["scope"].append(studio_authority_locator_environment()["PX_STUDIO_KEY_ROOT"])
            if step == "package":
                import shutil
                node = shutil.which("node")
                if not node:
                    raise AutomationBlocked("current package admission requires native Node")
                effect_scopes[2]["scope"].append(str(Path(node).resolve()))
            if step == "install":
                stage_config = paired_stage_configuration(self.config)
                reject_path_links(stage_config.code_command)
                effect_scopes[0]["scope"].append(str(stage_config.code_command.parent))
                effect_scopes[2]["scope"].append(str(stage_config.code_command))
            evidence = [{"reference": self.config.relative(source), "sha256": reference["sha256"],
                "claim": "Current stage is admitted against these exact retained source-freeze bytes; artifact observations have separate authenticated stage receipts."}]
        else:
            effect_scopes = [
                {"effect": "read", "scope": [str(self.config.root.resolve())]},
                {"effect": "write", "scope": [str(self.config.root.resolve())]},
                {"effect": "execute", "scope": [str(self.config.root.resolve())]},
            ]
            evidence = [{"reference": self.config.relative(self.config.artifact),
                "artifact_sha256": self.config.artifact_sha256, "artifact_size": self.config.artifact_size,
                "claim": f"The campaign admission is bound to the exact immutable {self.config.candidate_id} VSIX bytes."}]
        event = append_event(
            self.config.root,
            "work_admitted",
            {
                "gap_id": self.gap_id,
                "checkpoint_event_id": checkpoint["event_id"],
                "session_id": session_id,
                "authority": (
                    f"Run the {self.config.candidate_id} {step} owner exactly once "
                    "inside the registered release campaign order."
                ),
                "effect_scopes": effect_scopes,
                "expected_effect": (
                    f"The {step} owner reaches its exact postcondition once and the "
                    "campaign advances only to the next registered stage."
                ),
                "rollback": (
                    "On failure retain terminal evidence, close owned resources, stop "
                    "the campaign, and do not replay the failed owner."
                ),
                "expires_utc": expires.isoformat().replace("+00:00", "Z"),
                "evidence": evidence,
            },
            actor="codex-primary:release-campaign-runner",
        )
        result = {
            "event_id": str(event["event_id"]),
            "session_id": session_id,
            "checkpoint_event_id": str(checkpoint["event_id"]),
        }
        if current and step == "install":
            from runtime.release_source_identity import release_private_installation_relative
            install_session = session_id + ":installation"
            try:
                install = append_event(self.config.root, "work_admitted", {
                    "gap_id": self.gap_id, "checkpoint_event_id": checkpoint["event_id"],
                    "session_id": install_session, "expires_utc": expires.isoformat(),
                    "parent_admission_event_id": event["event_id"],
                    "effect_scopes": [{"effect": "install", "scope": [str(self.config.root /
                        release_private_installation_relative(self.config.candidate_id))]}],
                    "authority": "Exactly one private candidate installation; separate single-effect authority.",
                    "expected_effect": "Create only the candidate's private extension/profile without replacing an existing installation.",
                    "rollback": "Retain the attempt and evidence on failure; no retry or deletion.",
                    "evidence": evidence}, actor="codex-primary:release-campaign-runner")
            except BaseException:
                append_event(self.config.root, "work_session_closed", {
                    "gap_id": self.gap_id, "session_id": session_id,
                    "admission_event_id": event["event_id"], "outcome": "cancelled", "evidence": evidence},
                    actor="codex-primary:release-campaign-runner")
                raise
            result.update(install_event_id=install["event_id"], install_session_id=install_session)
        return result

    def _state_evidence(self, step: str) -> list[dict[str, Any]]:
        if not self.config.automation_state.is_file():
            return []
        return [{
            "reference": self.config.relative(self.config.automation_state),
            "artifact_sha256": _sha256(self.config.automation_state),
            "artifact_size": self.config.automation_state.stat().st_size,
            "claim": f"The append-only candidate journal records the sole {step} terminal result.",
        }]

    def settle(self, step: str, admission: Mapping[str, str], *, passed: bool) -> dict[str, str]:
        from runtime.operational_gap_ledger import append_event

        evidence = self._state_evidence(step)
        if admission.get("install_event_id"):
            append_event(self.config.root, "work_session_closed", {
                "gap_id": self.gap_id, "session_id": admission["install_session_id"],
                "admission_event_id": admission["install_event_id"],
                "outcome": "completed" if passed else "cancelled", "evidence": evidence},
                actor="codex-primary:release-campaign-runner")
        closure = append_event(
            self.config.root,
            "work_session_closed",
            {
                "gap_id": self.gap_id,
                "session_id": admission["session_id"],
                "admission_event_id": admission["event_id"],
                "outcome": "completed" if passed else "cancelled",
                "reason": (
                    f"{self.config.candidate_id} {step} passed its exact postcondition once."
                    if passed else
                    f"{self.config.candidate_id} {step} terminated without a passing postcondition; downstream stages were not run."
                ),
                "evidence": evidence,
            },
            actor="codex-primary:release-campaign-runner",
        )
        snapshot = self._snapshot()
        prior = snapshot.get("work_checkpoints", [])[-1]
        cards = snapshot.get("cards", {})
        card = cards.get(self.gap_id, {})
        prior_sequence = int(prior.get("sequence") or 0)
        newly = sorted(
            gap_id for gap_id, value in cards.items()
            if int(value.get("discovery_sequence") or 0) > prior_sequence
        )
        unresolved = sorted(
            gap_id for gap_id in newly
            if gap_id != self.gap_id
            and cards[gap_id].get("current_state") not in {"closed", "superseded"}
        )
        checkpoint = append_event(
            self.config.root,
            "work_checkpoint",
            {
                "active_gap_id": self.gap_id,
                "previous_checkpoint_event_id": prior["event_id"],
                "learned": (
                    f"{self.config.candidate_id} {step} passed exactly once; the campaign runner will continue in registered order."
                    if passed else
                    f"{self.config.candidate_id} {step} failed once; the candidate is terminal and downstream stages remain unexecuted."
                ),
                "next_action": card.get("next_action"),
                "newly_discovered_gap_ids": newly,
                "unresolved_branch_gap_ids": unresolved,
                "evidence": evidence,
            },
            actor="codex-primary:release-campaign-runner",
        )
        return {
            "closure_event_id": str(closure["event_id"]),
            "checkpoint_event_id": str(checkpoint["event_id"]),
        }


def execute_all(
    config: Config,
    owners: OwnerRunner,
    *,
    gap_id: str,
    report_path: Path,
    governance: Any | None = None,
) -> dict[str, Any]:
    """Run every remaining owner once and retain one aggregate campaign report."""

    report_path = _inside(config.root, report_path, "campaign_report")
    if report_path.exists():
        raise AutomationBlocked(f"campaign report already exists: {report_path}")
    if governance is None:
        governance = LedgerCampaignGovernance(config, gap_id)
    started = _now()
    stages: list[dict[str, Any]] = []
    failure: str | None = None
    while True:
        step = next_pending_step(config, owners)
        if step is None:
            break
        print(json.dumps({"campaign_progress": "started", "step": step}), flush=True)
        step_started = time.monotonic()
        try:
            admission = governance.admit(step)
        except Exception as exc:
            failure = f"{type(exc).__name__}: {exc}"
            stages.append({
                "step": step,
                "passed": False,
                "duration_seconds": round(time.monotonic() - step_started, 3),
                "admission_event_id": None,
                "closure_event_id": None,
                "checkpoint_event_id": None,
                "outcome": None,
                "error": failure,
            })
            partial = {
                "schema_version": "px.release-candidate-campaign-report/1.0",
                "candidate_id": config.candidate_id,
                "started_utc": started,
                "finished_utc": _now(),
                "valid": False,
                "completed_stage_count": 0,
                "stage_count": len(STEP_ORDER),
                "stages": stages,
                "failure": failure,
            }
            _atomic_json(report_path, partial)
            print(json.dumps({
                "campaign_progress": "failed",
                "step": step,
                "report": config.relative(report_path),
            }), flush=True)
            return partial
        passed = False
        outcome: dict[str, Any] | None = None
        try:
            outcome = execute_next(
                config,
                owners,
                admission_event_id=admission["event_id"],
                gap_id=gap_id,
                install_admission_event_id=admission.get("install_event_id"),
            )
            passed = outcome.get("valid") is True
            if not passed:
                failure = f"owner returned a non-passing result: {step}"
        except Exception as exc:  # retain the single terminal failure in the report
            failure = f"{type(exc).__name__}: {exc}"
        settlement = governance.settle(step, admission, passed=passed)
        stages.append({
            "step": step,
            "passed": passed,
            "duration_seconds": round(time.monotonic() - step_started, 3),
            "admission_event_id": admission["event_id"],
            **settlement,
            "outcome": outcome,
            "error": failure,
        })
        partial = {
            "schema_version": "px.release-candidate-campaign-report/1.0",
            "candidate_id": config.candidate_id,
            "started_utc": started,
            "finished_utc": _now() if failure else None,
            "valid": failure is None and len(stages) == len(STEP_ORDER),
            "completed_stage_count": sum(1 for item in stages if item["passed"]),
            "stage_count": len(STEP_ORDER),
            "stages": stages,
            "failure": failure,
        }
        _atomic_json(report_path, partial)
        print(json.dumps({"campaign_progress": "passed" if passed else "failed", "step": step, "report": config.relative(report_path)}), flush=True)
        if failure or not passed:
            return partial
    result = {
        "schema_version": "px.release-candidate-campaign-report/1.0",
        "candidate_id": config.candidate_id,
        "started_utc": started,
        "finished_utc": _now(),
        "valid": len(stages) == len(STEP_ORDER),
        "completed_stage_count": len(stages),
        "stage_count": len(STEP_ORDER),
        "stages": stages,
        "failure": None,
    }
    _atomic_json(report_path, result)
    return result


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--config", type=Path, required=True)
    mode = result.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--execute-next", action="store_true")
    mode.add_argument("--execute-all", action="store_true")
    result.add_argument("--confirm-candidate")
    result.add_argument("--gap-id")
    result.add_argument("--admission-event-id")
    result.add_argument("--install-admission-event-id")
    result.add_argument("--campaign-report", type=Path)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        config = Config.load(args.config.resolve(strict=True))
        if not args.check and not args.execute_next and not args.execute_all:
            print(json.dumps(plan(config), indent=2))
            return 0
        if args.check:
            report = readiness(config)
            if report["valid"]:
                report["next_step"] = next_pending_step(config, ReadOnlyOwners(config))
            print(json.dumps(report, indent=2))
            return 0 if report["valid"] else 1
        if args.confirm_candidate != config.candidate_id:
            raise AutomationBlocked(
                "execution requires --confirm-candidate equal to candidate_id"
            )
        if not str(args.gap_id or "").strip():
            raise AutomationBlocked("execution requires --gap-id")
        if args.execute_all:
            if args.admission_event_id:
                raise AutomationBlocked("--execute-all creates its own per-stage admissions")
            if args.campaign_report is None:
                raise AutomationBlocked("--execute-all requires --campaign-report")
            report = readiness(config)
            if report["valid"] is not True:
                print(json.dumps(report, indent=2))
                return 1
            outcome = execute_all(
                config,
                SubprocessOwners(config),
                gap_id=args.gap_id,
                report_path=args.campaign_report,
            )
            print(json.dumps(outcome, indent=2))
            return 0 if outcome["valid"] else 1
        if not str(args.admission_event_id or "").strip():
            raise AutomationBlocked("--execute-next requires --gap-id and --admission-event-id")
        report = readiness(config)
        if report["valid"] is not True:
            print(json.dumps(report, indent=2))
            return 1
        outcome = execute_next(
            config, SubprocessOwners(config), gap_id=args.gap_id,
            admission_event_id=args.admission_event_id,
            install_admission_event_id=args.install_admission_event_id,
        )
        print(json.dumps(outcome, indent=2))
        return 0
    except (AutomationBlocked, OSError, ValueError, json.JSONDecodeError) as exc:
        print(
            json.dumps(
                {"valid": False, "errors": [f"{type(exc).__name__}: {exc}"]},
                indent=2,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
