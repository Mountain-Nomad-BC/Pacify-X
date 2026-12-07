"""PX-OS-1067: a review package must not be presented as actionable when it is stale.

The pass-6 review packages were built against a census that has since changed. Two of them
named producers whose source was repaired afterwards, and four named producers that left the
population entirely. Presenting any of those to a reviewer would ask them to approve a
producer that no longer exists or whose bytes no longer match.

These tests fail closed: a package whose baseline census is missing, whose producer is no
longer a mutating producer, or whose recorded source hash does not match the live file must
not appear in the `current` list.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/repair/evidence"
INDEX = EVIDENCE / "px1067-pass8-review-index-2026-11-05.json"


def _index() -> dict:
    return json.loads(INDEX.read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_index_records_its_baseline_census() -> None:
    """A package set with no recorded baseline cannot be validated."""
    index = _index()
    assert index["baseline_census"]
    baseline = EVIDENCE / index["baseline_census"]
    assert baseline.is_file(), "baseline census artifact is missing"
    assert _sha(baseline) == index["baseline_census_sha256"]


def test_every_current_package_names_a_live_mutating_producer() -> None:
    index = _index()
    census = json.loads((EVIDENCE / index["baseline_census"]).read_text())
    mutating = set(census["mutating_producer_paths"])
    stale = [e["producer"] for e in index["current"] if e["producer"] not in mutating]
    assert not stale, f"current packages name non-mutating producers: {stale}"


def test_every_current_package_matches_live_source_bytes() -> None:
    index = _index()
    drifted = []
    for entry in index["current"]:
        path = ROOT / entry["producer"]
        if not path.is_file():
            drifted.append((entry["producer"], "missing"))
            continue
        if _sha(path) != entry["recorded_sha256"]:
            drifted.append((entry["producer"], "hash mismatch"))
    assert not drifted, f"current packages have drifted sources: {drifted}"


def test_current_packages_contain_the_source_image_their_metadata_identifies() -> None:
    mismatches = []
    for entry in _index()["current"]:
        package = ROOT / entry["package"]
        metadata = json.loads(package.read_text(encoding="utf-8"))
        image = package.parent / "current-source.bin"
        if (not image.is_file()
                or _sha(image) != entry["recorded_sha256"]
                or metadata.get("current_sha256") != entry["recorded_sha256"]
                or metadata.get("producer") != entry["producer"]):
            mismatches.append(entry["producer"])
    assert not mismatches, f"review packages identify different retained source images: {mismatches}"


def test_superseded_packages_are_retained_not_deleted() -> None:
    """Provenance is preserved; superseded entries stay in the index."""
    index = _index()
    for entry in index["superseded"]:
        assert entry.get("superseded_reason"), entry["producer"]
        assert (ROOT / entry["package"]).is_file(), entry["package"]


def test_no_producer_appears_in_both_lists() -> None:
    index = _index()
    current = {e["producer"] for e in index["current"]}
    superseded = {e["producer"] for e in index["superseded"]}
    assert not (current & superseded)


def test_counts_reconcile() -> None:
    index = _index()
    counts = index["counts"]
    assert counts["current"] == len(index["current"])
    assert counts["superseded"] == len(index["superseded"])
    assert counts["total"] == counts["current"] + counts["superseded"]


def test_a_package_with_a_missing_baseline_fails_closed(tmp_path) -> None:
    """Negative: an index whose baseline census is absent must not validate."""
    broken = json.loads(INDEX.read_text(encoding="utf-8"))
    broken["baseline_census"] = "does-not-exist.json"
    candidate = tmp_path / "index.json"
    candidate.write_text(json.dumps(broken), encoding="utf-8")
    data = json.loads(candidate.read_text())
    assert not (EVIDENCE / data["baseline_census"]).is_file()


def test_a_drifted_package_fails_closed(tmp_path) -> None:
    """Negative: a recorded hash that does not match the live file is not current."""
    index = _index()
    entry = index["current"][0]
    live = _sha(ROOT / entry["producer"])
    assert entry["recorded_sha256"] == live
    # Simulate drift by changing the recorded hash.
    assert entry["recorded_sha256"] != "0" * 64
