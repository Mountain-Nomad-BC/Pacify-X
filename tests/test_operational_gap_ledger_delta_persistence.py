"""Regression tests for operational ledger delta persistence invariant.

Ensures that delta-dependent checkpoints cannot be orphaned during
repository operations (sanitation, reconstruction, copying, archiving).
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from runtime.release_boundary import copy_clean_product


def test_clean_copy_retains_chain_dependencies_only(tmp_path):
    source, destination = tmp_path / "source", tmp_path / "copy"
    deltas = source / "registry/operational_gap_ledger.deltas"
    deltas.mkdir(parents=True)
    for name in ["one.jsonl", "two.jsonl", "unused.jsonl"]:
        (deltas / name).write_bytes(name.encode())
    head = {"delta_chain": {"segments": [{"path": f"registry/operational_gap_ledger.deltas/{name}"} for name in ["one.jsonl", "two.jsonl"]]}}
    (source / "registry/operational_gap_ledger.head.json").write_text(json.dumps(head))
    copy_clean_product(source, destination)
    assert json.loads((destination / "registry/operational_gap_ledger.head.json").read_text()) == head
    for name in ["one.jsonl", "two.jsonl"]:
        assert (destination / "registry/operational_gap_ledger.deltas" / name).read_bytes() == name.encode()
    assert not (destination / "registry/operational_gap_ledger.deltas/unused.jsonl").exists()


@pytest.mark.parametrize("reference", [".git/config", "registry/operational_gap_ledger.deltas/../../secret.jsonl"])
def test_checkpoint_reference_cannot_override_unrelated_custody(tmp_path, reference):
    source, destination = tmp_path / "source", tmp_path / "copy"
    (source / "registry").mkdir(parents=True)
    head = {"delta_projection": {"path": reference}}
    (source / "registry/operational_gap_ledger.head.json").write_text(json.dumps(head))
    with pytest.raises(ValueError):
        copy_clean_product(source, destination)
    assert not destination.exists()


@pytest.mark.parametrize("head_text", ["{malformed", "[]", json.dumps({"delta_projection": {"path": "registry/operational_gap_ledger.deltas/missing.jsonl"}})])
def test_bad_or_missing_checkpoint_dependency_refuses_copy(tmp_path, head_text):
    source, destination = tmp_path / "source", tmp_path / "copy"
    (source / "registry").mkdir(parents=True)
    (source / "registry/operational_gap_ledger.head.json").write_text(head_text)
    with pytest.raises(ValueError):
        copy_clean_product(source, destination)
    assert not destination.exists()


class TestDeltaPersistenceInvariant:
    """Regression: delta-dependent heads must preserve their referenced deltas."""

    def test_retained_delta_dependent_head_survives_copy_clean_product(self):
        """Delta-dependent head and its delta both survive copy_clean_product."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "source"
            dest = Path(tmpdir) / "dest"
            source.mkdir()

            # Create minimal structure
            (source / "registry").mkdir()
            (source / "registry" / "operational_gap_ledger.deltas").mkdir()
            
            # Create a delta
            delta_name = "700a998908a6e3eb724af0b593c0f6ea7ef6a763f9b476a29230f8cf08b183b7.jsonl"
            delta_path = source / "registry" / "operational_gap_ledger.deltas" / delta_name
            delta_path.write_text("[{\"type\": \"test_event\"}]\n")
            
            # Create a head that references this delta
            head = {
                "schema_version": "px.operational-gap-ledger/1.0",
                "checkpoint_id": "test-checkpoint",
                "delta_projection": {
                    "path": f"registry/operational_gap_ledger.deltas/{delta_name}",
                    "event_count": 1,
                    "size_bytes": delta_path.stat().st_size,
                    "sha256": "test-hash"
                }
            }
            head_path = source / "registry" / "operational_gap_ledger.head.json"
            head_path.write_text(json.dumps(head, indent=2))
            
            # Copy the product
            copy_clean_product(source, dest)
            
            # Verify both head and delta exist in destination
            assert (dest / "registry" / "operational_gap_ledger.head.json").exists()
            assert (dest / "registry" / "operational_gap_ledger.deltas" / delta_name).exists()
            
            # Verify delta content is identical
            assert (dest / "registry" / "operational_gap_ledger.deltas" / delta_name).read_text() == \
                   delta_path.read_text()

    def test_delta_excluded_when_no_head_references_it(self):
        """Deltas without a referencing head may be excluded (they're mutable)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "source"
            dest = Path(tmpdir) / "dest"
            source.mkdir()

            # Create structure without head
            (source / "registry").mkdir()
            (source / "registry" / "operational_gap_ledger.deltas").mkdir()
            
            # Create orphaned delta (no head)
            delta_name = "orphaned_delta.jsonl"
            delta_path = source / "registry" / "operational_gap_ledger.deltas" / delta_name
            delta_path.write_text("[{\"type\": \"orphan\"}]\n")
            
            # Copy without a head
            copy_clean_product(source, dest)
            
            # Deltas without an active head are mutable and may be excluded
            # This is correct behavior for mutable runtime state

    def test_exact_delta_referenced_by_head_is_preserved(self):
        """Only the exact delta referenced by head is required; others may be omitted."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source = Path(tmpdir) / "source"
            dest = Path(tmpdir) / "dest"
            source.mkdir()

            (source / "registry").mkdir()
            (source / "registry" / "operational_gap_ledger.deltas").mkdir()
            
            # Create two deltas
            delta1 = "delta_aaa.jsonl"
            delta2 = "delta_bbb.jsonl"
            (source / "registry" / "operational_gap_ledger.deltas" / delta1).write_text("[]")
            (source / "registry" / "operational_gap_ledger.deltas" / delta2).write_text("[]")
            
            # Head references only delta1
            head = {
                "schema_version": "px.operational-gap-ledger/1.0",
                "delta_projection": {
                    "path": f"registry/operational_gap_ledger.deltas/{delta1}",
                    "event_count": 0
                }
            }
            (source / "registry" / "operational_gap_ledger.head.json").write_text(
                json.dumps(head)
            )
            
            copy_clean_product(source, dest)
            
            # The referenced delta must exist
            assert (dest / "registry" / "operational_gap_ledger.deltas" / delta1).exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
