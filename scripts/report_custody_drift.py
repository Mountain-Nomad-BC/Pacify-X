"""Report which pinned producers drifted since review, and how.

Read-only. Writes nothing. Turns the red gate into a worklist by answering,
for every stale pin: what changed, how much, and what kind of change.

This does not review anything and does not update any pin. It exists so a
reviewer can see the actual scope of outstanding work instead of a count.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _git_blob_at(relative: str, revision: str) -> bytes | None:
    result = subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    return result.stdout if result.returncode == 0 else None


def _reachable_reviewed_bytes(relative: str, pinned: str) -> str | None:
    """Return the commit whose blob matches the pinned hash, if any."""
    revisions = subprocess.run(
        ["git", "rev-list", "--all", "--", relative],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    ).stdout.split()
    for revision in revisions:
        blob = _git_blob_at(relative, revision)
        if blob is not None and hashlib.sha256(blob).hexdigest() == pinned:
            return revision
    return None


def _classify(relative: str, pinned: str, live: str, revision: str | None) -> dict:
    path = ROOT / relative
    live_bytes = path.read_bytes()
    record = {
        "path": relative,
        "pinned_sha256": pinned,
        "live_sha256": live,
        "live_bytes": len(live_bytes),
        "reviewed_bytes_reachable": revision is not None,
        "reviewed_revision": revision,
    }
    if revision is None:
        record["change_kind"] = "unreachable: fresh review required"
        record["diff_lines"] = None
        return record

    reviewed = _git_blob_at(relative, revision) or b""
    record["reviewed_bytes"] = len(reviewed)
    record["byte_delta"] = len(live_bytes) - len(reviewed)
    if reviewed.replace(b"\r\n", b"\n") == live_bytes.replace(b"\r\n", b"\n"):
        record["change_kind"] = "line-ending only"
        record["diff_lines"] = 0
        return record

    # Direct line comparison; no shelling out for a diff.
    old_lines = reviewed.decode("utf-8", "replace").splitlines()
    new_lines = live_bytes.decode("utf-8", "replace").splitlines()
    added = sum(1 for line in new_lines if line not in set(old_lines))
    removed = sum(1 for line in old_lines if line not in set(new_lines))
    record["diff_lines"] = added + removed
    record["lines_added"] = added
    record["lines_removed"] = removed
    record["change_kind"] = "substantive source change"
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, default=None,
                        help="write the full report to this path")
    parser.add_argument("--limit", type=int, default=0,
                        help="print at most N rows (0 = all)")
    args = parser.parse_args()

    from runtime.mutating_producer_custody_reviewed import REVIEWED_PRODUCER_CUSTODY
    from runtime.mutating_producer_registry import REVIEWED_DELEGATED_PUBLICATION

    rows = []
    for relative, record in sorted(REVIEWED_PRODUCER_CUSTODY.items()):
        pinned = record.get("sha256")
        live = _sha(ROOT / relative)
        if not isinstance(pinned, str) or live is None or live == pinned:
            continue
        revision = _reachable_reviewed_bytes(relative, pinned)
        rows.append(_classify(relative, pinned, live, revision))

    delegations = []
    for relative, record in sorted(REVIEWED_DELEGATED_PUBLICATION.items()):
        owner = record.get("owner")
        pinned = record.get("owner_sha256")
        live = _sha(ROOT / owner) if isinstance(owner, str) else None
        if live is None or live == pinned:
            continue
        delegations.append({"producer": relative, "owner": owner,
                            "owner_pinned": pinned, "owner_live": live})

    summary = {
        "pinned_producers": len(REVIEWED_PRODUCER_CUSTODY),
        "stale_producers": len(rows),
        "stale_delegations": len(delegations),
        "reviewed_bytes_reachable": sum(1 for r in rows if r["reviewed_bytes_reachable"]),
        "reviewed_bytes_unreachable": sum(1 for r in rows if not r["reviewed_bytes_reachable"]),
        "line_ending_only": sum(1 for r in rows if r["change_kind"] == "line-ending only"),
        "substantive": sum(1 for r in rows if r["change_kind"] == "substantive source change"),
    }

    print(json.dumps(summary, indent=2))
    print()
    print(f"{'producer':58} {'kind':34} {'lines':>6}")
    shown = rows if not args.limit else rows[: args.limit]
    for row in shown:
        lines = "-" if row["diff_lines"] is None else str(row["diff_lines"])
        print(f"{row['path'][:58]:58} {row['change_kind'][:34]:34} {lines:>6}")
    if args.limit and len(rows) > args.limit:
        print(f"... and {len(rows) - args.limit} more")

    if delegations:
        print("\nstale delegations:")
        for row in delegations:
            print(f"  {row['producer']} -> owner {row['owner']}")

    if args.json:
        args.json.write_text(json.dumps(
            {"summary": summary, "producers": rows, "delegations": delegations},
            indent=2, sort_keys=True), encoding="utf-8")
        print(f"\nwritten: {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
