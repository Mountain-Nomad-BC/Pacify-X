"""The output-root contract and its ten revocation points (ADR-…-PRODUCER-OUTPUT-ROOT-001).

The contract exists so that a producer cannot acquire write authority by declaring a root, and
so that authority, once withdrawn, actually stops writes rather than merely being absent from a
table. Every test below is a way that could fail.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from runtime.output_roots import (
    OutputRootError,
    contained_in,
    load_registry,
    register,
    resolve_grant,
    revoke,
    validate_registry,
)

SCHEMA = "px.producer-output-roots/1.0"
PRODUCER = "scripts/example_generator.py"
SOURCE = "from pathlib import Path\n\ndef main(out: Path) -> None:\n    out.write_text('x')\n"
NOW = "2026-11-01T00:00:00Z"


def _tree(tmp_path: Path) -> tuple[Path, str]:
    (tmp_path / "scripts").mkdir()
    target = tmp_path / PRODUCER
    target.write_text(SOURCE, encoding="utf-8")
    return tmp_path, hashlib.sha256(target.read_bytes()).hexdigest()


def _grant(root: Path, digest: str, *, output_root: str = "reports") -> dict:
    return register(root, producer=PRODUCER, source_sha256=digest,
                    output_root=output_root, owner="release-owner",
                    granted_by="owner instruction 2026-11-01", granted_at=NOW,
                    retention="durable-projection")


def test_an_empty_registry_is_a_valid_starting_state(tmp_path: Path) -> None:
    document = load_registry(tmp_path)
    assert document["roots"] == {} and document["grants"] == []


def test_a_producer_cannot_grant_itself(tmp_path: Path) -> None:
    root, _ = _tree(tmp_path)
    with pytest.raises(OutputRootError, match="no active grant"):
        revoke(root, producer=PRODUCER, output_root="reports",
               revoked_by="x", revoked_at=NOW, reason="y")
    assert load_registry(root)["grants"] == []


def test_registration_requires_the_reviewed_source_bytes(tmp_path: Path) -> None:
    root, _ = _tree(tmp_path)
    with pytest.raises(OutputRootError, match="does not match"):
        _grant(root, "0" * 64)


def test_a_granted_producer_resolves_inside_its_root(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    grant, reason = resolve_grant(document, producer=PRODUCER, source_sha256=digest,
                                  root="reports", destination="reports/out.json",
                                  now_utc=NOW)
    assert reason == "granted" and grant is not None
    assert grant["status"] == "active"


def test_write_classes_have_independent_grants_for_one_producer(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = register(
        root,
        producer=PRODUCER,
        source_sha256=digest,
        output_root="reports",
        owner="report-owner",
        granted_by="report-owner instruction",
        granted_at=NOW,
        retention="durable-projection",
        write_class="report",
    )
    document = register(
        root,
        producer=PRODUCER,
        source_sha256=digest,
        output_root="state",
        owner="state-owner",
        granted_by="state-owner instruction",
        granted_at=NOW,
        retention="append-only-evidence",
        write_class="state",
    )

    report_grant, report_reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
        write_class="report",
    )
    state_grant, state_reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="state",
        destination="state/receipt.json",
        now_utc=NOW,
        write_class="state",
    )

    assert validate_registry(document) == []
    assert report_reason == state_reason == "granted"
    assert report_grant is not None and state_grant is not None
    assert report_grant["write_class"] == "report"
    assert state_grant["write_class"] == "state"


def test_a_write_class_grant_cannot_authorize_another_class(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)

    grant, reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
        write_class="state",
    )

    assert grant is None
    assert reason == "no_grant_for_producer"


def test_unknown_registry_versions_fail_closed(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["schema_version"] = "px.producer-output-roots/2.0"

    grant, reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
    )

    assert grant is None
    assert reason == "unsupported_registry_version"
    assert any("unsupported output-root registry version" in error for error in validate_registry(document))


def test_legacy_grants_are_confined_to_the_default_write_class(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["grants"][0].pop("write_class")

    grant, reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
        write_class="default",
    )
    other, other_reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
        write_class="state",
    )

    assert reason == "granted" and grant is not None
    assert other is None and other_reason == "no_grant_for_producer"


def test_one_write_class_cannot_be_granted_across_multiple_roots(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["roots"]["state"] = {
        "owner": "state-owner",
        "granted_by": "owner instruction",
        "granted_at": NOW,
        "retention": "append-only-evidence",
        "invocation_model": "stateless",
    }
    document["grants"].append({
        **document["grants"][0],
        "root": "state",
    })

    errors = validate_registry(document)

    assert any("active grants for multiple roots" in error for error in errors)


def test_the_root_itself_is_contained_but_a_sibling_prefix_is_not() -> None:
    assert contained_in("reports", "reports/out.json")
    assert not contained_in("reports", "reports-archive/out.json")
    assert not contained_in("reports", "reports/../secrets.json")
    assert not contained_in("a/b", "a")


def test_a_root_cannot_be_its_own_write_destination() -> None:
    """A grant authorizes writes *under* a root, never onto the root entry itself."""
    assert not contained_in("reports", "reports")
    assert not contained_in("reports", "reports/")
    assert contained_in("reports", "reports/") is False


def test_traversal_escape_is_refused(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    _, reason = resolve_grant(document, producer=PRODUCER, source_sha256=digest,
                                       root="reports", destination="reports/../../etc/passwd",
                                       now_utc=NOW)
    assert reason == "destination_outside_root"


def test_an_unknown_root_grants_nothing(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    _, reason = resolve_grant(document, producer=PRODUCER, source_sha256=digest,
                                       root="somewhere-else", destination="somewhere-else/x",
                                       now_utc=NOW)
    assert reason == "unauthorized_root"


def test_source_drift_invalidates_the_grant(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    _, reason = resolve_grant(document, producer=PRODUCER, source_sha256="1" * 64,
                                       root="reports", destination="reports/out.json",
                                       now_utc=NOW)
    assert reason == "grant_source_drift"


def test_expiry_is_distinct_from_revocation(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["grants"][0]["expires_utc"] = "2026-11-02T00:00:00Z"
    _, reason = resolve_grant(document, producer=PRODUCER, source_sha256=digest,
                                       root="reports", destination="reports/out.json",
                                       now_utc="2027-01-01T00:00:00Z")
    assert reason == "grant_expired"


def test_revocation_stops_the_write_and_is_reported_as_revocation(tmp_path: Path) -> None:
    """Point 5 and point 9: an active write is refused, and replay cites revocation."""
    root, digest = _tree(tmp_path)
    _grant(root, digest)
    revoke(root, producer=PRODUCER, output_root="reports",
           revoked_by="owner instruction 2026-11-02", revoked_at=NOW, reason="project ended")
    document = load_registry(root)
    grant, reason = resolve_grant(document, producer=PRODUCER, source_sha256=digest,
                                  root="reports", destination="reports/out.json",
                                  now_utc=NOW)
    assert grant is None
    assert reason == "grant_revoked", "replay must cite revocation, not absence"
    revoked = [item for item in document["grants"] if item["status"] == "revoked"]
    assert revoked and revoked[0]["revoked_by"]


def test_revocation_is_scoped_to_its_write_class(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    _grant(root, digest, output_root="reports")
    register(
        root,
        producer=PRODUCER,
        source_sha256=digest,
        output_root="state",
        owner="state-owner",
        granted_by="state-owner instruction",
        granted_at=NOW,
        retention="append-only-evidence",
        write_class="state",
    )
    revoke(
        root,
        producer=PRODUCER,
        output_root="state",
        revoked_by="state-owner",
        revoked_at=NOW,
        reason="state class retired",
        write_class="state",
    )
    document = load_registry(root)

    report_grant, report_reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="reports",
        destination="reports/out.json",
        now_utc=NOW,
    )
    state_grant, state_reason = resolve_grant(
        document,
        producer=PRODUCER,
        source_sha256=digest,
        root="state",
        destination="state/receipt.json",
        now_utc=NOW,
        write_class="state",
    )

    assert report_reason == "granted" and report_grant is not None
    assert state_grant is None and state_reason == "grant_revoked"


def test_a_revoked_grant_is_retained_rather_than_deleted(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    _grant(root, digest)
    revoke(root, producer=PRODUCER, output_root="reports",
           revoked_by="owner", revoked_at=NOW, reason="end")
    on_disk = json.loads((root / "registry/producer_output_roots.json").read_text("utf-8"))
    assert len(on_disk["grants"]) == 1, "revocation is additive, never a deletion"


def test_a_regrant_after_revocation_is_a_new_record(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    _grant(root, digest)
    revoke(root, producer=PRODUCER, output_root="reports",
           revoked_by="owner", revoked_at=NOW, reason="end")
    document = _grant(root, digest)
    statuses = [grant["status"] for grant in document["grants"]]
    assert statuses == ["revoked", "active"]


def test_two_active_grants_for_one_producer_are_a_conflict(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["grants"].append(dict(document["grants"][0]))
    errors = validate_registry(document)
    assert any("conflicting active grants" in error for error in errors)


def test_a_root_may_not_authorize_deletion(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["roots"]["reports"]["deletion_authorized"] = True
    errors = validate_registry(document)
    assert any("may not authorize deletion" in error for error in errors)


def test_a_grant_naming_an_unknown_root_is_rejected(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["grants"][0]["root"] = "unregistered"
    errors = validate_registry(document)
    assert any("unauthorized root" in error for error in errors)


def test_a_grant_without_a_fingerprint_is_rejected(tmp_path: Path) -> None:
    root, digest = _tree(tmp_path)
    document = _grant(root, digest)
    document["grants"][0]["source_sha256"] = ""
    errors = validate_registry(document)
    assert any("source fingerprint" in error for error in errors)
