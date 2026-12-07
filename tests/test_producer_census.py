"""The canonical census must be deterministic and its definitions must not drift.

Six incompatible figures were published across this campaign because each session counted over a
slightly different population. These tests pin the definitions, not the counts: the counts move
when the tree moves, and a test that pins them would have to be edited on every legitimate change.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from runtime.producer_census import SCHEMA_VERSION, census

ROOT = Path(__file__).resolve().parents[1]


def test_census_is_deterministic():
    """Two runs over the same tree produce identical output."""
    first = census(ROOT)
    second = census(ROOT)
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)


def test_census_reports_every_definition():
    result = census(ROOT)
    assert result["schema_version"] == SCHEMA_VERSION
    for key in ("effect_record", "producer", "mutating_producer", "resolved", "gate_finding"):
        assert result["definitions"][key], key


def test_resolved_plus_unresolved_equals_mutating_producers():
    """The classification denominator must close exactly."""
    result = census(ROOT)
    assert result["resolved"] + result["unresolved"] == result["mutating_producers"]
    assert result["registry_classified"] == result["resolved"]
    assert result["registry_unclassified"] == result["unresolved"]


def test_unresolved_by_family_sums_to_unresolved():
    result = census(ROOT)
    assert sum(result["unresolved_by_family"].values()) == result["unresolved"]
    assert len(result["unresolved_paths"]) == result["unresolved"]


def test_resolved_by_reason_sums_to_resolved():
    result = census(ROOT)
    assert sum(result["resolved_by_reason"].values()) == result["resolved"]


def test_a_process_only_producer_is_not_a_mutating_producer():
    """The distinction that caused the drift, exercised on a synthetic tree.

    A file whose only effect is a process spawn is a `producer` (it has an effect record) but not
    a `mutating_producer`, so it must not enter the classification denominator.
    """
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "runtime").mkdir()
        (root / "runtime/registry.py").write_text("", encoding="utf-8")
        (root / "registry").mkdir()
        (root / "registry/effect_surface_ownership.json").write_text(
            json.dumps({"schema_version": "1.0", "record_count": 0, "records": []}),
            encoding="utf-8")
        (root / "scripts").mkdir()
        (root / "scripts/spawner.py").write_text(
            "import subprocess\n\n"
            "def run():\n"
            "    subprocess.run(['echo'], check=True)\n",
            encoding="utf-8")
        result = census(root)
        assert result["producers_any_effect"] >= 1
        assert "scripts/spawner.py" not in result["unresolved_paths"]
        assert result["mutating_producers"] <= result["producers_any_effect"]
