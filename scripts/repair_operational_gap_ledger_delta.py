#!/usr/bin/env python
"""Repair operational ledger delta orphan through governed checkpoint rebuild.

INVARIANT: A retained operational_gap_ledger.head.json with delta_projection
must preserve its exact referenced delta file through any lifecycle operation.

This script:
1. Validates the current head.json schema
2. Extracts the delta reference
3. Reconstructs the delta from the primary jsonl (the governed source)
4. Validates exact SHA256 match
5. Atomically creates the delta if missing

The delta is the exact binary concatenation of canonical-encoded events.
Canonical encoding: json.dumps(event, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\\n'
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from runtime.secure_publish import atomic_write_bytes


def _sha256_bytes(data: bytes) -> str:
    """Compute SHA256 of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def _encode_event_canonically(event: dict) -> bytes:
    """Encode event using the exact schema from operational_gap_ledger.py line 3283."""
    encoded = json.dumps(
        event, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8") + b"\n"
    return encoded


def main() -> int:
    """Repair the dangling delta through governed reconstruction."""
    root = Path.cwd()
    registry = root / "registry"
    
    # Step 1: Load and validate head
    head_path = registry / "operational_gap_ledger.head.json"
    if not head_path.exists():
        print(f"ERROR: No head file at {head_path}", file=sys.stderr)
        return 1
    
    try:
        head = json.loads(head_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"ERROR: Could not read head: {error}", file=sys.stderr)
        return 1
    if not isinstance(head, dict):
        print("ERROR: Head must be a JSON object", file=sys.stderr)
        return 1
    delta_projection = head.get("delta_projection")
    if not isinstance(delta_projection, dict):
        print("ERROR: No delta_projection in head", file=sys.stderr)
        return 1
    
    delta_path_str = delta_projection.get("path")
    expected_sha = delta_projection.get("sha256")
    expected_count = delta_projection.get("event_count")
    
    if not isinstance(delta_path_str, str) or not delta_path_str or not expected_sha or expected_count is None:
        print(f"ERROR: Incomplete delta_projection: {delta_projection}", file=sys.stderr)
        return 1
    if type(expected_count) is not int or expected_count < 0:
        print("ERROR: event_count must be a nonnegative integer", file=sys.stderr)
        return 1
    
    # Step 2: Resolve delta path
    from runtime.confined_output import confined_path
    from runtime.operational_gap_ledger import DELTA_DIRECTORY_RELATIVE

    try:
        # The canonical head stores a project-relative reference, including
        # registry/. Do not accidentally prepend registry/ a second time.
        delta_path = confined_path(
            root / DELTA_DIRECTORY_RELATIVE,
            root / delta_path_str.replace("\\", "/"),
            label="ledger checkpoint delta",
        )
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Delta reference: {delta_path_str}")
    print(f"Expected SHA256: {expected_sha}")
    print(f"Expected event count: {expected_count}")
    
    # Step 3: Check if delta already exists
    if delta_path.exists():
        actual_sha = _sha256_bytes(delta_path.read_bytes())
        if actual_sha == expected_sha:
            print(f"OK: Delta already exists with correct hash")
            return 0
        else:
            print(f"ERROR: Delta exists but SHA mismatch")
            print(f"  Expected: {expected_sha}")
            print(f"  Actual:   {actual_sha}")
            return 1
    
    print(f"Rebuilding missing delta: {delta_path.name}")
    
    # Step 4: Load and decode events from jsonl
    jsonl_path = registry / "operational_gap_ledger.jsonl"
    if not jsonl_path.exists():
        print(f"ERROR: No jsonl source at {jsonl_path}", file=sys.stderr)
        return 1
    
    events_to_encode = []
    try:
        with jsonl_path.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if len(events_to_encode) >= expected_count:
                    break
                event = json.loads(line.strip())
                if not isinstance(event, dict):
                    print(f"ERROR: Source line {i + 1} must be a JSON object", file=sys.stderr)
                    return 1
                events_to_encode.append(event)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"ERROR: Could not read ledger source: {error}", file=sys.stderr)
        return 1
    
    print(f"Loaded {len(events_to_encode)} events from jsonl")
    
    if len(events_to_encode) != expected_count:
        print(f"ERROR: Event count mismatch")
        print(f"  Expected: {expected_count}")
        print(f"  Got:      {len(events_to_encode)}")
        return 1
    
    # Step 5: Re-encode canonically and concatenate
    encoded_events = []
    for event in events_to_encode:
        encoded = _encode_event_canonically(event)
        encoded_events.append(encoded)
    
    delta_bytes = b"".join(encoded_events)
    print(f"Canonical encoding: {len(delta_bytes)} bytes from {len(events_to_encode)} events")
    
    # Step 6: Verify hash BEFORE writing
    actual_sha = _sha256_bytes(delta_bytes)
    if actual_sha != expected_sha:
        print(f"ERROR: Reconstructed delta SHA mismatch")
        print(f"  Expected: {expected_sha}")
        print(f"  Got:      {actual_sha}")
        print(f"\nThis indicates the delta cannot be reconstructed from the jsonl.")
        print(f"The jsonl may have been modified or the delta was built from other events.")
        return 1
    
    # The existing secure publisher owns exclusive staging and failure cleanup.
    # Never reuse or reclaim a pre-existing fixed-name .tmp file.
    try:
        atomic_write_bytes(delta_path, delta_bytes)
        print(f"SUCCESS: Delta rebuilt and verified")
        print(f"  Path: {delta_path}")
        print(f"  Size: {delta_path.stat().st_size} bytes")
        print(f"  SHA256: {actual_sha}")
        return 0
        
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
