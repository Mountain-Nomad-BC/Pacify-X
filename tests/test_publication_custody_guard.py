"""Direct security tests of the real publication custody guard.

Each scenario builds its own ledger in a fresh directory, appends genuine checkpoint
and admission events through runtime.operational_gap_ledger, then calls
runtime.guarded_registry_projection._admit_projection_write directly. The guard is
never monkeypatched, so these exercise the same path a producer takes.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from runtime.guarded_registry_projection import GuardedProjectionError, _admit_projection_write
from runtime.operational_gap_ledger import CHAIN_STAGES, append_event

REQUIRED = ("registry", ".agentic_engineering_os_px/runtime-core",
            ".agentic_engineering_os_px/resource-lifecycle")
NEXT_ACTION = "Verify custody containment."
EVIDENCE = [{"reference": "runtime/guarded_registry_projection.py",
             "claim": "custody guard source under test"}]
GAP = "PX-OS-9001"


def _chain() -> dict[str, dict[str, object]]:
    """Every interaction stage; only the enforced authorization stage is present."""
    chain: dict[str, dict[str, object]] = {
        stage: {"state": "not_applicable", "detail": "fixture: custody guard unit test"}
        for stage in CHAIN_STAGES
    }
    chain["authorization"] = {
        "state": "present",
        "detail": "admission write scope checked by the custody guard",
        "evidence": ["runtime/guarded_registry_projection.py:_admit_projection_write"],
    }
    return chain


def _card() -> dict[str, object]:
    """Minimal active card so real work checkpoints and admissions can be appended."""
    return {
        "gap_id": GAP,
        "parent_surface": "publication-custody",
        "feature": "guarded registry publication custody",
        "control_action": "publish a generated registry image",
        "discovery_source": "source trace",
        "discovered_at": "AUTO",
        "discovered_by": "AUTO",
        "source_refs": [{"path": "runtime/guarded_registry_projection.py",
                         "symbols": ["_admit_projection_write"]}],
        "expected_behavior": "Only explicitly admitted custody paths publish.",
        "observed_behavior": "Relative literals were compared against absolute scopes.",
        "interaction_chain": _chain(),
        "classification": "runtime",
        "severity": "high",
        "operational_impact": "Publication refused for correctly declared custody scopes.",
        "dependencies": [],
        "blockers": [],
        "assigned_owner": "codex-primary",
        "tests_required": ["tests/test_publication_custody_guard.py"],
        "feature_acceptance_requirements": {
            "schema_version": "px.feature-acceptance-requirements/1.0",
            "source_revision": "0" * 40,
            "criteria": [{
                "criterion_id": "custody-requires-explicit-admission",
                "required_evidence_classes": ["implementation", "runtime_effect"],
                "required_authority_class": "contained",
                "required_tests": ["tests/test_publication_custody_guard.py"],
            }],
        },
        "completion_evidence": [],
        "reopen_reason": None,
        "defer_skip": None,
        "next_action": NEXT_ACTION,
    }


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / ".agentic_engineering_os_px").mkdir(parents=True)
    for relative in REQUIRED:
        (root / relative).mkdir(parents=True, exist_ok=True)
    append_event(root, "ledger_initialized", {
        "ledger_id": "custody-guard-fixture",
        "scope": "focused publication custody guard regression",
        "authority": "Test fixture; not operational truth.",
    }, actor="pytest")
    append_event(root, "card_discovered", _card(), actor="pytest")
    return root


def _checkpoint(root: Path) -> str:
    """Mint the session's single checkpoint; reuse it within a scenario."""
    if root in checkpoint_cache:
        return checkpoint_cache[root]
    event_id = append_event(root, "work_checkpoint", {
        "active_gap_id": GAP,
        "evidence": list(EVIDENCE),
        "learned": "custody guard regression fixture",
        "newly_discovered_gap_ids": [],
        "next_action": NEXT_ACTION,
        "previous_checkpoint_event_id": None,
        "unresolved_branch_gap_ids": [],
    }, actor="pytest")["event_id"]
    checkpoint_cache[root] = event_id
    return event_id


checkpoint_cache: dict[Path, str] = {}


def _admit(root: Path, scope, *, effects=("read", "write")) -> str:
    return append_event(root, "work_admitted", {
        "authority": "focused custody guard test",
        "checkpoint_event_id": _checkpoint(root),
        "effect_scopes": [
            {"effect": name, "scope": list(scope) if name == "write" else [str(root)]}
            for name in effects
        ],
        "evidence": list(EVIDENCE),
        "expected_effect": "none; admission fixture only",
        "expires_utc": "2099-01-01T00:00:00Z",
        "gap_id": GAP,
        "rollback": "fixture only",
        "session_id": "custody-guard-test",
    }, actor="pytest")["event_id"]


def _absolute(root: Path, *extra: str) -> list[str]:
    return [str(root), *(str(root / name) for name in extra)]


# --- positive: legitimate declarations are accepted -------------------------

def test_absolute_custody_declarations_are_accepted(tmp_path):
    root = _root(tmp_path)
    _admit_projection_write(root, _admit(root, _absolute(root, *REQUIRED)))


def test_repository_relative_custody_declarations_are_accepted(tmp_path):
    root = _root(tmp_path)
    _admit_projection_write(root, _admit(root, [".", *REQUIRED]))


def test_absolute_and_relative_entries_may_be_mixed(tmp_path):
    root = _root(tmp_path)
    scope = [str(root), REQUIRED[0], str(root / REQUIRED[1]), REQUIRED[2]]
    _admit_projection_write(root, _admit(root, scope))


def test_missing_registry_is_refused_even_with_partial_runtime_custody(tmp_path):
    """Missing registry admission fails before either runtime scope is considered."""
    root = _root(tmp_path)
    scope = [str(root), str(root / REQUIRED[1] / "leases"), str(root / REQUIRED[2])]
    with pytest.raises(GuardedProjectionError, match="write scope omits registry"):
        _admit_projection_write(root, _admit(root, scope))


@pytest.mark.parametrize("narrowed", REQUIRED)
def test_child_scope_does_not_authorize_a_whole_custody_root(tmp_path, narrowed):
    root = _root(tmp_path)
    scope = _absolute(root, *(name + "/only-this-child" if name == narrowed else name
                              for name in REQUIRED))
    with pytest.raises(GuardedProjectionError, match="write scope omits") as refused:
        _admit_projection_write(root, _admit(root, scope))
    assert str(refused.value).endswith(narrowed)


# --- negative: each custody target is independently required ----------------

@pytest.mark.parametrize("missing", REQUIRED)
def test_each_custody_path_is_required_explicitly(tmp_path, missing):
    root = _root(tmp_path)
    present = [name for name in REQUIRED if name != missing]
    with pytest.raises(GuardedProjectionError,
                       match="write scope omits " + missing.replace(".", r"\.")):
        _admit_projection_write(root, _admit(root, _absolute(root, *present)))


@pytest.mark.parametrize("shape", ["absolute-root", "relative-root"])
def test_repository_root_alone_does_not_satisfy_custody(tmp_path, shape):
    """Requirement 7: root authorization never substitutes for custody authorization."""
    root = _root(tmp_path)
    scope = [str(root)] if shape == "absolute-root" else ["."]
    with pytest.raises(GuardedProjectionError, match="write scope omits registry"):
        _admit_projection_write(root, _admit(root, scope))


def test_sibling_prefix_collision_does_not_satisfy_custody(tmp_path):
    """A sibling whose name merely starts with a custody name is not that custody path."""
    root = _root(tmp_path)
    scope = [str(root), str(root / "registry-evil"), str(root / REQUIRED[1]), str(root / REQUIRED[2])]
    with pytest.raises(GuardedProjectionError, match="write scope omits registry"):
        _admit_projection_write(root, _admit(root, scope))


def test_scope_entries_outside_the_repository_are_refused(tmp_path):
    """Containment escapes are rejected outright, not silently ignored."""
    root = _root(tmp_path)
    with pytest.raises(GuardedProjectionError, match="escapes the repository"):
        _admit_projection_write(root, _admit(root, [str(root), str(tmp_path / "elsewhere")]))


# --- negative: admission identity and scope integrity -----------------------

def test_absent_admission_is_refused(tmp_path):
    root = _root(tmp_path)
    with pytest.raises(GuardedProjectionError, match="explicit current work admission"):
        _admit_projection_write(root, None)
    with pytest.raises(GuardedProjectionError, match="explicit current work admission"):
        _admit_projection_write(root, "")
    with pytest.raises(GuardedProjectionError, match="admission is absent"):
        _admit_projection_write(root, "gap-event:not-a-real-admission")


def test_admission_without_write_scope_is_refused(tmp_path):
    root = _root(tmp_path)
    with pytest.raises(GuardedProjectionError, match="no write admission"):
        _admit_projection_write(root, _admit(root, _absolute(root, *REQUIRED), effects=("read",)))


def test_evidence_only_matching_requires_the_exact_admission(tmp_path):
    root = _root(tmp_path)
    real = _admit(root, _absolute(root, *REQUIRED))
    _admit_projection_write(root, real)
    with pytest.raises(GuardedProjectionError, match="admission is absent"):
        _admit_projection_write(root, real + "-not-the-record")


# --- negative: containment cannot be fooled --------------------------------

def test_path_traversal_is_refused(tmp_path):
    root = _root(tmp_path)
    escaping = str(root / "registry" / ".." / ".." / "outside")
    with pytest.raises(GuardedProjectionError, match="escapes the repository"):
        _admit_projection_write(root, _admit(root, [str(root), escaping]))


def test_scope_entries_must_be_nonempty(tmp_path):
    root = _root(tmp_path)
    with pytest.raises((GuardedProjectionError, ValueError)):
        _admit_projection_write(root, _admit(root, ["", *REQUIRED]))


def test_symlink_escape_is_refused(tmp_path):
    root = _root(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    try:
        (root / "escaped-registry").symlink_to(outside, target_is_directory=True)
    except OSError as error:
        if os.name == "nt" and getattr(error, "winerror", None) == 1314:
            pytest.skip("host denied symbolic link creation (Windows error 1314)")
        raise
    with pytest.raises(GuardedProjectionError, match="escapes the repository"):
        _admit_projection_write(root, _admit(root, [*REQUIRED, "escaped-registry"]))


@pytest.mark.skipif(os.name != "nt", reason="Windows junction containment case")
def test_windows_junction_escape_is_refused(tmp_path):
    import _winapi
    root = _root(tmp_path)
    outside = tmp_path / "outside-junction"
    outside.mkdir()
    _winapi.CreateJunction(str(outside), str(root / "escaped-registry"))
    with pytest.raises(GuardedProjectionError, match="escapes the repository"):
        _admit_projection_write(root, _admit(root, [*REQUIRED, "escaped-registry"]))
