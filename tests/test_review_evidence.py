"""The review-evidence contract (ADR-REV1XX-REVIEW-EVIDENCE-001) must be enforceable.

These tests pin the properties that made the five legacy reviews unrecoverable: a review must
name the bytes it judged, name who decided, and fail closed when either is unavailable.
"""
from __future__ import annotations

import hashlib

import pytest

from runtime.review_evidence import (
    ReviewEvidenceError,
    is_current,
    retire,
    review_id,
    validate,
)

BODY = "def f():\n    pass\n"
BODY_SHA = hashlib.sha256(BODY.encode()).hexdigest()


def _record(**overrides):
    record = {
        "schema_version": "px.review-evidence/1.0",
        "finding": {
            "path": "runtime/example.py", "rule": "python-pass",
            "identity_sha256": "a" * 64, "body_sha256": BODY_SHA, "line": 10,
        },
        "decision": "safe_degradation",
        "rationale": "the guard is deliberate",
        "authority": {"kind": "owner", "reference": "instruction-2026-11-01"},
        "policy_version": "policies/example.json@1.0.0",
        "recorded": {"utc": "2026-11-01T00:00:00Z"},
    }
    record.update(overrides)
    return record


def test_a_complete_record_validates_and_gains_an_identity():
    validated = validate(_record())
    assert len(validated["review_id"]) == 64
    assert validated["review_id"] == review_id(_record())


def test_identity_is_deterministic_and_ignores_recording_metadata():
    first = review_id(_record())
    second = review_id(_record(recorded={"utc": "2030-01-01T00:00:00Z"}))
    assert first == second


def test_a_missing_body_fingerprint_is_rejected_not_defaulted():
    record = _record()
    record["finding"] = {key: value for key, value in record["finding"].items()
                         if key != "body_sha256"}
    with pytest.raises(ReviewEvidenceError, match="body_sha256"):
        validate(record)


def test_a_short_body_fingerprint_is_rejected():
    record = _record()
    record["finding"] = {**record["finding"], "body_sha256": "abc"}
    with pytest.raises(ReviewEvidenceError, match="64-character"):
        validate(record)


@pytest.mark.parametrize("decision", ["protocol_contract"])
def test_an_automated_authority_cannot_assert_intent(decision):
    record = _record(decision=decision,
                     authority={"kind": "automated", "reference": "scanner"})
    with pytest.raises(ReviewEvidenceError, match="architectural intent"):
        validate(record)


def test_a_delegated_reviewer_may_assert_intent_when_named():
    record = _record(decision="protocol_contract",
                     authority={"kind": "delegated_reviewer",
                                "reference": "admission:abc123"})
    assert validate(record)["decision"] == "protocol_contract"


def test_authority_reference_is_required():
    record = _record(authority={"kind": "owner", "reference": "  "})
    with pytest.raises(ReviewEvidenceError, match="authority.reference"):
        validate(record)


def test_unknown_decision_and_authority_are_rejected():
    with pytest.raises(ReviewEvidenceError, match="unknown decision"):
        validate(_record(decision="looks_fine"))
    with pytest.raises(ReviewEvidenceError, match="unknown authority kind"):
        validate(_record(authority={"kind": "vibes", "reference": "x"}))


def test_a_record_is_current_only_while_the_body_is_unchanged():
    validated = validate(_record())
    assert is_current(validated, BODY_SHA)
    assert not is_current(validated, hashlib.sha256(b"changed").hexdigest())


def test_a_missing_fingerprint_is_never_current():
    """Legacy records have no fingerprint, so they cannot silently still apply."""
    legacy = _record()
    legacy["finding"] = {**legacy["finding"], "body_sha256": ""}
    assert not is_current(legacy, BODY_SHA)


def test_retirement_is_additive_and_preserves_the_original_identity():
    validated = validate(_record())
    retired = retire(validated, reason="source removed", utc="2026-11-02T00:00:00Z",
                     authority="owner instruction")
    assert retired["decision"] == validated["decision"]
    assert retired["finding"] == validated["finding"]
    assert retired["review_id"] == validated["review_id"]
    assert retired["retired"]["reason"] == "source removed"
    assert not is_current(retired, BODY_SHA), "a retired review must never still apply"


def test_retiring_twice_is_rejected():
    validated = validate(_record())
    retired = retire(validated, reason="a", utc="t", authority="x")
    with pytest.raises(ReviewEvidenceError, match="already retired"):
        retire(retired, reason="b", utc="t", authority="x")
