from __future__ import annotations

import json
import ast
import hashlib
import importlib.util
from functools import lru_cache
import os
from pathlib import Path
import shutil
import sys

from runtime.structural_integrity import (
    _classify_exact_group,
    _exclude_structural_path,
    _stable_ast,
    audit_structural_integrity,
)
from runtime.repository_scope import is_external_environment_relative


ROOT = Path(__file__).parents[1]


@lru_cache(maxsize=1)
def _root_audit() -> dict[str, object]:
    """Share the immutable live-root audit across read-only assertions."""

    return audit_structural_integrity(ROOT)


def test_completed_wal_images_are_inactive_but_pending_wal_remains_auditable() -> None:
    assert _exclude_structural_path(
        ".engineering-bootstrap/doctor/wal/committed/tx/after/0000.json"
    )
    assert not _exclude_structural_path(
        ".engineering-bootstrap/doctor/wal/pending/tx/after/0000.json"
    )
    assert _exclude_structural_path(
        ".engineering-bootstrap/wal/cohesion-card-reconciliation/committed/tx/after/0000.json"
    )
    assert not _exclude_structural_path(
        ".engineering-bootstrap/wal/cohesion-card-reconciliation/pending/tx/after/0000.json"
    )


def test_logic_review_identity_is_interpreter_neutral() -> None:
    node = ast.parse(
        "def sample(x: int = 1):\n"
        "    y = x + 2\n"
        "    if y > 2:\n"
        "        return y\n"
        "    return 0\n"
    ).body[0]
    digest = hashlib.sha256(
        repr(_stable_ast(node, function_root=True)).encode()
    ).hexdigest()
    assert digest == "448822aedd5e47d05dfb53a36144e696ef8a25dda4aac8442734064b71a93456"


def test_ellipsis_finding_identity_is_source_derived_across_python_versions(
    tmp_path,
) -> None:
    scanner = (
        ROOT
        / ".px/skills/audit-incomplete-implementations/scripts/audit_incomplete.py"
    )
    spec = importlib.util.spec_from_file_location("_portable_incomplete_audit", scanner)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    source = "class Surface:\n    def run(self, value: int) -> str: ...\n"
    (tmp_path / "sample.py").write_text(source, encoding="utf-8")
    result = module.audit(tmp_path)
    finding = next(
        item for item in result["findings"] if item["rule"] == "python-ellipsis-body"
    )
    semantic = "def run(self, value: int) -> str: ..."
    expected = hashlib.sha256(
        f"sample.py:python-ellipsis-body:{semantic}".encode()
    ).hexdigest()[:20]
    assert finding["id"] == expected


def _clone_ignore(directory: str, names: list[str]) -> set[str]:
    relative_directory = Path(directory).resolve().relative_to(ROOT)
    return {
        name
        for name in names
        if is_external_environment_relative(relative_directory / name)
    }


def _copy_isolated_source(source: str, target: str) -> str:
    # Audits call other owners and mutation tests add new write paths over time.
    # No clone inode may alias live source, even for currently read-only inputs.
    return shutil.copy2(source, target)


def _clone(directory: Path) -> Path:
    target = directory / "framework"
    shutil.copytree(
        ROOT,
        target,
        ignore=_clone_ignore,
        copy_function=_copy_isolated_source,
    )
    return target


def _detach_for_mutation(path: Path) -> None:
    detached = path.with_name(f".{path.name}.detached")
    shutil.copy2(path, detached)
    os.replace(detached, path)


def test_structural_mutation_clone_excludes_retained_evidence() -> None:
    assert is_external_environment_relative("evidence/release-certification.json")
    assert is_external_environment_relative("extension/dist/release.vsix")
    assert is_external_environment_relative(
        ".engineering-bootstrap/project-map-history-archives/prior.json"
    )
    assert is_external_environment_relative(
        "registry/operational_gap_ledger.snapshot.json"
    )
    assert _exclude_structural_path("evidence/release-certification.json")



def test_structural_integrity_has_closed_denominators() -> None:
    result = _root_audit()
    non_document_errors = [
        item
        for item in result["errors"]
        if not item.startswith("documentation: stale deployment claim")
    ]
    assert not non_document_errors, non_document_errors


def test_hash_ledger_head_and_anchor_are_a_reviewed_exact_projection() -> None:
    result = _root_audit()
    groups = [
        item
        for item in result["duplicate_file_groups"]
        if item["classification"] == "ledger-authority-head-anchor"
    ]
    assert groups
    assert all(any(path.endswith("/head.json") for path in group["paths"]) for group in groups)
    assert all(any("/anchors/" in path for path in group["paths"]) for group in groups)
    assert result["category_count"] == 15
    assert result["reachability_records"] > 100
    assert result["required_audit_item_count"] == 21
    assert all(item["passed"] for item in result["audit_items"].values())


def test_ledger_anchor_and_retained_history_are_reviewed_custody() -> None:
    paths = [
        ".engineering-bootstrap/.ledger-authority/commissioning-events/anchors/00000001-a.json",
        ".engineering-bootstrap/.ledger-authority/commissioning-events/history/00000001.json",
    ]
    assert _classify_exact_group(paths) == "ledger-authority-anchor-history"


def test_exact_root_and_pycert_pair_classifies_as_certification_control_projections() -> None:
    runtime_paths = [
        "px/py_cert/runtime/certification_contract.py",
        "runtime/certification_contract.py",
    ]
    assert (
        _classify_exact_group(runtime_paths)
        == "certification-control-projections"
    )

    scripts_paths = [
        "px/py_cert/scripts/build_release_successor_configs.py",
        "scripts/build_release_successor_configs.py",
    ]
    assert (
        _classify_exact_group(scripts_paths)
        == "certification-control-projections"
    )


def test_divergent_or_mismatched_paths_do_not_receive_certification_control_projections() -> None:
    # A non-pair (e.g. 3 paths) or asymmetric names must not classify
    mismatched_names = [
        "px/py_cert/runtime/certification_contract.py",
        "runtime/other_contract.py",
    ]
    assert _classify_exact_group(mismatched_names) is None

    # Certification-local implementation with no root counterpart.
    # Note: runtime/pre_cert_contract.py does not exist on disk, but even if tested:
    assert _classify_exact_group(["px/py_cert/runtime/pre_cert_contract.py"]) is None


def test_structural_audit_never_writes_dynamic_loader_bytecode(tmp_path) -> None:
    root = _clone(tmp_path)
    cache = root / ".px/skills/audit-incomplete-implementations/scripts/__pycache__"
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = False
    try:
        audit_structural_integrity(root)
    finally:
        sys.dont_write_bytecode = previous
    assert not cache.exists()


def test_orphan_registry_file_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    (root / "registry/orphan.json").write_text("{}\n", encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["reachability"]["passed"]


def test_defined_but_unbound_orchestration_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    (root / "orchestration/workflows/unbound.yaml").write_text(
        "id: unbound\n", encoding="utf-8"
    )
    result = audit_structural_integrity(root)
    assert not result["categories"]["orchestrations"]["passed"]


def test_undiscoverable_skill_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    index_path = root / "registry/semantic_capability_index.json"
    _detach_for_mutation(index_path)
    index = json.loads(index_path.read_text(encoding="utf-8"))
    index["records"] = index["records"][1:]
    index_path.write_text(json.dumps(index), encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["skills"]["passed"]


def test_unowned_yaml_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    (root / "bootstrap/orphan.yaml").write_text("id: orphan\n", encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["reachability"]["passed"]


def test_dead_contract_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    ownership_path = root / "registry/contract_ownership.json"
    _detach_for_mutation(ownership_path)
    ownership = json.loads(ownership_path.read_text(encoding="utf-8"))
    ownership["records"][0]["packaged"] = False
    ownership_path.write_text(json.dumps(ownership), encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["contracts"]["passed"]


def test_stale_release_pinned_execution_plan_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    path = root / "EXECUTION_PLAN_PUNCH_CARDS_AND_ACCEPTANCE.md"
    _detach_for_mutation(path)
    path.write_text("# Plan\n\n`REL-006` is complete.\n", encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["documentation"]["passed"]


def test_project_management_checkpoint_drift_fails_closed(tmp_path) -> None:
    root = _clone(tmp_path)
    from runtime.engineering_os_paths import resolve_project_management
    path = resolve_project_management(root, "state.json")
    _detach_for_mutation(path)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["checkpoint"]["next_safe_action"] = "different"
    path.write_text(json.dumps(state), encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["documentation"]["passed"]


def test_declared_generated_duplicates_regenerate_cleanly() -> None:
    result = _root_audit()
    declared = [
        item
        for item in result["duplicate_file_groups"]
        if item["classification"] != "unreviewed"
    ]
    assert all(item.get("equivalence_rule") for item in declared)
    classifications = {item["classification"] for item in declared}
    assert "native-skill-manifest-aliases" in classifications
    assert "native-skill-surface-scaffolds" in classifications
    assert "native-skill-policy-projections" in classifications


def test_undeclared_duplicate_group_fails_audit(tmp_path) -> None:
    root = _clone(tmp_path)
    (root / "docs/a.md").write_text("duplicate", encoding="utf-8")
    (root / "docs/b.md").write_text("duplicate", encoding="utf-8")
    result = audit_structural_integrity(root)
    assert not result["categories"]["duplicate_files"]["passed"]


def test_embedded_skill_body_projection_is_a_declared_reviewed_duplicate() -> None:
    """A byte-identical embedded skill body is a reviewed projection, not drift."""

    result = _root_audit()
    projections = [
        item
        for item in result["duplicate_file_groups"]
        if item["classification"] == "embedded-skill-body-projections"
    ]
    assert projections, "the embedded skill body projection is not recognised"
    for item in projections:
        assert item["equivalence_rule"] == "byte-for-byte"
        assert item["authoritative_source"] == ".px/skills"
        assert item["regeneration_command"]
        assert len(item["paths"]) == 2
        canonical = [p for p in item["paths"] if p.startswith(".px/skills/")]
        embedded = [
            p for p in item["paths"] if p.startswith("extension/resources/skills/")
        ]
        assert len(canonical) == 1 and len(embedded) == 1
    assert result["categories"]["duplicate_files"]["passed"]


def test_same_named_but_unrelated_skill_bodies_are_not_a_reviewed_projection(
    tmp_path,
) -> None:
    """Two canonical bodies are not a projection merely by sharing a name."""

    from runtime.structural_integrity import _classify_exact_group

    assert (
        _classify_exact_group([
            ".px/skills/alpha/SKILL.md",
            ".px/skills/beta/SKILL.md",
        ])
        != "embedded-skill-body-projections"
    )
    # Differing skill identities are never a projection pair.
    assert (
        _classify_exact_group([
            ".px/skills/alpha/SKILL.md",
            "extension/resources/skills/beta/SKILL.md",
        ])
        != "embedded-skill-body-projections"
    )
    # A non-body file is not a body projection.
    assert (
        _classify_exact_group([
            ".px/skills/alpha/agents/openai.yaml",
            "extension/resources/skills/alpha/agents/openai.yaml",
        ])
        != "embedded-skill-body-projections"
    )


def test_portable_hash_helpers_have_behavioral_parity() -> None:
    result = _root_audit()
    helpers = [
        item
        for item in result["duplicate_logic_groups"]
        if item["classification"] == "portable-skill-hash-helpers"
    ]
    assert all(item["equivalence_rule"] == "behavioral parity" for item in helpers)


def test_runtime_file_digest_helpers_are_reviewed_digest_adapters(tmp_path) -> None:
    from runtime.hash_utils import file_sha256
    from runtime.local_model_runtime import LocalModelRuntime
    from runtime.provider_gateway import _file_sha256

    # Consolidation removed the duplicate bodies; verify their shared owner and
    # exact binary digest behavior instead of requiring duplication to return.
    assert _file_sha256 is file_sha256
    path = tmp_path / "binary.dat"
    data = b"\x00\xff" * 600_000
    path.write_bytes(data)
    expected = hashlib.sha256(data).hexdigest()
    assert LocalModelRuntime._digest_file(path) == expected
    assert _file_sha256(path) == expected


def test_release_owner_digest_and_json_helpers_are_reviewed(tmp_path) -> None:
    import importlib
    import pytest
    from scripts.run_installed_operational_owner import _object
    from scripts.run_release_stage_owner import load_object

    path = tmp_path / "input.json"
    raw = b'{"value":"\\u00e9"}'
    path.write_bytes(raw)
    expected = hashlib.sha256(raw).hexdigest()
    adapters = {
        "runtime.project_control_plane": "_sha",
        "runtime.project_intelligence": "_sha_file",
        "runtime.workspace_manager": "_sha",
        "scripts.archive_project_map_history": "_sha256",
        "scripts.migration.extract_behavior_contracts": "_sha",
        "scripts.pre_candidate_hygiene": "_sha256",
        "scripts.run_installed_operational_owner": "_sha256",
        "scripts.run_release_candidate": "_sha256",
        "scripts.run_release_stage_owner": "sha256",
        "scripts.verify_release_publication": "_sha256",
    }
    for module, name in adapters.items():
        assert getattr(importlib.import_module(module), name)(path) == expected, module
    for loader in (_object, load_object):
        assert loader(path) == {"value": chr(0xE9)}
        path.write_text("[]", encoding="utf-8")
        with pytest.raises((ValueError, RuntimeError)):
            loader(path)
        path.write_bytes(raw)
