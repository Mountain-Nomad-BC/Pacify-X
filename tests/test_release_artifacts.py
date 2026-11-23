from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import pytest

from runtime.release_artifacts import (
    classify_tree,
    derived_custody_match,
    materialize_release_source,
    verify_frozen_product,
)
from runtime.release_campaign import (
    ReleaseCampaignBlocked,
    _sha,
    _validate,
    apply_release_identity,
    claim_release_stage,
    clear_release_identity,
    finish_release_stage,
    release_orphaned_release_stage_claim,
    rewind_consumed_cleared_release_campaign_repair,
    rewind_failed_release_campaign_repair,
    rewind_invalid_active_release_campaign_repair,
    rewind_invalid_release_identity_reconciliation,
    supersede_invalid_active_release_campaign,
    supersede_invalid_release_identity,
)


ROOT = Path(__file__).parents[1]
RETAINED_REJECTED_VSIX = (
    "evidence/release/rejected-marketplace-upload/"
    "pacify-x-vscode-0.6.87-c412addf-rejected-license-path.vsix"
)
# Explicit manifest-selected references, independent of materializer discovery.
# OWNER-FRESH-VALIDATION-001 forbids inheriting historical acceptance claims;
# these retained package inputs remain reference/rollback data only.
DECLARED_PACKAGED_EVIDENCE = (
    "evidence/archive-catalog.json",
    "evidence/capability-mining-receipt.json",
    "evidence/contract-disposition-receipt.json",
    "evidence/corpus-intake-receipt.json",
    "evidence/domain-reference-receipt.json",
    "evidence/external-source-admission-receipt.json",
    "evidence/process-audit-intake-receipt.json",
    "evidence/source-intake-receipt.json",
    "evidence/source-migration-receipt.json",
    "evidence/source-corpus-completeness.json",
    "evidence/bundles/archive-custody-20260803/manifest.json",
    "evidence/bundles/archive-custody-20260803/complete_file_inventory.jsonl",
)


def _minimal_tree() -> Path:
    root = Path(tempfile.mkdtemp()) / "framework"
    (root / "policies").mkdir(parents=True)
    shutil.copy2(
        ROOT / "policies/release-artifact-policy.json",
        root / "policies/release-artifact-policy.json",
    )
    (root / "runtime").mkdir()
    (root / "runtime/module.py").write_text("VALUE = 1\n", encoding="utf-8")
    return root


def test_product_digest_is_deterministic_and_detects_mutation() -> None:
    root = _minimal_tree()
    first = classify_tree(root)
    second = classify_tree(root)
    assert first["valid"] and first["product_digest"] == second["product_digest"]
    (root / "runtime/module.py").write_text("VALUE = 2\n", encoding="utf-8")
    assert not verify_frozen_product(root, first)["valid"]


def test_python_version_pin_is_hashed_as_product_input() -> None:
    root = _minimal_tree()
    pin = root / ".python-version"
    pin.write_text("3.14.10\n", encoding="utf-8")

    result = classify_tree(root)

    assert result["valid"], result["errors"]
    record = next(
        item
        for item in result["product_records"]
        if item["path"] == ".python-version"
    )
    assert record["sha256"] == hashlib.sha256(pin.read_bytes()).hexdigest()


def test_unclassified_root_file_fails_closed() -> None:
    root = _minimal_tree()
    (root / "mystery.bin").write_bytes(b"unknown")
    result = classify_tree(root)
    assert not result["valid"]
    assert any("unclassified" in item for item in result["errors"])


def test_executable_payload_cannot_hide_in_evidence() -> None:
    root = _minimal_tree()
    (root / "evidence").mkdir()
    (root / "evidence/hidden.py").write_text("print('hidden')\n", encoding="utf-8")
    result = classify_tree(root)
    assert not result["valid"]
    assert result["product_valid"]
    assert any("evidence payload" in item for item in result["errors"])


def test_standard_sha256sums_manifest_is_admitted_as_non_executable_evidence() -> None:
    root = _minimal_tree()
    (root / "evidence").mkdir()
    manifest = root / "evidence/audit/SHA256SUMS"
    manifest.parent.mkdir()
    manifest.write_text(f"{'a' * 64}  receipt.json\n", encoding="utf-8")

    result = classify_tree(root)

    record = next(
        item
        for item in result["records"]
        if item["path"] == "evidence/audit/SHA256SUMS"
    )
    assert result["valid"], result["errors"]
    assert record["classification"] == "evidence_output"
    assert record["sha256"] is None


def test_only_evidence_change_does_not_change_product_digest() -> None:
    root = _minimal_tree()
    (root / "evidence").mkdir()
    evidence = root / "evidence/result.json"
    evidence.write_text("{}\n", encoding="utf-8")
    first = classify_tree(root)
    evidence.write_text('{"changed":true}\n', encoding="utf-8")
    second = classify_tree(root)
    assert first["product_digest"] == second["product_digest"]


def test_live_test_orchestration_lock_is_control_output_not_product() -> None:
    root = _minimal_tree()
    lock = root / ".agentic_engineering_os_px/test-evidence/.test-orchestration.lock"
    lock.parent.mkdir(parents=True)
    lock.write_text('{"owner":"active-test-profile"}\n', encoding="utf-8")

    result = classify_tree(root)

    record = next(
        item
        for item in result["records"]
        if item["path"] == lock.relative_to(root).as_posix()
    )
    assert result["valid"], result["errors"]
    assert record["classification"] == "control_output"
    assert record["sha256"] is None


def test_host_local_probe_and_lock_recovery_receipts_are_excluded_from_release() -> (
    None
):
    root = _minimal_tree()
    paths = (
        ".px/mcp-runtime-probe.json",
        "registry/.lock-recovery-receipts/.operational-gap-ledger.lock/receipt.json",
    )
    for relative in paths:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("C:" + "/Users/LocalOwner/runtime-state\n", encoding="utf-8")

    result = classify_tree(root)
    record_paths = {item["path"] for item in result["records"]}
    product_paths = {item["path"] for item in result["product_records"]}

    assert result["valid"], result["errors"]
    assert not (record_paths & set(paths))
    assert not (product_paths & set(paths))


def test_project_local_focused_test_custody_is_excluded_from_release() -> None:
    root = _minimal_tree()
    generated = root / ".agentic_engineering_os_px/focused-temp/pytest/generated.py"
    generated.parent.mkdir(parents=True)
    generated.write_text("raise RuntimeError('test-only')\n", encoding="utf-8")

    result = classify_tree(root)

    assert result["valid"], result["errors"]
    assert generated.relative_to(root).as_posix() not in {
        item["path"] for item in result["records"]
    }


def test_project_quarantine_is_retained_custody_outside_release_source() -> None:
    root = _minimal_tree()
    quarantined = root / ".quarantine/run/workspace/runtime/__pycache__/owner.pyc"
    quarantined.parent.mkdir(parents=True)
    quarantined.write_bytes(b"retained transient bytes")
    nested_control = root / ".quarantine/run/external-temp/job/state.json"
    nested_control.parent.mkdir(parents=True)
    nested_control.write_text('{"retained":true}\n', encoding="utf-8")

    result = classify_tree(root)
    record_paths = {item["path"] for item in result["records"]}

    assert result["valid"], result["errors"]
    assert quarantined.relative_to(root).as_posix() not in record_paths
    assert nested_control.relative_to(root).as_posix() not in record_paths


def test_native_atlas_profile_is_pruned_but_its_reviewed_evidence_remains() -> None:
    root = _minimal_tree()
    run = root / "docs/architecture/evidence/obsidian-native-live-3"
    profile_payload = run / "profile/Code Cache/js/executable-cache"
    profile_payload.parent.mkdir(parents=True)
    profile_payload.write_bytes(b"unclassified application cache")
    receipt = run / "obsidian_native_qa.json"
    receipt.write_text('{"passed":true}\n', encoding="utf-8")
    screenshot = run / "global-graph.png"
    screenshot.write_bytes(b"png evidence")
    neighboring_evidence = run / "profile-report.json"
    neighboring_evidence.write_text('{"retained":true}\n', encoding="utf-8")

    result = classify_tree(root)
    records = {item["path"]: item for item in result["records"]}

    assert result["valid"], result["errors"]
    assert profile_payload.relative_to(root).as_posix() not in records
    for retained in (receipt, screenshot, neighboring_evidence):
        relative = retained.relative_to(root).as_posix()
        assert records[relative]["classification"] == "evidence_output"


def test_governance_and_receipt_progress_cannot_mutate_frozen_product_identity() -> (
    None
):
    root = _minimal_tree()
    controls = {
        ".agentic_engineering_os_px/admission-payloads/release-stage.json": '{"effect":"execute"}\n',
        ".agentic_engineering_os_px/cleanup-receipts/cleanup.json": '{"status":"closed"}\n',
        ".agentic_engineering_os_px/export-resources.json": '{"active":0}\n',
        ".agentic_engineering_os_px/export-resources.json.lock": '{"owner":"none"}\n',
        ".agentic_engineering_os_px/processing-order/final-stage.json": '{"state":"pending"}\n',
        ".agentic_engineering_os_px/processing-order/repair-campaign.json": '{"phase":"repair_frozen"}\n',
        ".agentic_engineering_os_px/processing-order/release-identity.json": '{"state":"cleared"}\n',
        ".agentic_engineering_os_px/test-evidence/sections/testing-governance.json": '{"passed":true}\n',
        ".agentic_engineering_os_px/test-evidence/groups/core-a-f.json": '{"passed":true}\n',
        ".agentic_engineering_os_px/resource-lifecycle/cleanup-receipts/process.json": '{"status":"exited"}\n',
        "extension/SHA256SUMS.txt": "old  dist/package.vsix\n",
        "registry/.operational-gap-ledger.lock": '{"owner":"one"}\n',
        "registry/completion_status.json": '{"complete":false}\n',
        "registry/operational_gap_ledger.head.json": '{"sequence":1}\n',
    }
    for relative, content in controls.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    frozen = classify_tree(root)
    for relative in controls:
        path = root / relative
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    current = classify_tree(root)
    assert frozen["valid"] and current["valid"]
    assert frozen["product_digest"] == current["product_digest"]
    records = {item["path"]: item for item in current["records"]}
    for relative in (
        ".agentic_engineering_os_px/admission-payloads/release-stage.json",
        ".agentic_engineering_os_px/cleanup-receipts/cleanup.json",
        ".agentic_engineering_os_px/export-resources.json",
        ".agentic_engineering_os_px/export-resources.json.lock",
        ".agentic_engineering_os_px/processing-order/final-stage.json",
        ".agentic_engineering_os_px/processing-order/repair-campaign.json",
        ".agentic_engineering_os_px/processing-order/release-identity.json",
        ".agentic_engineering_os_px/test-evidence/sections/testing-governance.json",
        "extension/SHA256SUMS.txt",
        "registry/.operational-gap-ledger.lock",
        "registry/completion_status.json",
        "registry/operational_gap_ledger.head.json",
    ):
        record = records[relative]
        assert record["classification"] == "control_output"
        assert record["sha256"] is None


def test_full_profile_completion_projection_cannot_fail_a_passing_stage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _minimal_tree()
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")
    completion = root / "registry/completion_status.json"
    completion.parent.mkdir(parents=True)
    completion.write_text('{"complete":false}\n', encoding="utf-8")
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )

    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="completion-control-output")
    _write_release_repair_state(root, "revision_reconciled")
    apply_release_identity(root)
    sections = claim_release_stage(root, "sections")
    finish_release_stage(
        root, stage="sections", claim_id=sections["claim_id"], passed=True
    )
    _write_release_repair_state(root, "sections_current")
    full_profile = claim_release_stage(root, "full_profile")

    completion.write_text('{"complete":true}\n', encoding="utf-8")
    finished = finish_release_stage(
        root,
        stage="full_profile",
        claim_id=full_profile["claim_id"],
        passed=True,
    )

    assert finished["valid"] is True
    assert finished["state"] == "active"
    assert finished["stages"]["full_profile"]["status"] == "passed"


def test_invalid_active_campaign_with_passed_stages_is_archived_before_successor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _minimal_tree()
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )
    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="active-before-defect")
    _write_release_repair_state(root, "revision_reconciled")
    apply_release_identity(root)
    sections = claim_release_stage(root, "sections")
    finish_release_stage(
        root, stage="sections", claim_id=sections["claim_id"], passed=True
    )

    (root / "runtime/module.py").write_text("VALUE = 2\n", encoding="utf-8")
    _write_release_repair_state(root, "repair_frozen")
    superseded = supersede_invalid_active_release_campaign(
        root,
        campaign_id="active-after-defect",
        reason="focused pre-package source defect",
    )

    assert superseded["state"] == "cleared"
    assert superseded["apply_count"] == 0
    archive = root / superseded["superseded_archive"]
    retained = __import__("json").loads(archive.read_text(encoding="utf-8"))
    assert retained["campaign_state"]["campaign_id"] == "active-before-defect"
    assert retained["campaign_state"]["stages"]["sections"]["status"] == "passed"


def test_failed_stage_rewinds_only_from_its_exact_repair_phase(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _minimal_tree()
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )
    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="failed-stage")
    _write_release_repair_state(root, "revision_reconciled")
    apply_release_identity(root)
    claim = claim_release_stage(root, "sections")
    finish_release_stage(
        root, stage="sections", claim_id=claim["claim_id"], passed=False
    )

    rewind = rewind_failed_release_campaign_repair(root)

    assert rewind["valid"] is True
    assert rewind["failed_stage"] == "sections"
    assert rewind["prior_phase"] == "revision_reconciled"
    assert rewind["phase"] == "repair_frozen"


def test_invalid_active_passed_prefix_rewinds_only_from_its_exact_repair_phase(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _minimal_tree()
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )
    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="active-passed-prefix")
    _write_release_repair_state(root, "revision_reconciled")
    apply_release_identity(root)
    sections = claim_release_stage(root, "sections")
    finish_release_stage(
        root, stage="sections", claim_id=sections["claim_id"], passed=True
    )
    _write_release_repair_state(root, "sections_current")
    (root / "runtime/module.py").write_text("VALUE = 2\n", encoding="utf-8")

    rewind = rewind_invalid_active_release_campaign_repair(root)

    assert rewind["valid"] is True
    assert rewind["last_passed_stage"] == "sections"
    assert rewind["next_pending_stage"] == "full_profile"
    assert rewind["prior_phase"] == "sections_current"
    assert rewind["phase"] == "repair_frozen"
    assert rewind["source_verification_errors"]

    _write_release_repair_state(root, "validated")
    with pytest.raises(ReleaseCampaignBlocked, match="exact repair phase"):
        rewind_invalid_active_release_campaign_repair(root)


def _write_release_repair_state(root: Path, phase: str) -> None:
    policy_path = root / "policies/rev1xx-validation.json"
    current_repair_id = (json.loads(policy_path.read_text(encoding="utf-8"))["campaign_id"]
                         if policy_path.is_file() else "repair-exact")
    campaign = root / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    campaign.parent.mkdir(parents=True, exist_ok=True)
    campaign.write_text(
        '{"schema_version":"px.repair-campaign/1.0",'
        f'"campaign_id":"{current_repair_id}","phase":"{phase}",'
        '"intake_open":false,"unresolved":[]}\n',
        encoding="utf-8",
    )


def test_consumed_cleared_campaign_rewinds_only_reconciled_repair() -> None:
    root = _minimal_tree()
    _write_release_repair_state(root, "repair_frozen")
    clear_release_identity(root, campaign_id="unused-cleared")
    _write_release_repair_state(root, "revision_reconciled")

    result = rewind_consumed_cleared_release_campaign_repair(root)

    assert result["valid"] is True
    assert result["campaign_id"] == "unused-cleared"
    assert result["phase"] == "repair_frozen"


def test_real_classifier_is_stable_across_identity_apply_and_invalid_supersession(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _minimal_tree()
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )
    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="identity-invalid")
    before_apply = classify_tree(root)
    _write_release_repair_state(root, "revision_reconciled")
    applied = apply_release_identity(root)
    after_apply = classify_tree(root)
    assert applied["valid"] is True
    assert applied["apply_count"] == 1
    assert before_apply["product_digest"] == after_apply["product_digest"]
    identity_record = next(
        item
        for item in after_apply["records"]
        if item["path"]
        == ".agentic_engineering_os_px/processing-order/release-identity.json"
    )
    assert identity_record["classification"] == "control_output"
    assert identity_record["sha256"] is None

    _write_release_repair_state(root, "repair_frozen")
    with pytest.raises(
        ReleaseCampaignBlocked, match="coherent release identity cannot be superseded"
    ):
        supersede_invalid_release_identity(
            root,
            campaign_id="identity-must-not-replace-valid",
            reason="invalid attempt to replace a coherent identity",
        )

    _write_release_repair_state(root, "revision_reconciled")
    (root / "runtime/module.py").write_text("VALUE = 2\n", encoding="utf-8")
    rewind = rewind_invalid_release_identity_reconciliation(root)
    assert rewind["valid"] is True
    assert rewind["phase"] == "repair_frozen"
    superseded = supersede_invalid_release_identity(
        root,
        campaign_id="identity-corrected",
        reason="focused source-drift recovery",
    )
    assert superseded["state"] == "cleared"
    assert superseded["apply_count"] == 0
    archive = root / superseded["superseded_archive"]
    retained = __import__("json").loads(archive.read_text(encoding="utf-8"))
    assert retained["campaign_state"]["campaign_id"] == "identity-invalid"
    assert retained["campaign_state"]["apply_count"] == 1
    _write_release_repair_state(root, "revision_reconciled")
    corrected = apply_release_identity(root)
    assert corrected["valid"] is True
    assert corrected["campaign_id"] == "identity-corrected"
    assert corrected["apply_count"] == 1


def test_current_product_tree_identity_apply_is_a_fixed_point(tmp_path: Path) -> None:
    root = tmp_path / "current-product-source"
    receipt = materialize_release_source(ROOT, root)
    assert receipt["valid"], receipt
    _write_release_repair_state(root, "repair")
    clear_release_identity(root, campaign_id="exact-current-product")
    cleared = classify_tree(root)
    assert cleared["valid"] and cleared["product_valid"], cleared["errors"]
    _write_release_repair_state(root, "revision_reconciled")
    # The materialized tree carries the current-campaign validation policy, so
    # identity apply requires a verified native source anchor. Build the exact
    # anchor through the source-freeze producer after the campaign-state writes
    # settle, so the live tree matches the anchor at verification time.
    from runtime.source_freeze import freeze_source

    freeze = freeze_source(
        root, freeze_id="exact-current-product", current_campaign=True
    )
    receipt_path = root / freeze.receipt["receipt_path"]
    source_anchor = {
        "path": freeze.receipt["receipt_path"],
        "sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
    }
    applied = apply_release_identity(root, source_freeze_reference=source_anchor)
    active = classify_tree(root)
    assert active["valid"] and active["product_valid"], active["errors"]
    assert applied["valid"] is True
    assert applied["apply_count"] == 1
    before_records = {row["path"]: row for row in cleared["product_records"]}
    after_records = {row["path"]: row for row in active["product_records"]}
    changed_records = {
        path: (before_records.get(path), after_records.get(path))
        for path in before_records.keys() | after_records.keys()
        if before_records.get(path) != after_records.get(path)
    }
    assert applied["identity"]["source_product_digest"] == cleared["product_digest"], (
        changed_records
    )
    assert active["product_digest"] == cleared["product_digest"]
    assert active["harness_digest"] == cleared["harness_digest"]


def test_control_output_prefix_does_not_hide_neighboring_product_source() -> None:
    root = _minimal_tree()
    source = root / ".agentic_engineering_os_px/test-evidence-contract.py"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text("VALUE = 1\n", encoding="utf-8")
    frozen = classify_tree(root)
    source.write_text("VALUE = 2\n", encoding="utf-8")
    current = classify_tree(root)
    record = next(
        item
        for item in current["records"]
        if item["path"] == source.relative_to(root).as_posix()
    )
    assert record["classification"] == "product_input"
    assert frozen["product_digest"] != current["product_digest"]


def test_retained_wal_transaction_custody_is_control_output() -> None:
    root = _minimal_tree()
    first = classify_tree(root)
    journal = root / ".agentic_engineering_os_px/wal/cohesion/committed/tx/manifest.json"
    journal.parent.mkdir(parents=True)
    journal.write_text('{"state":"committed"}\n', encoding="utf-8")
    second = classify_tree(root)
    record = next(
        item
        for item in second["records"]
        if item["path"] == journal.relative_to(root).as_posix()
    )
    assert second["valid"], second["errors"]
    assert record["classification"] == "control_output"
    assert first["product_digest"] == second["product_digest"]


def test_declared_custody_namespace_is_non_product_and_unhashed() -> None:
    """A declared custody namespace is dispositioned, not hashed, and stays visible."""

    root = _minimal_tree()
    custody = root / ".px/skills/example-skill/memory/stats.json"
    custody.parent.mkdir(parents=True)
    custody.write_text('{"record_count":0}\n', encoding="utf-8")
    first = classify_tree(root)
    record = next(
        item
        for item in first["records"]
        if item["path"] == ".px/skills/example-skill/memory/stats.json"
    )
    assert first["valid"], first["errors"]
    # Explicit disposition, still present in the inventory...
    assert record["classification"] == "derived_custody"
    assert record["sha256"] is None
    # ...and it cannot move the governed product digest.
    custody.write_text('{"record_count":99}\n', encoding="utf-8")
    second = classify_tree(root)
    assert second["valid"], second["errors"]
    assert first["product_digest"] == second["product_digest"]


def test_custody_namespace_matches_each_declared_shape() -> None:
    """Positive matches for every declared custody namespace."""

    root = _minimal_tree()
    for relative in (
        ".px/skills/example-skill/memory/usage.jsonl",
        "orchestration/workflows/build-minimum-package/memory/stats.json",
        "providers/agency_agents/agents/reviewer/memory/stats.json",
    ):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("{}\n", encoding="utf-8")
    result = classify_tree(root)
    assert result["valid"], result["errors"]
    by_path = {item["path"]: item for item in result["records"]}
    for relative in (
        ".px/skills/example-skill/memory/usage.jsonl",
        "orchestration/workflows/build-minimum-package/memory/stats.json",
        "providers/agency_agents/agents/reviewer/memory/stats.json",
    ):
        assert by_path[relative]["classification"] == "derived_custody"


def test_custody_namespace_is_shape_anchored_not_component_matched() -> None:
    """A directory merely named `memory` outside the declared shape is never caught."""

    root = _minimal_tree()
    # Same trailing name, different depth and ancestry: must stay product source.
    for relative in (
        "contracts/memory/usage-record.schema.json",
        "runtime/memory/client.py",
        ".px/skills/memory/body.md",
        ".px/memory/aggregate.json",
    ):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("{}\n", encoding="utf-8")
    result = classify_tree(root)
    assert result["valid"], result["errors"]
    by_path = {item["path"]: item for item in result["records"]}
    for relative in (
        "contracts/memory/usage-record.schema.json",
        "runtime/memory/client.py",
        ".px/skills/memory/body.md",
        ".px/memory/aggregate.json",
    ):
        assert by_path[relative]["classification"] == "product_input", relative


def test_custody_namespace_requires_the_custody_directory_itself() -> None:
    """Sibling content of a custody directory remains governed product source."""

    root = _minimal_tree()
    body = root / ".px/skills/example-skill/SKILL.md"
    body.parent.mkdir(parents=True)
    body.write_text("---\nname: example-skill\n---\n# Body\n", encoding="utf-8")
    result = classify_tree(root)
    record = next(
        item
        for item in result["records"]
        if item["path"] == ".px/skills/example-skill/SKILL.md"
    )
    assert record["classification"] == "product_input"
    assert record["sha256"] is not None


def test_a_custody_file_inside_a_custody_directory_is_matched_at_depth() -> None:
    """Matching is depth-anchored: the file must live inside the custody directory."""

    namespaces = ((".px", "skills", "*", "memory"),)
    assert derived_custody_match(".px/skills/one/memory/stats.json", namespaces)
    assert derived_custody_match(".px/skills/one/memory/deep/nested.json", namespaces)
    # The custody directory itself and anything shallower must not match.
    assert not derived_custody_match(".px/skills/one/memory", namespaces)
    assert not derived_custody_match(".px/skills/memory/stats.json", namespaces)
    assert not derived_custody_match(".px/skills/one/other/stats.json", namespaces)
    assert not derived_custody_match("memory/stats.json", namespaces)
    # An unrelated same-named directory is never matched.
    assert not derived_custody_match("contracts/memory/usage.schema.json", namespaces)


def test_an_empty_custody_denominator_matches_nothing() -> None:
    """No declared namespaces means strict prefix behaviour, not a wildcard."""

    assert not derived_custody_match(".px/skills/one/memory/stats.json", ())


def test_nested_evidence_is_not_a_product_input() -> None:
    root = _minimal_tree()
    evidence = root / "runtime/evidence/result.json"
    evidence.parent.mkdir()
    evidence.write_text("{}\n", encoding="utf-8")
    first = classify_tree(root)
    record = next(
        item
        for item in first["records"]
        if item["path"] == "runtime/evidence/result.json"
    )
    evidence.write_text('{"changed":true}\n', encoding="utf-8")
    second = classify_tree(root)
    assert first["valid"] and second["valid"]
    assert record["classification"] == "evidence_output"
    assert first["product_digest"] == second["product_digest"]


def test_junit_xml_is_an_admitted_non_executable_evidence_format() -> None:
    root = _minimal_tree()
    report = root / "evidence/release-runs/example/full-tests.junit.xml"
    report.parent.mkdir(parents=True)
    report.write_text(
        '<testsuites tests="1" failures="0" errors="0" skipped="0" />\n',
        encoding="utf-8",
    )
    result = classify_tree(root)
    assert result["valid"], result["errors"]


def test_ndjson_progress_is_an_admitted_non_executable_evidence_format() -> None:
    root = _minimal_tree()
    report = root / "evidence/operational-walk/profile-progress.ndjson"
    report.parent.mkdir(parents=True)
    report.write_text('{"phase":"running"}\n', encoding="utf-8")
    result = classify_tree(root)
    assert result["valid"], result["errors"]


def test_setuptools_egg_info_is_generated_intermediate_not_product() -> None:
    root = _minimal_tree()
    first = classify_tree(root)
    metadata = root / "engineering_loop_bootstrap.egg-info/PKG-INFO"
    metadata.parent.mkdir()
    metadata.write_text("Metadata-Version: 2.4\n", encoding="utf-8")
    second = classify_tree(root)
    record = next(
        item for item in second["records"] if item["path"].endswith("PKG-INFO")
    )
    assert second["valid"], second["errors"]
    assert record["classification"] == "generated_intermediate"
    assert first["product_digest"] == second["product_digest"]


def test_git_metadata_is_excluded_retained_custody_not_product() -> None:
    root = _minimal_tree()
    first = classify_tree(root)
    metadata = root / ".git/objects/example"
    metadata.parent.mkdir(parents=True)
    metadata.write_text("git metadata\n", encoding="utf-8")
    second = classify_tree(root)
    assert second["valid"], second["errors"]
    assert not any(item["path"].startswith(".git/") for item in second["records"])
    assert first["product_digest"] == second["product_digest"]


def test_px_native_skills_are_product_and_nested_dependencies_are_pruned() -> None:
    root = _minimal_tree()
    native = root / ".px/skills/example/SKILL.md"
    native.parent.mkdir(parents=True)
    native.write_text("# Example\n", encoding="utf-8")
    dependency = root / "extension/node_modules/example/dist/index.js"
    dependency.parent.mkdir(parents=True)
    dependency.write_text("generated dependency\n", encoding="utf-8")
    result = classify_tree(root)
    assert result["valid"], result["errors"]
    assert any(
        item["path"] == ".px/skills/example/SKILL.md"
        and item["classification"] == "product_input"
        for item in result["records"]
    )
    assert not any(
        item["path"].startswith("extension/node_modules/") for item in result["records"]
    )


def test_materialized_release_source_is_bounded_and_complete() -> None:
    with tempfile.TemporaryDirectory() as directory:
        destination = Path(directory) / "source"
        receipt = materialize_release_source(
            ROOT,
            destination,
            extra_paths=("policies/rev1xx-validation.json",),
        )

        assert receipt["valid"]
        assert receipt["copied_bytes"] < 256 * 1024 * 1024
        assert receipt["declared_evidence_file_count"] == len(
            DECLARED_PACKAGED_EVIDENCE
        )
        for relative in DECLARED_PACKAGED_EVIDENCE:
            assert (destination / relative).read_bytes() == (
                ROOT / relative
            ).read_bytes()
        assert (destination / "pyproject.toml").read_bytes() == (
            ROOT / "pyproject.toml"
        ).read_bytes()
        assert (destination / "runtime/release_artifacts.py").is_file()
        assert (destination / "policies/rev1xx-validation.json").is_file()
        validation = json.loads(
            (destination / "policies/rev1xx-validation.json").read_text(encoding="utf-8")
        )
        assert validation["historical_evidence_role"] == "reference_and_rollback_only"
        assert "fresh_execution_evidence" in validation["required_checks"]
        assert "previous_certification_inherited" in validation["prohibited_claims"]
        assert not (destination / "registry/operational_gap_ledger.jsonl").exists()
        assert not (
            destination / "registry/operational_gap_ledger.snapshot.json"
        ).exists()
        assert not (destination / "registry/operational_gap_ledger.head.json").exists()


def test_materialized_release_source_rejects_existing_destination() -> None:
    with tempfile.TemporaryDirectory() as directory:
        destination = Path(directory) / "source"
        destination.mkdir()
        with pytest.raises(FileExistsError, match="already exists"):
            materialize_release_source(ROOT, destination)


def test_materialized_release_source_rejects_path_traversal() -> None:
    with tempfile.TemporaryDirectory() as directory:
        with pytest.raises(ValueError, match="unsafe release fixture path"):
            materialize_release_source(
                ROOT,
                Path(directory) / "source",
                extra_paths=("../outside",),
            )


def test_materialization_rejects_post_classification_byte_change(tmp_path, monkeypatch):
    import runtime.release_artifacts as owner

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    classify = owner.classify_tree

    def changed(path):
        result = classify(path)
        (path / "runtime/module.py").write_text("VALUE = 2\n")
        return result

    monkeypatch.setattr(owner, "classify_tree", changed)
    output = tmp_path / "copy"
    with pytest.raises(ValueError, match="changed after classification"):
        owner.materialize_release_source(root, output)
    assert not (output / "runtime/module.py").exists()


def test_classification_policy_hash_uses_the_decoded_image(monkeypatch):
    import hashlib
    import runtime.input_files as inputs

    root = _minimal_tree()
    policy = root / "policies/release-artifact-policy.json"
    original = policy.read_bytes()
    reader = inputs.read_file_image
    calls = []

    def counted(path, info, **kwargs):
        raw = reader(path, info, **kwargs)
        if path == policy:
            calls.append(path)
        return raw

    monkeypatch.setattr(inputs, "read_file_image", counted)
    result = classify_tree(root)
    assert (
        result["valid"]
        and result["policy_sha256"] == hashlib.sha256(original).hexdigest()
    )
    assert len(calls) == 1


@pytest.mark.parametrize(
    "raw",
    [
        b'{"control_output_paths": ["../escape"]}',
        b'{"control_output_prefixes": ["registry/deltas"]}',
        b'{"control_output_paths": [], "control_output_paths": ["x"]}',
        b'{"control_output_paths": true}',
    ],
)
def test_shared_policy_decoder_refuses_ambiguous_controls(raw):
    from runtime.release_artifacts import decode_release_policy

    with pytest.raises(ValueError):
        decode_release_policy(raw)


def test_materialization_reports_acquired_product_and_extra_bytes(tmp_path):
    import hashlib
    import stat

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    (root / "evidence").mkdir()
    (root / "evidence/extra.json").write_text('{"evidence":true}')
    destination = tmp_path / "copy"
    result = materialize_release_source(
        root, destination, extra_paths=["evidence/extra.json"]
    )
    assert result["valid"]
    records = {row["path"]: row for row in result["copied_records"]}
    for relative, row in records.items():
        raw = (destination / relative).read_bytes()
        assert row["sha256"] == hashlib.sha256(raw).hexdigest() and row["size"] == len(
            raw
        )
        assert raw == (root / relative).read_bytes()
    assert records["runtime/module.py"]["scope"] == "product_input"
    assert records["evidence/extra.json"]["scope"] == "declared_evidence_or_extra"
    assert stat.S_IMODE(
        (destination / "runtime/module.py").stat().st_mode
    ) == stat.S_IMODE((root / "runtime/module.py").stat().st_mode)


def test_materialization_rejects_original_linked_source_root(tmp_path):
    import os

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    linked = tmp_path / "linked"
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(root), str(linked))
    else:
        linked.symlink_to(root, target_is_directory=True)
    with pytest.raises(ValueError):
        materialize_release_source(linked, tmp_path / "copy")


def test_materialization_verifies_destination_and_retains_partial_receipt(
    tmp_path, monkeypatch
):
    import os

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    destination = tmp_path / "copy"
    original = os.chmod

    def corrupt(path, mode, *args, **kwargs):
        result = original(path, mode, *args, **kwargs)
        if Path(path) == destination / "runtime/module.py":
            Path(path).write_bytes(b"corrupt")
        return result

    monkeypatch.setattr(os, "chmod", corrupt)
    with pytest.raises(ValueError, match="destination") as caught:
        materialize_release_source(root, destination)
    receipt = caught.value.materialization_receipt
    assert receipt["publication_state"] == "partial"
    assert "runtime/module.py" in receipt["created_paths"]
    assert not any(
        row["path"] == "runtime/module.py" for row in receipt["copied_records"]
    )


def test_retained_rejected_artifact_is_exact_control_and_not_exported(tmp_path):
    root = _minimal_tree()
    artifact = root / RETAINED_REJECTED_VSIX
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"retained synthetic failed upload")
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    result = classify_tree(root)
    assert result["valid"], result["errors"]
    record = next(
        row for row in result["records"] if row["path"] == RETAINED_REJECTED_VSIX
    )
    assert record["classification"] == "control_output"
    destination = tmp_path / "export"
    copied = materialize_release_source(root, destination)
    assert copied["valid"]
    assert not (destination / RETAINED_REJECTED_VSIX).exists()
    assert artifact.read_bytes() == b"retained synthetic failed upload"


@pytest.mark.parametrize(
    "name",
    [
        "neighbor.vsix",
        "pacify-x-vscode-0.6.87-c412addf-rejected-license-path-extra.vsix",
    ],
)
def test_retained_artifact_disposition_does_not_admit_neighboring_binary(name):
    root = _minimal_tree()
    artifact = root / Path(RETAINED_REJECTED_VSIX).parent / name
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(b"unapproved")
    result = classify_tree(root)
    assert not result["valid"]
    assert any("unapproved evidence payload" in error for error in result["errors"])


def test_materialization_cost_fixture(tmp_path):
    import cProfile
    import io
    import pstats

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    for number in range(500):
        path = (
            root / "runtime" / f"group-{number // 20}" / "nested" / f"file-{number}.py"
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("VALUE = 1\n")
    profile = cProfile.Profile()
    profile.enable()
    result = materialize_release_source(root, tmp_path / "copy")
    profile.disable()
    assert result["valid"] and result["file_count"] == 503
    output = io.StringIO()
    pstats.Stats(profile, stream=output).strip_dirs().sort_stats(
        "cumulative"
    ).print_stats(25)
    print(output.getvalue())


def test_materialization_rejects_same_bytes_on_different_named_file(
    tmp_path, monkeypatch
):
    import os

    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    target = tmp_path / "copy"
    output = target / "runtime/module.py"
    detached = target / "runtime/detached-fixture.py"
    original_open = Path.open
    original_chmod = os.chmod

    def opened(path, mode="r", *args, **kwargs):
        if path == output and mode == "x+b":
            # Fault injection provides a real different handle, as would a
            # pathname replacement. Both files hold identical bytes at check.
            return original_open(detached, mode, *args, **kwargs)
        return original_open(path, mode, *args, **kwargs)

    def named_copy(path, mode, *args, **kwargs):
        if Path(path) == output:
            output.write_bytes(detached.read_bytes())
        return original_chmod(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opened)
    monkeypatch.setattr(os, "chmod", named_copy)
    with pytest.raises(ValueError, match="destination") as caught:
        materialize_release_source(root, target)
    assert output.read_bytes() == detached.read_bytes()
    receipt = caught.value.materialization_receipt
    assert "runtime/module.py" in receipt["created_paths"]
    assert not any(
        row["path"] == "runtime/module.py" for row in receipt["copied_records"]
    )


@pytest.mark.parametrize("failure", ["short_write", "close"])
def test_materialization_write_failure_retains_uncommitted_path(
    tmp_path, monkeypatch, failure
):
    root = _minimal_tree()
    (root / "pyproject.toml").write_text("[tool.setuptools]\ndata-files = {}\n")
    target = tmp_path / "copy"
    output = target / "runtime/module.py"
    original_open = Path.open

    class FaultStream:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            self.stream.__enter__()
            return self

        def __exit__(self, *args):
            result = self.stream.__exit__(*args)
            if failure == "close" and args[0] is None:
                raise OSError("injected close failure")
            return result

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def write(self, raw):
            return self.stream.write(raw[:-1] if failure == "short_write" else raw)

    def opened(path, mode="r", *args, **kwargs):
        stream = original_open(path, mode, *args, **kwargs)
        return FaultStream(stream) if path == output and mode == "x+b" else stream

    monkeypatch.setattr(Path, "open", opened)
    with pytest.raises(OSError, match="write|close") as caught:
        materialize_release_source(root, target)
    receipt = caught.value.materialization_receipt
    assert receipt["publication_state"] == "partial"
    assert "runtime/module.py" in receipt["created_paths"]
    assert not any(
        row["path"] == "runtime/module.py" for row in receipt["copied_records"]
    )
def _orphanable_campaign() -> dict:
    """One active campaign whose first stage is claimed and whose source drifted.

    Mirrors the real shape of an invalidated run: state `active`, one bound claim on a
    leading stage, and an identity whose recorded source digest no longer matches the
    tree.
    """

    stages = {
        name: {"status": "pending", "claim_id": None}
        for name in (
            "sections",
            "full_profile",
            "validate",
            "package",
            "install",
            "installed_operational",
            "certify",
        )
    }
    claim_id = "release-stage:example-campaign:sections:deadbeef"
    stages["sections"] = {"status": "claimed", "claim_id": claim_id}
    identity = {
        "schema_version": "px.release-identity-kernel/2.0",
        "campaign_id": "example-campaign",
        "repair_campaign_id": "example-repair",
        "release_version": "0.0.0",
        "extension_version": "0.0.0",
        # The recorded source digest cannot match the live tree, which is exactly the
        # condition that strands the claim.
        "source_product_digest": "0" * 64,
        "source_harness_digest": "0" * 64,
        "source_manifest_sha256": "0" * 64,
        "source_file_count": 1,
        "release_policy_sha256": "0" * 64,
    }
    # The kernel binds its own canonical hash, so the fixture must be self-consistent.
    identity["release_identity_sha256"] = _sha(identity)
    return {
        "schema_version": "px.release-campaign/1.0",
        "campaign_id": "example-campaign",
        "repair_campaign_id": "example-repair",
        "state": "active",
        "cleared_at": "2026-01-01T00:00:00Z",
        "applied_at": "2026-01-01T00:01:00Z",
        "apply_count": 1,
        "identity": identity,
        "active_claim": {
            "stage": "sections",
            "claim_id": claim_id,
            "claimed_at": "2026-01-01T00:02:00Z",
        },
        "stages": stages,
    }


def _claimed_campaign_tree() -> Path:
    """A tree whose recorded identity cannot match its live source."""

    root = _minimal_tree()
    state_dir = root / ".agentic_engineering_os_px/processing-order"
    state_dir.mkdir(parents=True)
    (state_dir / "release-identity.json").write_text(
        json.dumps(_orphanable_campaign(), indent=2) + "\n", encoding="utf-8"
    )
    (state_dir / "repair-campaign.json").write_text(
        json.dumps(
            {
                "schema_version": "px.repair-campaign/1.0",
                "campaign_id": "example-repair",
                "phase": "revision_reconciled",
                "intake_open": False,
                "unresolved": [],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return root


def test_orphaned_claim_release_returns_the_stage_to_pending_not_passed() -> None:
    """Releasing an abandoned claim must never fabricate completed work."""

    root = _claimed_campaign_tree()
    result = release_orphaned_release_stage_claim(root)
    campaign = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/release-identity.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["valid"]
    assert campaign["stages"]["sections"]["status"] == "pending"
    assert campaign["active_claim"] is None
    # The stage is not inherited as complete, so certification cannot resume from it.
    statuses = [stage["status"] for stage in campaign["stages"].values()]
    assert "passed" not in statuses
    assert "claimed" not in statuses
    assert "failed" not in statuses


def test_orphaned_claim_release_preserves_the_abandoned_claim_in_history() -> None:
    """The released claim and its reason must survive as campaign evidence."""

    root = _claimed_campaign_tree()
    original = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/release-identity.json").read_text(
            encoding="utf-8"
        )
    )
    expected_claim = original["active_claim"]["claim_id"]
    expected_identity = original["identity"]

    release_orphaned_release_stage_claim(root)
    campaign = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/release-identity.json").read_text(
            encoding="utf-8"
        )
    )
    history = campaign["released_claims"]
    assert len(history) == 1
    assert history[0]["stage"] == "sections"
    assert history[0]["claim_id"] == expected_claim
    assert history[0]["reason"]
    assert history[0]["stage_disposition"] == "pending"
    # The historical identity is untouched, so the campaign stays truthful.
    assert campaign["identity"] == expected_identity
    assert campaign["apply_count"] == original["apply_count"]
    assert campaign["state"] == "active"


def test_orphaned_claim_release_requires_a_bound_single_claim() -> None:
    """A campaign without exactly one bound claim is refused."""

    root = _claimed_campaign_tree()
    state = root / ".agentic_engineering_os_px/processing-order/release-identity.json"
    campaign = json.loads(state.read_text(encoding="utf-8"))
    campaign["active_claim"] = None
    campaign["stages"]["sections"] = {"status": "pending", "claim_id": None}
    state.write_text(json.dumps(campaign, indent=2) + "\n", encoding="utf-8")

    with pytest.raises(ReleaseCampaignBlocked):
        release_orphaned_release_stage_claim(root)


def test_orphaned_claim_release_refuses_a_mismatched_claim_binding() -> None:
    """The claim must name the stage it is bound to."""

    root = _claimed_campaign_tree()
    state = root / ".agentic_engineering_os_px/processing-order/release-identity.json"
    campaign = json.loads(state.read_text(encoding="utf-8"))
    campaign["active_claim"]["stage"] = "certify"
    state.write_text(json.dumps(campaign, indent=2) + "\n", encoding="utf-8")

    with pytest.raises(ReleaseCampaignBlocked):
        release_orphaned_release_stage_claim(root)


def test_orphaned_claim_release_does_not_advance_the_repair_campaign() -> None:
    """A released claim still requires a fresh freeze before any successor."""

    root = _claimed_campaign_tree()
    before = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/repair-campaign.json").read_text(
            encoding="utf-8"
        )
    )
    release_orphaned_release_stage_claim(root)
    after = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/repair-campaign.json").read_text(
            encoding="utf-8"
        )
    )
    assert after == before
    assert after["phase"] != "repair_frozen"


def test_released_campaign_state_validates() -> None:
    """The state produced by the release must satisfy the campaign validator."""

    root = _claimed_campaign_tree()
    release_orphaned_release_stage_claim(root)
    campaign = json.loads(
        (root / ".agentic_engineering_os_px/processing-order/release-identity.json").read_text(
            encoding="utf-8"
        )
    )
    # `_validate` is the campaign invariant oracle; it must accept the result.
    _validate(campaign)


# --- Evidence-suffix hardening: .bin / .diff admission is contained, not a hole ---
#
# The policy admits .bin and .diff as *evidence* because review packages emit
# current-source.bin and review deltas. These tests prove that admission is
# narrow: it applies only beneath a declared evidence root, it never makes a
# file product input, and it never admits an executable.


def test_bin_and_diff_are_admitted_only_as_evidence_output() -> None:
    root = _minimal_tree()
    (root / "evidence").mkdir()
    (root / "evidence/review").mkdir()
    (root / "evidence/review/current-source.bin").write_bytes(b"\x00\x01binary image")
    (root / "evidence/review/source.diff").write_text("--- a\n+++ b\n")

    result = classify_tree(root)

    assert result["valid"], result["errors"]
    by_path = {item["path"]: item for item in result["records"]}
    for relative in ("evidence/review/current-source.bin", "evidence/review/source.diff"):
        assert by_path[relative]["classification"] == "evidence_output"


def test_bin_outside_evidence_root_is_unclassified_and_fails_closed() -> None:
    """Outside a declared root, a binary is still refused.

    A product root accepts arbitrary file types by design, so the suffix rule is
    not what protects product inputs. What must hold is that a binary landing
    *outside* every declared root is never silently admitted.
    """
    root = _minimal_tree()
    (root / "payload.bin").write_bytes(b"\x00\x01binary payload")
    result = classify_tree(root)
    assert not result["valid"]
    assert any("unclassified release artifact" in item for item in result["errors"])


def test_diff_outside_evidence_root_is_unclassified_and_fails_closed() -> None:
    root = _minimal_tree()
    (root / "patch.diff").write_text("--- a\n+++ b\n")
    result = classify_tree(root)
    assert not result["valid"]
    assert any("unclassified release artifact" in item for item in result["errors"])


def test_evidence_suffix_admission_does_not_extend_to_other_roots() -> None:
    """Admitting .bin/.diff in evidence must not change how audit roots treat them."""
    root = _minimal_tree()
    (root / ".agentic_engineering_os_px").mkdir()
    (root / ".agentic_engineering_os_px/runtime/blob.bin").parent.mkdir(parents=True)
    (root / ".agentic_engineering_os_px/runtime/blob.bin").write_bytes(b"\x00")
    result = classify_tree(root)
    by_path = {item["path"]: item for item in result["records"]}
    # audit_allowed_suffixes has no .bin: it must not inherit the evidence allowlist.
    assert by_path[".agentic_engineering_os_px/runtime/blob.bin"]["classification"] != "evidence_output"


def test_executable_payload_still_refused_inside_evidence_root() -> None:
    """The pre-existing guard must survive the suffix change."""
    root = _minimal_tree()
    (root / "evidence").mkdir()
    for name in ("tool.py", "tool.exe", "tool.dll", "tool.so"):
        (root / ("evidence/" + name)).write_bytes(b"payload")
    result = classify_tree(root)
    assert not result["valid"]
    assert sum("evidence payload" in item for item in result["errors"]) == 4


def test_evidence_symlink_is_rejected_outright() -> None:
    root = _minimal_tree()
    (root / "evidence").mkdir()
    outside = Path(tempfile.mkdtemp()) / "outside.bin"
    outside.write_bytes(b"\x00secret")
    link = root / "evidence/linked.bin"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("symlink creation unavailable on this platform")
    result = classify_tree(root)
    assert not result["valid"]


def test_evidence_path_traversal_is_not_classified() -> None:
    """A traversal-shaped name must never resolve to an evidence record."""
    root = _minimal_tree()
    (root / "evidence").mkdir()
    (root / "evidence/../escape.bin").write_bytes(b"\x00")
    result = classify_tree(root)
    # The filesystem normalises the traversal away; the escaped name must be
    # absent, and the real file must be refused rather than admitted as evidence.
    paths = {item["path"] for item in result["records"]}
    assert not any(".." in path for path in paths)
    assert not result["valid"]
    by_path = {item["path"]: item for item in result["records"]}
    assert by_path["escape.bin"]["classification"] == "unclassified"


def test_malformed_binary_evidence_is_recorded_by_digest_not_trusted() -> None:
    """Evidence content is hashed into the inventory; it is never executed."""
    root = _minimal_tree()
    (root / "evidence").mkdir()
    payload = b"\x7fELF" + b"\x00" * 60
    (root / "evidence/blob.bin").write_bytes(payload)

    result = classify_tree(root)

    assert result["valid"], result["errors"]
    record = next(item for item in result["records"] if item["path"] == "evidence/blob.bin")
    assert record["size"] == len(payload)
    assert record["classification"] == "evidence_output"
    # Evidence is not part of the product digest, so admitting it cannot alter
    # what the release ships.
    assert "evidence/blob.bin" not in json.dumps(result.get("product_digest", {}))
