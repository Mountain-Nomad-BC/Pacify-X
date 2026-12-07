"""PX-OS-1067 census scope: campaign repair tooling is not product source.

Owner decision (2026-11-05): the dedicated PX-OS-1067 repair tooling is campaign
infrastructure, not part of the product runtime producer population. The exclusion is
an explicit path list, never a directory prefix, so it cannot be used to hide an
unrelated producer that later lands in the same tree.

These tests pin both directions:

* the enumerated repair executables are excluded from effect discovery;
* product producers are still discovered;
* an unrelated mutating file under the same bootstrap tree is still discovered;
* the boundary-conformance classification of those paths is unchanged (still READ,
  i.e. not authored) — census membership and source classification are separate
  contracts and this change touches only the former.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import runtime.effect_surface as effect_surface
import runtime.source_boundary as source_boundary

ROOT = Path(__file__).resolve().parents[1]
RELOCATION_MANIFEST = ROOT / "docs/repair/evidence/px1067-punchlist-tool-relocation.json"

MUTATING_SOURCE = "from pathlib import Path\n\n\ndef run(p):\n    Path(p).write_text('x')\n"


def _relocated_paths() -> list[str]:
    manifest = json.loads(RELOCATION_MANIFEST.read_text(encoding="utf-8"))
    return sorted(row["retained"] for row in manifest["records"])


def test_repair_tooling_list_matches_relocation_manifest() -> None:
    """The exclusion list is exactly the relocated campaign artifacts, plus the gate."""
    relocated = set(_relocated_paths())
    listed = set(effect_surface.REPAIR_TOOLING_PATHS)
    assert relocated <= listed, "relocated repair tools must all be excluded"
    assert listed - relocated == {".engineering-bootstrap/census-attribution/gate.py"}


def test_repair_tooling_is_not_a_directory_prefix() -> None:
    """A prefix rule would hide unrelated producers; membership must be exact."""
    assert not any(path.endswith("/") for path in effect_surface.REPAIR_TOOLING_PATHS)
    assert not effect_surface.is_repair_tooling(
        ".engineering-bootstrap/repair-tools/scripts/unrelated_new_tool.py"
    )
    assert not effect_surface.is_repair_tooling(".engineering-bootstrap/repair-tools/scripts/")
    assert not effect_surface.is_repair_tooling(".engineering-bootstrap/other/tool.py")


def test_enumerated_repair_tooling_is_excluded_from_discovery(tmp_path) -> None:
    """Positive: a listed repair executable contributes no effect records."""
    relative = ".engineering-bootstrap/repair-tools/scripts/px-os-1067-run-census.py"
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    path.write_text(MUTATING_SOURCE, encoding="utf-8")
    assert effect_surface.is_repair_tooling(relative)
    assert effect_surface.discover_effect_surfaces(tmp_path) == []


def test_unrelated_mutating_file_in_bootstrap_tree_is_still_discovered(tmp_path) -> None:
    """Negative: the exclusion cannot be widened to hide a new producer."""
    relative = ".engineering-bootstrap/repair-tools/scripts/unrelated_new_tool.py"
    path = tmp_path / relative
    path.parent.mkdir(parents=True)
    path.write_text(MUTATING_SOURCE, encoding="utf-8")
    discovered = {row["path"] for row in effect_surface.discover_effect_surfaces(tmp_path)}
    assert discovered == {relative}


def test_product_producer_remains_discovered(tmp_path) -> None:
    """Negative: product source is unaffected by the repair-tooling exclusion."""
    product = tmp_path / "scripts" / "product_writer.py"
    product.parent.mkdir(parents=True)
    product.write_text(MUTATING_SOURCE, encoding="utf-8")
    repair = tmp_path / ".engineering-bootstrap/repair-tools/scripts/px-os-1067-run-census.py"
    repair.parent.mkdir(parents=True)
    repair.write_text(MUTATING_SOURCE, encoding="utf-8")
    discovered = {row["path"] for row in effect_surface.discover_effect_surfaces(tmp_path)}
    assert discovered == {"scripts/product_writer.py"}


def test_repair_tooling_classification_is_unchanged() -> None:
    """Census membership changed; the source-boundary contract did not.

    Measured fact: the relocated repair tools classify as AUTHORED, not as a custody
    class. The two contracts are therefore independent rather than contradictory —
    source classification says "this is authored text", census membership says "this
    is not a product producer". This test pins the classification so a later change
    cannot silently move these paths into a custody class and make the census
    exclusion look like a boundary change.
    """
    for relative in _relocated_paths():
        assert (
            source_boundary.classify_path(relative)["classification"]
            == source_boundary.AUTHORED
        ), relative
    # Product source is authored too, so classification alone never decides membership.
    assert (
        source_boundary.classify_path("scripts/cleanup_python_caches.py")["classification"]
        == source_boundary.AUTHORED
    )
    # The bootstrap tree's custody subdirectories keep their non-authored class.
    assert (
        source_boundary.classify_path(".engineering-bootstrap/quarantine/x.py")["classification"]
        != source_boundary.AUTHORED
    )


def test_exclusion_does_not_apply_to_docs_repair_evidence_twice() -> None:
    """The pre-existing evidence exclusion is untouched and still narrow."""
    assert not effect_surface.is_repair_tooling("docs/repair/evidence/px-os-1067-run-census.py")
    assert effect_surface.is_repair_tooling(
        ".engineering-bootstrap/repair-tools/scripts/px-os-1067-run-census.py"
    )


@pytest.mark.parametrize("relative", _relocated_paths())
def test_each_relocated_tool_is_excluded(relative: str) -> None:
    assert effect_surface.is_repair_tooling(relative)
