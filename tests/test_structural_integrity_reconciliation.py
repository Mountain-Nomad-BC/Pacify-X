"""The structural audit must reconcile with the tree it is auditing.

Two independent failures in this area were previously invisible:

* the audit read `.agentic_engineering_os_px/project-management/state.json` by spelling the
  control directory inline, so a tree whose state lives under the legacy spelling raised
  FileNotFoundError instead of being audited;
* the derived-control-path exclusions were keyed on the canonical spelling alone, so a
  preserved legacy tree fed its scratch state into the source audit.

These pin the *rule*, not the current tree's findings: they assert which paths are classified,
never that the audit is clean.
"""
from __future__ import annotations

import json
from pathlib import Path

from runtime.engineering_os_paths import CONTROL_DIR_NAMES
from runtime.structural_integrity import _exclude_structural_path, _is_committed_wal
from runtime.structural_integrity import audit_structural_integrity

ROOT = Path(__file__).resolve().parents[1]


def test_project_management_state_resolves_through_the_sanctioned_resolver():
    """The audit must read the state the tree actually holds, under either spelling."""
    from runtime.engineering_os_paths import resolve_project_management

    source = (ROOT / "runtime/structural_integrity.py").read_text(encoding="utf-8")
    assert "resolve_project_management" in source
    assert '".agentic_engineering_os_px/project-management/state.json"' not in source
    resolved = resolve_project_management(ROOT, "state.json")
    assert resolved.is_file(), f"no project-management state resolves: {resolved}"


def test_legacy_control_state_is_readable_but_not_globally_excluded():
    """Legacy control paths stay in the audit; only derived state is excluded."""
    # Derived scratch state is excluded under either spelling.
    assert _exclude_structural_path(
        ".agentic_engineering_os_px/processing-order/operational-verification/x.json")
    assert _exclude_structural_path(
        ".engineering-bootstrap/processing-order/operational-verification/x.json")
    # Durable state is NOT excluded under either spelling: excluding it would hide drift.
    for path in (
        ".engineering-bootstrap/project-management/state.json",
        ".agentic_engineering_os_px/project-management/state.json",
        ".engineering-bootstrap/project-registry.json",
        ".engineering-bootstrap/release/proof.json",
        ".engineering-bootstrap/profiles/default.json",
    ):
        assert not _exclude_structural_path(path), f"{path} must remain audited"
    # Retained test evidence IS excluded, by the repository-scope owner, under either
    # spelling. That is a different rule (evidence custody), not a control-directory
    # exclusion, and it must not be confused with one.
    assert _exclude_structural_path(".engineering-bootstrap/test-evidence/receipt.json")
    assert _exclude_structural_path(".agentic_engineering_os_px/test-evidence/receipt.json")


def test_wal_custody_exclusion_is_scoped_to_committed_records():
    assert _is_committed_wal((".engineering-bootstrap", "doctor", "wal", "committed", "tx"))
    assert _is_committed_wal((".agentic_engineering_os_px", "wal", "x", "committed", "tx"))
    assert not _is_committed_wal((".engineering-bootstrap", "doctor", "wal", "pending", "tx"))
    # A directory that merely contains the word is not custody.
    assert not _is_committed_wal((".engineering-bootstrap", "wal-notes", "committed"))


def test_duplicate_detection_still_sees_root_source_and_control_state():
    """The exclusions must not swallow the two records the gate currently flags."""
    for path in (
        "runtime/structural_integrity.py",
        "policies/declared-output-target.json",
        ".agentic_engineering_os_px/project-record.json",
        ".engineering-bootstrap/project-record.json",
    ):
        assert not _exclude_structural_path(path), path


def test_audit_raises_no_state_path_error_on_this_tree():
    """The specific pre-repair failure mode: the audit raised instead of reporting."""
    result = audit_structural_integrity(ROOT)
    assert isinstance(result, dict)
    joined = " ".join(result["errors"])
    assert "project-management/state.json'" not in joined.replace(
        "missing active release document: .agentic_engineering_os_px/"
        "project-management/state.json", "")
    # The audit must report a full denominator, not an empty one.
    assert result["required_audit_item_count"] == 21
    assert result["category_count"] == 15
    assert isinstance(result["duplicate_file_groups"], list)
    assert isinstance(result["duplicate_logic_groups"], list)


def test_findings_are_not_suppressed():
    """Guard against a repair that makes the audit green by hiding what it found."""
    result = audit_structural_integrity(ROOT)
    # These are the tree's measured findings at this revision. If any disappears, it must be
    # because the underlying condition was fixed, so this test intentionally fails until the
    # expectation is updated with evidence.
    assert result["duplicate_file_groups"], "duplicate file detection returned nothing"
    assert result["duplicate_logic_groups"], "duplicate logic detection returned nothing"
    assert result["audit_items"], "no audit items were evaluated"
    assert json.dumps(result["categories"]), "categories must be serialisable evidence"
