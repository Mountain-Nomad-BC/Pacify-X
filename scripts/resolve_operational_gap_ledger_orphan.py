#!/usr/bin/env python
"""Resolve operational gap ledger delta orphan by rebuilding checkpoint without delta.

When a delta is missing but the head references it, the safest governed repair is:
1. Reload all events from the jsonl (the primary source of truth)
2. Rebuild a full snapshot with all events
3. Clear the delta_projection (since we don't have the missing delta)
4. Write a new head.json with the full snapshot checkpoint

This restores the invariant: every referenced delta exists, or no delta is referenced.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _digest(value: object) -> str:
    """Compute canonical SHA256 digest of a value (from operational_gap_ledger.py)."""
    canonical = json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def main() -> int:
    """Rebuild checkpoint to resolve dangling delta reference."""
    root = Path.cwd()
    registry = root / "registry"
    
    head_path = registry / "operational_gap_ledger.head.json"
    jsonl_path = registry / "operational_gap_ledger.jsonl"
    snapshot_path = registry / "operational_gap_ledger.snapshot.json"
    
    if not head_path.exists():
        print(f"ERROR: No head file at {head_path}", file=sys.stderr)
        return 1
    if not jsonl_path.exists():
        print(f"ERROR: No jsonl source at {jsonl_path}", file=sys.stderr)
        return 1
    
    # Load current head to preserve metadata
    head = json.loads(head_path.read_text(encoding="utf-8"))
    
    # Check if delta is referenced but missing
    delta_projection = head.get("delta_projection")
    if not delta_projection:
        print("OK: No delta projection in head; nothing to repair")
        return 0
    
    delta_path_str = delta_projection.get("path")
    from runtime.confined_output import confined_path
    from runtime.operational_gap_ledger import DELTA_DIRECTORY_RELATIVE
    delta_path = confined_path(root / DELTA_DIRECTORY_RELATIVE,
                               root / delta_path_str.replace("\\", "/"),
                               label="ledger checkpoint delta")
    
    if delta_path.exists():
        print(f"OK: Referenced delta exists at {delta_path}")
        return 0
    
    print(f"Dangling delta reference: {delta_path_str}")
    print(f"Rebuilding checkpoint without delta projection...")
    
    # The canonical owner validates the authoritative event chain, holds the
    # ledger lock, and publishes a native sealed snapshot and matching head.
    from runtime.operational_gap_ledger import write_snapshot
    write_snapshot(root)
    print("SUCCESS: Native ledger checkpoint rebuilt from authoritative events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
