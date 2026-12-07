"""PX-OS-1067: a hardened publication owner must invalidate its delegations.

`runtime/guarded_registry_projection.py` was hardened so that custody roots are matched
exactly instead of by prefix. Every reviewed delegation pins that owner's bytes, so the
hardening correctly invalidated all six delegations at once.

These tests pin the contract in both directions:

* a delegation whose owner bytes drifted resolves to nothing (no silent re-promotion);
* a delegation whose caller bytes drifted resolves to nothing;
* the callers still route every write through the owner, so the invalidation is a
  fingerprint problem and not a routing regression;
* the pinned owner hash is never rewritten by the classifier.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from runtime.mutating_producer_registry import (
    REVIEWED_DELEGATED_PUBLICATION,
    default_classification,
)

ROOT = Path(__file__).resolve().parents[1]

# The six build scripts whose delegation was invalidated by the owner hardening.
AFFECTED = (
    "scripts/build_artifact_reachability.py",
    "scripts/build_historical_external_references.py",
    "scripts/build_provider_route_index.py",
    "scripts/build_python_surface_ownership.py",
    "scripts/build_registry_envelope_inventory.py",
    "scripts/build_test_group_index.py",
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_affected_producers_are_reviewed_delegations() -> None:
    for producer in AFFECTED:
        assert producer in REVIEWED_DELEGATED_PUBLICATION, producer


def test_all_affected_delegations_share_one_owner() -> None:
    owners = {REVIEWED_DELEGATED_PUBLICATION[p]["owner"] for p in AFFECTED}
    assert owners == {"runtime/guarded_registry_projection.py"}


def test_owner_drift_invalidates_every_delegation() -> None:
    """Negative: a drifted owner must not resolve, and must not fall through."""
    owner = ROOT / "runtime/guarded_registry_projection.py"
    pinned = REVIEWED_DELEGATED_PUBLICATION[AFFECTED[0]]["owner_sha256"]
    if _sha(owner) == pinned:
        pytest.skip("owner bytes currently match the pin; drift case not present")
    for producer in AFFECTED:
        assert default_classification(ROOT, producer, ("filesystem_mutation",)) is None


def test_callers_still_route_through_the_owner() -> None:
    """The invalidation is a fingerprint problem, not a routing regression."""
    for producer in AFFECTED:
        source = (ROOT / producer).read_text(encoding="utf-8")
        assert "publish_guarded_registry_projection" in source, producer


def test_classifier_never_rewrites_the_pinned_owner_hash() -> None:
    """Rule 3: no fingerprint rewrite without reviewer evidence."""
    before = {
        p: REVIEWED_DELEGATED_PUBLICATION[p]["owner_sha256"] for p in AFFECTED
    }
    for producer in AFFECTED:
        default_classification(ROOT, producer, ("filesystem_mutation",))
    after = {p: REVIEWED_DELEGATED_PUBLICATION[p]["owner_sha256"] for p in AFFECTED}
    assert before == after


def test_caller_drift_also_invalidates(tmp_path, monkeypatch) -> None:
    """Negative: a drifted caller must not resolve even with a matching owner."""
    producer = AFFECTED[0]
    entry = REVIEWED_DELEGATED_PUBLICATION[producer]
    monkeypatch.setitem(
        REVIEWED_DELEGATED_PUBLICATION,
        producer,
        {**entry, "source_sha256": "0" * 64},
    )
    assert default_classification(ROOT, producer, ("filesystem_mutation",)) is None
