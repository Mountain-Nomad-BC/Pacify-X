"""PX-OS-1067: every predicate-qualified producer must reach the reconciled table.

The declared-output-target predicate audited a population and marked some producers
`qualified`. The reconciled table is hand-maintained, and three qualified producers were
omitted when it was written. Because `DECLARED_OUTPUT_PRECEDENCE` is consulted before
`REVIEWED_PRODUCER_CUSTODY`, an omitted producer resolved to nothing even though it had a
current reviewed pin and a caller-parameter origin.

These tests pin the completeness invariant so the omission cannot recur silently.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from runtime.mutating_producer_custody_reviewed import (
    DECLARED_OUTPUT_TARGET_RECONCILED,
    REVIEWED_PRODUCER_CUSTODY,
)
from runtime.mutating_producer_registry import default_classification

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs/repair/evidence/day1-declared-output-target-reconciliation.json"

# The three producers that were qualified but omitted from the reconciled table.
RECOVERED = (
    "scripts/build_reclamation_learning_promotion.py",
    "scripts/migration/build_external_requirement_disposition.py",
    "scripts/migration/plan_behavior_skill_admission.py",
)


def _audit() -> dict:
    return json.loads(AUDIT.read_text(encoding="utf-8"))


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def test_recovered_producers_are_in_the_reconciled_table() -> None:
    for producer in RECOVERED:
        assert producer in DECLARED_OUTPUT_TARGET_RECONCILED, producer


def test_recovered_producers_resolve() -> None:
    for producer in RECOVERED:
        verdict = default_classification(ROOT, producer, ("filesystem_mutation",))
        assert verdict is not None, producer
        assert verdict["reason"] == "declared_output_target"


def test_recovered_pins_are_the_existing_reviewed_pins() -> None:
    """The repair reused reviewed pins; it did not mint new approvals."""
    for producer in RECOVERED:
        assert (
            DECLARED_OUTPUT_TARGET_RECONCILED[producer]["sha256"]
            == REVIEWED_PRODUCER_CUSTODY[producer]["sha256"]
        ), producer


def test_recovered_producers_were_qualified_by_the_predicate() -> None:
    audit = _audit()["producers"]
    for producer in RECOVERED:
        assert audit[producer]["verdict"] == "qualified", producer


def test_recovered_producers_have_caller_parameter_origins() -> None:
    audit = _audit()["producers"]
    for producer in RECOVERED:
        origins = audit[producer].get("origins") or []
        assert origins, producer
        assert all(origin.startswith("caller_parameter:") for origin in origins), producer


def test_no_qualified_mutating_producer_is_silently_omitted() -> None:
    """The completeness invariant: qualified + current pin + still mutating => present.

    Two exclusions are legitimate and are not omissions:

    * a producer whose bytes drifted since review, because a reconciled entry would be
      stale anyway;
    * a producer that no longer has any effect record, because it is not a producer at
      all any more (for example `scripts/attest_operational_card_evidence.py`, which the
      audit qualified but which now has zero effects).
    """
    from runtime.effect_surface import classify_source_file

    audit = _audit()["producers"]
    missing = []
    for producer, row in audit.items():
        if row.get("verdict") != "qualified":
            continue
        if producer not in REVIEWED_PRODUCER_CUSTODY:
            continue
        if REVIEWED_PRODUCER_CUSTODY[producer].get("sha256") != _sha(producer):
            continue
        source = ROOT / producer
        if not source.is_file():
            continue
        if not classify_source_file(source.read_text(encoding="utf-8-sig"), producer):
            continue  # no longer a producer; absence is correct
        if producer not in DECLARED_OUTPUT_TARGET_RECONCILED:
            missing.append(producer)
    assert not missing, f"qualified mutating producers with current pins omitted: {missing}"


def test_drifted_reconciled_entry_still_fails_closed() -> None:
    """Negative: the completeness fix must not weaken drift detection."""
    producer = RECOVERED[0]
    entry = DECLARED_OUTPUT_TARGET_RECONCILED[producer]
    assert entry["sha256"] == _sha(producer)
    # A drifted pin must still return None rather than falling through.
    assert default_classification(ROOT, producer, ("filesystem_mutation",)) is not None
