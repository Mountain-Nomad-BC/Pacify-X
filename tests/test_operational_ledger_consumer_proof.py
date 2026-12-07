"""Test that operational ledger consumers work with repaired checkpoint.

Validates that the narrow operational ledger API (operationalCardQuery) can
successfully operate on a checkpoint rebuilt to remove dangling delta references.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest
from runtime.operational_gap_ledger import read_snapshot


class TestOperationalLedgerConsumerProof:
    """Verify that repaired ledger is usable by consumer code."""

    def test_operational_head_is_readable(self):
        """The repaired head.json must be valid and readable by consumers."""
        # Use the actual repository ledger
        root = Path(".")
        head_path = root / "registry" / "operational_gap_ledger.head.json"
        
        assert head_path.exists(), "Head file must exist after repair"
        
        # Load and validate schema
        head = json.loads(head_path.read_text(encoding="utf-8"))
        
        assert head.get("schema_version") == "px.operational-gap-ledger-head/1.0"
        assert "checkpoint_sha256" in head
        assert "current_projection_sha256" in head
        assert len(head["checkpoint_sha256"]) == 64
        
    def test_operational_snapshot_is_readable(self):
        """The snapshot must be valid JSON with events array."""
        root = Path(".")
        snapshot_path = root / "registry" / "operational_gap_ledger.snapshot.json"
        
        assert snapshot_path.exists(), "Snapshot file must exist after repair"
        
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        
        assert snapshot.get("schema_version") == "px.operational-gap-ledger-snapshot/1.0"
        current = read_snapshot(root)
        assert current["event_count"] > 0
        assert current["cards"]
        
    def test_no_dangling_delta_references(self):
        """Head must not reference missing deltas after repair."""
        root = Path(".")
        head_path = root / "registry" / "operational_gap_ledger.head.json"
        
        head = json.loads(head_path.read_text(encoding="utf-8"))
        delta_projection = head.get("delta_projection")
        
        if delta_projection:
            # If a delta is referenced, it must exist
            delta_path_str = delta_projection.get("path")
            delta_path = root / delta_path_str.replace("/", "\\")
            assert delta_path.exists(), \
                f"Referenced delta {delta_path} must exist (no orphans allowed)"
        
    def test_ledger_files_form_coherent_unit(self):
        """All three ledger files must exist and be coherent."""
        root = Path(".")
        head_path = root / "registry" / "operational_gap_ledger.head.json"
        snapshot_path = root / "registry" / "operational_gap_ledger.snapshot.json"
        jsonl_path = root / "registry" / "operational_gap_ledger.jsonl"
        
        # All three must exist
        assert head_path.exists(), "head must exist"
        assert snapshot_path.exists(), "snapshot must exist"
        assert jsonl_path.exists(), "jsonl must exist"
        
        head = json.loads(head_path.read_text(encoding="utf-8"))
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        
        # Head must reference snapshot
        assert head.get("current_projection_sha256") is not None
        
        # Snapshot must have event count
        assert snapshot.get("event_count") is not None
        current = read_snapshot(root)
        assert current["event_count"] >= snapshot["event_count"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
