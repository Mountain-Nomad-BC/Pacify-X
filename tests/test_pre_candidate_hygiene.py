from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from scripts.pre_candidate_hygiene import (
    _cleared_preidentity_predecessor,
    _is_preserved_evidence_reparse,
    _source_invalid_active_predecessor,
    _terminal_predecessor_intentionally_stale,
    cleanup_targets,
    quarantine,
    validate_quarantine,
)
from scripts.pre_candidate_hygiene import HygieneError
import pytest


def test_recoverable_quarantine_reparse_points_remain_preserved_evidence(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    retained = root / ".quarantine/run/external-temp/pytest-of-user/pytest-current"
    outside = root / "runtime/current"
    assert _is_preserved_evidence_reparse(root, retained)
    assert not _is_preserved_evidence_reparse(root, outside)


def test_quarantine_reparse_classification_uses_link_location_not_target(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    retained = root / ".quarantine/run/pytest-current"
    escaped_target = tmp_path / "former-temp/pytest-0"
    with patch("scripts.pre_candidate_hygiene.os.path.abspath", side_effect=lambda value: str(value)):
        assert _is_preserved_evidence_reparse(root, retained)
        assert not _is_preserved_evidence_reparse(root, escaped_target)


def test_cleared_preidentity_predecessor_requires_exact_supersedable_state() -> None:
    from runtime.release_campaign import STAGES

    campaign_id = "candidate-final135"
    release = {
        "schema_version": "px.release-campaign-status/1.0",
        "valid": True,
        "campaign_id": campaign_id,
        "repair_campaign_id": "repair12",
        "state": "cleared",
        "apply_count": 0,
        "identity": None,
        "active_claim": None,
        "pre_identity_reconciliation_successor": False,
        "stages": {
            name: {"status": "pending", "claim_id": None} for name in STAGES
        },
    }

    assert _cleared_preidentity_predecessor(release, campaign_id)
    assert not _cleared_preidentity_predecessor(release, "another-campaign")
    release["apply_count"] = 1
    assert not _cleared_preidentity_predecessor(release, campaign_id)
    release["apply_count"] = 0
    release["pre_identity_reconciliation_successor"] = True
    assert not _cleared_preidentity_predecessor(release, campaign_id)


def test_source_invalid_active_predecessor_requires_exact_retained_pass_prefix() -> None:
    names = (
        "sections",
        "full_profile",
        "validate",
        "package",
        "install",
        "installed_operational",
        "certify",
    )
    campaign_id = "candidate-final131"
    release = {
        "valid": True,
        "campaign_id": campaign_id,
        "state": "active",
        "apply_count": 1,
        "identity": {"release_identity_sha256": "a" * 64},
        "active_claim": None,
        "stages": {
            name: {"status": "passed" if index < 4 else "pending"}
            for index, name in enumerate(names)
        },
    }
    invalid_source = {"valid": False, "errors": ["source identity changed"]}

    assert _source_invalid_active_predecessor(
        release, invalid_source, campaign_id
    )
    assert not _source_invalid_active_predecessor(
        release, {"valid": True, "errors": []}, campaign_id
    )
    release["active_claim"] = {"claim_id": "live"}
    assert not _source_invalid_active_predecessor(
        release, invalid_source, campaign_id
    )
    release["active_claim"] = None
    release["stages"]["validate"]["status"] = "failed"
    assert not _source_invalid_active_predecessor(
        release, invalid_source, campaign_id
    )


def test_preserved_evidence_reparse_is_explained_but_product_reparse_is_not(
    tmp_path: Path,
) -> None:
    root = tmp_path / "repo"

    assert _is_preserved_evidence_reparse(
        root,
        root / ".agentic_engineering_os_px/diagnostics/retained-workspaces/link",
    )
    assert not _is_preserved_evidence_reparse(root, root / "runtime/link")


def test_exact_terminal_predecessor_accepts_only_intact_stale_group_receipts() -> None:
    passed_stale = {"group": "passed-before-change", "passed": True, "fresh": False, "current": False}
    assert _terminal_predecessor_intentionally_stale(True, [passed_stale])
    assert not _terminal_predecessor_intentionally_stale(False, [passed_stale])

    for row in (
        {"group": "failed-predecessor", "passed": False, "fresh": False, "current": False},
        {"group": "missing-receipt", "passed": None, "fresh": False, "current": False},
        {"group": "corrupt-receipt", "passed": False, "fresh": False, "current": False},
        {"group": "stale-index-only", "passed": True, "fresh": True, "current": False},
        {"group": "still-current", "passed": True, "fresh": False, "current": True},
    ):
        assert not _terminal_predecessor_intentionally_stale(True, [row])

    assert _terminal_predecessor_intentionally_stale(
        True,
        [{"section": "testing-governance", "passed": True, "fresh": False, "current": False}],
        identity_key="section",
    )
    assert not _terminal_predecessor_intentionally_stale(
        True,
        [{"section": "unpassed-section", "passed": False, "fresh": False, "current": False}],
        identity_key="section",
    )


def test_cleanup_denominator_preserves_durable_tmp_evidence_and_release_custody(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    (root / ".tmp/audit_walks_plans").mkdir(parents=True)
    (root / ".tmp/ledger-payloads").mkdir()
    (root / ".tmp/pytest-repair").mkdir()
    (root / ".pytest_cache").mkdir()
    (temp / "pacify-x-final111-proof").mkdir(parents=True)
    (temp / "pacify-x-release-wheelhouse-0.7.0-final68").mkdir()
    monkeypatch.setenv("TEMP", str(temp))

    targets, preserved = cleanup_targets(root)
    displays = {item["display_path"] for item in targets}

    assert ".tmp/pytest-repair" in displays
    assert ".pytest_cache" in displays
    assert str(temp / "pacify-x-final111-proof") in displays
    assert ".tmp/audit_walks_plans" not in displays
    assert ".tmp/ledger-payloads" not in displays
    assert any("release-wheelhouse" in item["path"] for item in preserved)


def test_release_resume_pytest_basetemps_are_quarantined_with_reparse_points(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    temp.mkdir()
    monkeypatch.setenv("TEMP", str(temp))
    target = tmp_path / "fixture-target"
    target.mkdir()
    workspace_paths = (
        ".agentic_engineering_os_px/runtime-core/release/resume-development/integration-test-workspace",
        ".agentic_engineering_os_px/runtime-core/release/resume-development/integration-regression-workspace",
    )
    for relative in workspace_paths:
        workspace = root / relative
        workspace.mkdir(parents=True)
        (workspace / "retained.txt").write_text(relative, encoding="utf-8")
        (workspace / "pytest-current").symlink_to(target, target_is_directory=True)

    targets, _ = cleanup_targets(root)
    target_rows = {
        row["display_path"]: row for row in targets
        if row["display_path"] in workspace_paths
    }

    assert set(target_rows) == set(workspace_paths)
    assert all(
        row["classification"] == "DISPOSABLE_CERTIFICATION_TRANSIENT"
        and row["owner"] == "release-resume-integration-test-owner"
        for row in target_rows.values()
    )

    manifest = Path("evidence/release/pre-candidate-quarantine-manifest.json")
    receipt = quarantine(
        root,
        manifest,
        run_id="release-resume-basetemp",
        expected_target_paths=[row["path"] for row in targets],
    )

    assert receipt["valid"] is True
    for relative in workspace_paths:
        destination = (
            root / ".quarantine/release-resume-basetemp/workspace" / relative
        )
        link = destination / "pytest-current"
        assert not (root / relative).exists()
        assert (destination / "retained.txt").read_text(encoding="utf-8") == relative
        assert link.is_symlink()
        assert link.resolve() == target

    with patch(
        "runtime.resource_lifecycle.resource_status",
        return_value={
            "valid": True,
            "active_processes": 0,
            "active_paths": 0,
            "cleanup_failures": 0,
        },
    ):
        validation = validate_quarantine(root, manifest)
    assert validation["valid"] is True


def test_cleanup_discovers_nested_generated_roots_and_preserves_extension_dist(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    nested_cache = root / "docs/architecture/tools/__pycache__"
    nested_cache.mkdir(parents=True)
    (nested_cache / "build_atlas.pyc").write_bytes(b"generated")
    (root / ".ruff_cache/0.16.3").mkdir(parents=True)
    (root / "extension/dist").mkdir(parents=True)
    (root / "extension/dist/package.vsix").write_bytes(b"release")
    temp.mkdir()
    monkeypatch.setenv("TEMP", str(temp))

    targets, _ = cleanup_targets(root)
    displays = {item["display_path"] for item in targets}

    assert "docs/architecture/tools/__pycache__" in displays
    assert ".ruff_cache" in displays
    assert "extension/dist" not in displays


def test_quarantine_rejects_target_drift_from_assessed_denominator(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    temp.mkdir()
    monkeypatch.setenv("TEMP", str(temp))
    cache = root / ".ruff_cache"
    cache.mkdir(parents=True)
    expected, _ = cleanup_targets(root)
    (root / "nested/__pycache__").mkdir(parents=True)

    with pytest.raises(HygieneError, match="denominator changed"):
        quarantine(
            root,
            Path("evidence/release/quarantine.json"),
            run_id="drift",
            expected_target_paths=[item["path"] for item in expected],
        )

    assert cache.is_dir()
    assert not (root / ".quarantine/drift").exists()


def test_quarantine_is_recoverable_hash_bound_and_validated_before_delete(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    cache = root / ".pytest_cache/v/cache"
    cache.mkdir(parents=True)
    (cache / "nodeids").write_text("[]", encoding="utf-8")
    external = temp / "pacify-x-pytest-owned"
    external.mkdir(parents=True)
    (external / "result.txt").write_text("passed", encoding="utf-8")
    monkeypatch.setenv("TEMP", str(temp))
    manifest = Path("evidence/release/pre-candidate-quarantine-manifest.json")

    receipt = quarantine(root, manifest, run_id="unit-hygiene")

    assert receipt["valid"] is True
    assert not (root / ".pytest_cache").exists()
    assert not external.exists()
    assert (root / ".quarantine/unit-hygiene/workspace/.pytest_cache").is_dir()
    assert (root / ".quarantine/unit-hygiene/external-temp/pacify-x-pytest-owned").is_dir()
    with patch(
        "runtime.resource_lifecycle.resource_status",
        return_value={
            "valid": True,
            "active_processes": 0,
            "active_paths": 0,
            "cleanup_failures": 0,
        },
    ):
        validation = validate_quarantine(root, manifest)
    assert validation["valid"] is True
    assert validation["all_items_no_longer_needed"] is True
    assert validation["hard_delete_authorized_by_user"] is False
    persisted = json.loads((root / manifest).read_text(encoding="utf-8"))
    assert len(persisted["records"][0]["evidence"]["tree_sha256"]) == 64


def test_quarantine_validation_rejects_restored_original(
    tmp_path: Path, monkeypatch,
) -> None:
    root = tmp_path / "repo"
    temp = tmp_path / "system-temp"
    target = root / ".pytest_cache"
    target.mkdir(parents=True)
    monkeypatch.setenv("TEMP", str(temp))
    temp.mkdir()
    manifest = Path("evidence/release/pre-candidate-quarantine-manifest.json")
    quarantine(root, manifest, run_id="unit-hygiene")
    target.mkdir()

    with patch(
        "runtime.resource_lifecycle.resource_status",
        return_value={
            "valid": True,
            "active_processes": 0,
            "active_paths": 0,
            "cleanup_failures": 0,
        },
    ):
        validation = validate_quarantine(root, manifest)
    assert validation["valid"] is False
    assert any("original target still exists" in error for error in validation["errors"])


def test_resume_does_not_replace_mismatching_before_evidence(tmp_path, monkeypatch):
    from scripts import pre_candidate_hygiene as owner

    root = tmp_path / "repo"
    destination = root / ".quarantine/interrupted/workspace/.pytest_cache"
    destination.mkdir(parents=True)
    retained = destination / "evidence.txt"
    retained.write_text("original retained image", encoding="utf-8")
    before = owner._tree_evidence(destination)
    retained.write_text("changed retained image", encoding="utf-8")
    manifest = Path("evidence/release/interrupted.json")
    (root / manifest).parent.mkdir(parents=True)
    receipt = {
        "schema_version": owner.MANIFEST_SCHEMA,
        "run_id": "interrupted", "workspace": str(root.resolve()), "valid": False,
        "records": [{"path": str(root / ".pytest_cache"),
                     "quarantined_path": destination.relative_to(root).as_posix(),
                     "cleanup_result": "started", "evidence": before}],
    }
    (root / manifest).write_text(json.dumps(receipt), encoding="utf-8")
    monkeypatch.setattr(owner, "cleanup_targets", lambda _: ([], []))
    with pytest.raises(HygieneError, match="evidence.*differs|differs.*evidence"):
        quarantine(root, manifest, run_id="interrupted", resume=True)
    persisted = json.loads((root / manifest).read_text(encoding="utf-8"))
    assert persisted["records"][0]["evidence"] == before
    assert persisted["valid"] is False
    assert retained.read_text(encoding="utf-8") == "changed retained image"
    retained.write_text("original retained image", encoding="utf-8")
    recovered = quarantine(root, manifest, run_id="interrupted", resume=True)
    assert recovered["valid"] is True
    assert recovered["records"][0]["evidence"] == before


# --- PX-OS-1067 planned-mode artifact-identity regression (handoff §2 Option B)

def _stub_projections(monkeypatch, *, lineage_valid: bool = True) -> None:
    """Make assess() read synthetic-current projections without live probes."""
    from scripts import pre_candidate_hygiene as mod

    monkeypatch.setattr(mod, "cleanup_targets", lambda _root: ([], []))
    monkeypatch.setattr(mod, "_git", lambda *_a, **_k: "0" * 40)
    import runtime.release_artifacts as ra
    import runtime.release_audit as ru
    import runtime.release_campaign as rc
    import runtime.resource_lifecycle as rl
    import runtime.verification_status as vs
    import runtime.test_profiles as tp

    monkeypatch.setattr(ra, "classify_tree", lambda _root: {"valid": True, "product_valid": True})
    monkeypatch.setattr(ru, "audit_generated_artifact_hygiene", lambda _root: {"passed": True})
    monkeypatch.setattr(rl, "resource_status", lambda _path: {
        "active_processes": 0, "active_paths": 0, "cleanup_failures": 0,
    })
    monkeypatch.setattr(rc, "release_campaign_status", lambda _root, verify_source=False: {
        "valid": True, "campaign_id": "pred", "state": "cleared",
        "apply_count": 0, "identity": None, "active_claim": None,
        "stages": {},
    })
    monkeypatch.setattr(vs, "group_status", lambda _root, historical_index=False: {"valid": True, "groups": []})
    monkeypatch.setattr(tp, "section_status", lambda _root: {"valid": True, "sections": []})
    # Pin lineage: assess() calls into run_release_stage_owner.already_established_
    # successor via importlib; stub it through the try/except boundary instead.
    from scripts import run_release_stage_owner as rso

    monkeypatch.setattr(rso, "already_established_successor", lambda *_a, **_k: lineage_valid)


def test_already_established_successor_accepts_active_source_valid_identity(tmp_path, monkeypatch) -> None:
    from types import SimpleNamespace
    from scripts import run_release_stage_owner as owner
    from runtime.release_campaign import STAGES

    root = tmp_path
    config = SimpleNamespace(
        root=root,
        candidate_id="candidate-093ah",
        predecessor_id="candidate-093ag",
    )
    state = {
        "campaign_id": "candidate-093ah",
        "state": "active",
        "apply_count": 1,
        "identity": {"release_identity_sha256": "fixture"},
        "active_claim": None,
        "stages": {name: {"status": "pending"} for name in STAGES},
        "supersedes": {
            "campaign_id": "candidate-093ag",
            "archive": "evidence/release/failed-093ag.json",
            "archive_sha256": "fixture-archive",
        },
    }
    monkeypatch.setattr(owner, "_valid_supersession_archive", lambda *_args: True)
    monkeypatch.setattr(owner, "_archive_binding", lambda *_args: "fixture-archive")
    monkeypatch.setattr(
        "runtime.release_campaign.release_campaign_status",
        lambda *_args, **_kwargs: {"valid": True},
    )

    assert owner.already_established_successor(config, state) is True


def test_planned_mode_defers_artifact_identity(tmp_path, monkeypatch) -> None:
    """sha256='' size=0 with the artifact absent → deferred (null), gate READY."""
    from scripts import pre_candidate_hygiene as mod

    _stub_projections(monkeypatch)
    report = mod.assess(
        tmp_path,
        predecessor_campaign_id="pred",
        artifact=Path("extension/dist/pacify-x-vscode-0.9.3.vsix"),
        artifact_sha256="",
        artifact_size=0,
        candidate_campaign_id="cand",
    )
    identity = report["release_artifact_identity_result"]
    assert identity["planned"] is True
    assert identity["valid"] is None
    assert identity["sha256"] is None and identity["size"] is None
    assert report["assertions"]["release_artifact_identity_valid"] is None
    assert report["final_readiness_decision"] == "READY_FOR_SUCCESSOR"
    assert report["valid"] is True


def test_issued_mode_still_requires_exact_identity(tmp_path, monkeypatch) -> None:
    """Non-planned invocations keep the exact-bytes requirement (no regression)."""
    from scripts import pre_candidate_hygiene as mod

    _stub_projections(monkeypatch)
    artifact = tmp_path / "extension" / "dist" / "artifact.vsix"
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_bytes(b"payload")
    report = mod.assess(
        tmp_path,
        predecessor_campaign_id="pred",
        artifact=artifact,
        artifact_sha256="deadbeef",  # wrong hash on purpose
        artifact_size=len(b"payload"),
        candidate_campaign_id=None,
    )
    assert report["assertions"]["release_artifact_identity_valid"] is False
    assert report["final_readiness_decision"] == "BLOCKED"
    assert report["valid"] is False
