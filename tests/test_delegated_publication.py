"""B1 — delegated_publication must be verified per caller, never granted by name.

A caller qualifies only when it imports the canonical publisher, calls it, has no filesystem
mutation outside its own publication call, and the owner still defines the function. Each of
those is a separate way for a producer to *look* like a delegation without being one.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from runtime.mutating_producer_registry import (
    _delegated_publication_verdict,
    default_classification,
    discover_mutating_producers,
)

ROOT = Path(__file__).resolve().parents[1]

OWNER_SOURCE = '''"""Guarded publication owner."""
def publish_guarded_registry_projection(root, relative, payload, *, admission_event_id=None):
    return {"published": relative}
'''

DELEGATING = '''from runtime.guarded_registry_projection import publish_guarded_registry_projection

def main():
    publish_guarded_registry_projection(".", "registry/x.json", {})
'''

MIXED = '''from pathlib import Path
from runtime.guarded_registry_projection import publish_guarded_registry_projection

def main(out: Path):
    publish_guarded_registry_projection(".", "registry/x.json", {})
    out.write_text("x", encoding="utf-8")
'''

NO_CALL = '''from runtime.guarded_registry_projection import publish_guarded_registry_projection

def main():
    pass
'''

FOREIGN = '''from somewhere_else import publish_guarded_registry_projection

def main():
    publish_guarded_registry_projection(".", "registry/x.json", {})
'''


def _tree(tmp_path: Path, caller_source: str, *, owner_source: str = OWNER_SOURCE) -> Path:
    (tmp_path / "runtime").mkdir()
    (tmp_path / "runtime/guarded_registry_projection.py").write_text(
        owner_source, encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/caller.py").write_text(caller_source, encoding="utf-8")
    # A minimal ownership registry so discovery has something consistent to read.
    (tmp_path / "registry").mkdir()
    (tmp_path / "registry/effect_surface_ownership.json").write_text(
        '{"schema_version": "1.0", "record_count": 0, "records": []}', encoding="utf-8")
    return tmp_path


def test_a_pure_delegating_caller_resolves(tmp_path: Path) -> None:
    root = _tree(tmp_path, DELEGATING)
    verdict = _delegated_publication_verdict(root, "scripts/caller.py")
    assert verdict == {"classification": "exempt", "reason": "delegated_publication"}


def test_a_caller_with_a_direct_write_is_refused(tmp_path: Path) -> None:
    """The mixed-destination rejection: one owned write disqualifies the whole caller."""
    root = _tree(tmp_path, MIXED)
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_a_caller_that_imports_but_never_calls_is_refused(tmp_path: Path) -> None:
    root = _tree(tmp_path, NO_CALL)
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_a_non_canonical_import_is_refused(tmp_path: Path) -> None:
    """Importing a same-named function from elsewhere proves nothing."""
    root = _tree(tmp_path, FOREIGN)
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_a_missing_owner_module_is_refused(tmp_path: Path) -> None:
    root = _tree(tmp_path, DELEGATING)
    (root / "runtime/guarded_registry_projection.py").unlink()
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_an_owner_that_no_longer_defines_the_function_is_refused(tmp_path: Path) -> None:
    root = _tree(tmp_path, DELEGATING, owner_source="# renamed away\n")
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_a_missing_caller_is_refused(tmp_path: Path) -> None:
    root = _tree(tmp_path, DELEGATING)
    (root / "scripts/caller.py").unlink()
    assert _delegated_publication_verdict(root, "scripts/caller.py") is None


def test_delegated_publication_is_a_closed_vocabulary_reason() -> None:
    from runtime.mutating_producer_registry import EXEMPTION_REASONS

    assert "delegated_publication" in EXEMPTION_REASONS


def test_the_seven_verified_producers_qualify_on_the_real_tree() -> None:
    """Each of the seven is evaluated individually, not granted by group membership."""
    verified = (
        "scripts/build_artifact_reachability.py",
        "scripts/build_cognitive_index.py",
        "scripts/build_historical_external_references.py",
        "scripts/build_provider_route_index.py",
        "scripts/build_python_surface_ownership.py",
        "scripts/build_registry_envelope_inventory.py",
        "scripts/build_test_group_index.py",
    )
    for path in verified:
        verdict = _delegated_publication_verdict(ROOT, path)
        assert verdict is not None, path
        assert verdict["reason"] == "delegated_publication", path


def test_a_non_delegating_producer_is_not_granted_the_classification() -> None:
    """A producer in the reviewed table but not delegating must not resolve as delegation."""
    verdict = default_classification(
        ROOT, "scripts/quarantine_paths.py", ("filesystem_mutation",))
    assert verdict is None or verdict["reason"] != "delegated_publication"


def test_discovery_still_surfaces_a_mixed_caller(tmp_path: Path) -> None:
    """A caller that both delegates and writes must remain in the custody population."""
    root = _tree(tmp_path, MIXED)
    producers = discover_mutating_producers(root)
    assert "scripts/caller.py" in producers
