"""Versioned review-evidence records (ADR-REV1XX-REVIEW-EVIDENCE-001).

A review states a decision about **specific bytes**. Without a fingerprint of those bytes the
decision cannot be attributed, which is why five legacy reviews are stale and unrecoverable.

This module is the schema and its validation only. It writes no review and approves nothing: a
record is produced by whoever decides, and this module refuses to let that decision be
unattributed or self-certifying.

Design rules enforced here:

* a record must name the bytes it judged (`body_sha256`);
* a record must name its authority, and an `automated` authority may not assert a claim about
  architectural intent (`protocol_contract`);
* retirement is additive — never a deletion;
* staleness fails closed: a record whose body no longer matches does not apply.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

SCHEMA_VERSION = "px.review-evidence/1.0"

# Decisions that assert something about intent. Only a human-delegated authority may make them.
INTENT_DECISIONS = frozenset({"protocol_contract"})
DECISIONS = frozenset({
    "protocol_contract",
    "safe_degradation",
    "expected_control_flow",
    "incomplete",
})
AUTHORITY_KINDS = frozenset({"owner", "delegated_reviewer", "automated"})

REQUIRED = (
    "schema_version",
    "finding",
    "decision",
    "rationale",
    "authority",
    "policy_version",
    "recorded",
)


class ReviewEvidenceError(ValueError):
    """Raised when a review-evidence record is invalid or unattributable."""


def canonical(payload: Mapping[str, Any]) -> bytes:
    """Deterministic serialisation: sorted keys, UTF-8, no trailing space."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def review_id(record: Mapping[str, Any]) -> str:
    """Identity over the immutable decision body only.

    `recorded` and `retired` are excluded: two reviewers reaching the same decision about the
    same bytes with the same authority reference are the same review, and a retirement is not
    a new decision.
    """
    body = {key: value for key, value in record.items()
            if key not in {"review_id", "recorded", "retired", "supersedes"}}
    body.pop("schema_version", None)
    return hashlib.sha256(canonical(body)).hexdigest()


def validate(record: Mapping[str, Any]) -> dict[str, Any]:
    """Return the validated record, or raise with the exact reason it is inadmissible."""
    if not isinstance(record, Mapping):
        raise ReviewEvidenceError("review evidence must be an object")
    missing = [key for key in REQUIRED if key not in record]
    if missing:
        raise ReviewEvidenceError(f"missing required fields: {missing}")
    if record["schema_version"] != SCHEMA_VERSION:
        raise ReviewEvidenceError(f"unsupported schema version {record['schema_version']!r}")

    finding = record["finding"]
    if not isinstance(finding, Mapping):
        raise ReviewEvidenceError("finding must be an object")
    for key in ("path", "rule", "identity_sha256", "body_sha256", "line"):
        if key not in finding:
            raise ReviewEvidenceError(f"finding.{key} is required")
    digest = finding["body_sha256"]
    if not isinstance(digest, str) or len(digest) != 64:
        raise ReviewEvidenceError(
            "finding.body_sha256 must be a 64-character fingerprint; a review that does not "
            "name the bytes it judged cannot be attributed")
    if not isinstance(finding["line"], int) or finding["line"] < 1:
        raise ReviewEvidenceError("finding.line must be a positive integer")

    if record["decision"] not in DECISIONS:
        raise ReviewEvidenceError(f"unknown decision {record['decision']!r}")
    if not str(record["rationale"]).strip():
        raise ReviewEvidenceError("rationale must be non-empty")

    authority = record["authority"]
    if not isinstance(authority, Mapping):
        raise ReviewEvidenceError("authority must be an object")
    kind = authority.get("kind")
    if kind not in AUTHORITY_KINDS:
        raise ReviewEvidenceError(f"unknown authority kind {kind!r}")
    if not str(authority.get("reference") or "").strip():
        raise ReviewEvidenceError("authority.reference is required")
    if kind == "automated" and record["decision"] in INTENT_DECISIONS:
        raise ReviewEvidenceError(
            f"an automated authority may not assert {record['decision']!r}: it is a claim "
            "about architectural intent")

    if not str(record["policy_version"]).strip():
        raise ReviewEvidenceError("policy_version is required")

    retired = record.get("retired")
    if retired is not None:
        if not isinstance(retired, Mapping):
            raise ReviewEvidenceError("retired must be an object when present")
        for key in ("reason", "utc", "authority"):
            if not str(retired.get(key) or "").strip():
                raise ReviewEvidenceError(f"retired.{key} is required")

    return {
        **dict(record),
        "review_id": review_id(record),
    }


def is_current(record: Mapping[str, Any], current_body_sha256: str) -> bool:
    """A record applies only while the body it judged is still the body on disk.

    Retirement, missing fingerprints and mismatches all return False — the site is then
    unreviewed, never silently still-reviewed.
    """
    if record.get("retired"):
        return False
    finding = record.get("finding") or {}
    fingerprint = finding.get("body_sha256")
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        return False
    return fingerprint == current_body_sha256


def retire(record: Mapping[str, Any], *, reason: str, utc: str,
           authority: str) -> dict[str, Any]:
    """Additive retirement: every other field is preserved byte-for-byte."""
    if record.get("retired"):
        raise ReviewEvidenceError("review is already retired")
    for name, value in (("reason", reason), ("utc", utc), ("authority", authority)):
        if not str(value).strip():
            raise ReviewEvidenceError(f"retired.{name} is required")
    return {**dict(record), "retired": {"reason": reason, "utc": utc, "authority": authority}}
