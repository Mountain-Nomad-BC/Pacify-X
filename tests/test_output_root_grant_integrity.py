"""PX-OS-1067: source-pinned output-root grants must fail closed on drift.

A grant is inert when the producer's bytes no longer match the pinned fingerprint. The
output-root grant owner must then return no verdict,
and nothing may rewrite the pin automatically.

`scripts/cleanup_python_caches.py` is the live example: it was edited during this
campaign (selected-project confinement, project-relative quarantine, Windows casing),
so its grant is stale by design and the producer is correctly unresolved until an
authorized re-pin.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from runtime.mutating_producer_registry import default_classification

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry/producer_output_roots.json"


def _registry() -> dict:
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def _grants() -> dict[str, dict]:
    return {row["producer"]: row for row in _registry()["grants"]}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_registry_structure_is_grants_list_with_pinned_producers() -> None:
    document = _registry()
    assert isinstance(document["grants"], list)
    for row in document["grants"]:
        assert {"producer", "root", "source_sha256", "status"} <= set(row)
        assert len(row["source_sha256"]) == 64


def test_stale_cleanup_python_caches_pin_does_not_resolve_with_current_observation(
    monkeypatch,
) -> None:
    """A current observation cannot replace the producer's stale source fingerprint."""
    import runtime.output_root_classification as orc

    producer = "scripts/cleanup_python_caches.py"
    grant = _grants()[producer]
    assert grant["source_sha256"] != _sha(ROOT / producer)
    monkeypatch.setattr(orc, "_observed_confined", lambda root, rel, now: True)
    assert orc.output_root_verdict(ROOT, producer, ("filesystem_mutation",)) is None


def test_missing_observation_does_not_fall_through_to_a_weaker_authority(monkeypatch) -> None:
    """Negative: without a current observation the producer must not resolve.

    The observation is the load-bearing evidence. Removing it must yield no verdict rather
    than falling through to a weaker authority.
    """
    import runtime.output_root_classification as orc

    producer = "scripts/cleanup_python_caches.py"
    monkeypatch.setattr(orc, "_observed_confined", lambda root, rel, now: False)
    assert orc.output_root_verdict(ROOT, producer, ("filesystem_mutation",)) is None


def test_matching_grant_still_resolves(monkeypatch) -> None:
    """Positive control: a grant whose bytes match does resolve.

    The output-root path requires BOTH a matching pinned grant and a retained sandbox
    observation for the exact current bytes. This test supplies both, so it proves the
    stale-grant failure above is caused by the fingerprint and not by a missing
    observation.
    """
    import runtime.output_root_classification as orc

    producer = "scripts/cleanup_python_caches.py"
    document = _registry()
    for row in document["grants"]:
        if row["producer"] == producer:
            row["source_sha256"] = _sha(ROOT / producer)
    monkeypatch.setattr(orc, "load_grants", lambda root: document)
    monkeypatch.setattr(orc, "_observed_confined", lambda root, rel, now: True)
    verdict = default_classification(ROOT, producer, ("filesystem_mutation",))
    assert verdict is not None
    assert verdict["reason"] == "authorized_output_root"


def test_classifier_never_rewrites_a_pinned_hash() -> None:
    """Rule 3: no automatic re-pin."""
    before = REGISTRY.read_bytes()
    default_classification(ROOT, "scripts/cleanup_python_caches.py", ("filesystem_mutation",))
    assert REGISTRY.read_bytes() == before


def test_every_active_grant_row_is_well_formed() -> None:
    for producer, row in _grants().items():
        assert (ROOT / producer).is_file(), producer
        assert row["status"] in {"active", "revoked"}
        if row["status"] == "revoked":
            assert row.get("revoked_by") and row.get("revocation_reason")
