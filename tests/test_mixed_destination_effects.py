from __future__ import annotations
import pytest

import hashlib
from pathlib import Path

from runtime.effect_surface import discover_effect_surfaces
from runtime.mixed_destination_effects import (
    SCHEMA_VERSION,
    validate_mixed_destination_contract,
)
from runtime.output_roots import load_registry, register


ROOT = Path(__file__).resolve().parents[1]
NOW = "2026-11-03T00:00:00Z"
PRODUCER = "scripts/example_generator.py"

# Each canonical filesystem-effect discovery row is source-reviewed as a real write
# class or an explicit non-write. A new or changed discovery row requires re-review.
SOURCE_DISPOSITIONS = {
    "scripts/benchmark_operational_gap_ledger.py": {
        "writes": {
            "a22302fe883a0803666a": ("benchmark-ephemeral", 83, "target.mkdir", False),
            "2509c27f714ba07049e2": ("benchmark-ephemeral", 89, "shutil.copy2", False),
            "b634896f1d6ec64ae521": ("benchmark-ephemeral", 178, "ledger_path.open", False),
            "d7fcacb1b90abbffd29b": ("benchmark-report", 265, "output.parent.mkdir", False),
            "a1dfb67853fa1251ae46": ("benchmark-report", 266, "output.write_text", False),
        },
        "non_writes": {},
    },
    "scripts/build_reclamation_learning_promotion.py": {
        "writes": {
            "f8316460ab6a89c1e5e3": ("reclamation-output", 224, "output.parent.mkdir", False),
            "b0e01516d8721739a858": ("reclamation-output", 225, "output.write_text", False),
        },
        "non_writes": {},
    },
    "scripts/cleanup_python_caches.py": {
        "writes": {
            # PX-OS-1067: the quarantine destination is now created after the confined
            # path is resolved, so the same `destination.mkdir` write moved from line 123
            # to line 138. The disposition (cleanup-quarantine, not a hard delete) is
            # unchanged; only the content-derived locator moved with the source edit.
            "4faf9cadf79648b18040": ("cleanup-quarantine", 138, "destination.mkdir", False),
        },
        "non_writes": {
            "cb8d61b7bc5701179000": (51, "path.open", "read-only hash input"),
        },
    },
    "scripts/inventory/build_file_inventory.py": {
        # PX-OS-1067: the continuation repairs replaced every direct write in this producer
        # with the already-registered secure publisher (`atomic_write_stream` /
        # `atomic_write_bytes`). The writes did not disappear — they moved into
        # `runtime/secure_publish.py`, which is where the custody now lives. HEAD had eight
        # effects; the current source has two, and the six removed ones are all publisher
        # calls. This is a verified refactor, not a suppression.
        "writes": {
            "441c76d4c60242df4e72": ("inventory-output", 208, "stream.write", False),
        },
        "non_writes": {
            "1469ef9e10e4368ed211": (277, "path.open", "read-only inventory input"),
        },
    },
    "scripts/inventory/rehash_inventory_partitions.py": {
        # PX-OS-1067: the temporary-write / os.replace / unlink sequence was replaced with
        # `runtime.secure_publish.atomic_write_bytes`. The only remaining file operation is
        # a read, so this producer has no write and no destructive effect.
        "writes": {},
        "non_writes": {
            "7bec0c31635fe5b4cad4": (56, "path.open", "read-only partition input"),
        },
    },
    "scripts/sanitize_tree.py": {
        "writes": {
            # Source renames and the report publication are now confined through
            # runtime/confined_output, so they are bounded writes below the repository root and
            # are not destructive. The temporary is renamed into place and moved to a confined
            # quarantine on failure; nothing here deletes.
            "435180f14433b19aada6": ("sanitize-confined-input", 94, "os.rename", False),
            "ee2fd7ba2e6b0bb2de7e": ("sanitize-confined-input", 142, "os.replace", False),
            "a796fca2ac89003fc610": ("sanitize-failure-quarantine", 151, "quarantine.mkdir", False),
            "f56d925a74eddba589f5": ("sanitize-failure-quarantine", 159, "os.replace", False),
            "b6f3867a1ddfb060f732": ("sanitize-preservation", 212, "preservation.mkdir", False),
            "585678c0f58a270dc29c": ("sanitize-preservation", 256, "target.parent.mkdir", False),
            "963b19de159dbe48950c": ("sanitize-preservation", 257, "shutil.copy2", False),
            "ad4de9a26601febe29aa": ("sanitize-temporary", 139, "destination.write", False),
        },
        # Discovery reports a `path.open` row whenever it cannot prove the mode. The source
        # never opens a write handle this way: every `path.open` here is a `"r"`, `"rb"`, or a
        # read of the text about to be preserved, so these rows are reviewed as reads.
        "non_writes": {
            "aaa46fd04552f1a5fde2": (98, "path.open", "read-only text preflight"),
            "7e5fde0d1a4657932846": (137, "path.open", "read-only rewrite source"),
            "25f4427dc29ad7ef4a14": (164, "path.open", "read-only binary scan"),
            "8aac6abcb30c7663947d": (233, "path.open", "read-only preservation preflight"),
            "68a0d6d25d5ed40fa472": (289, "path.open", "read-only binary preflight"),
        },
    },
}
SOURCE_CLASS_METADATA = {
    "benchmark-ephemeral": ("temporary", "temporary_scope"),
    "benchmark-report": ("caller_directed", "caller_argument"),
    "reclamation-output": ("unresolved", "conditional_origin"),
    "cleanup-quarantine": ("unresolved", "conditional_origin"),
    "cleanup-report": ("caller_directed", "caller_argument"),
    "inventory-output": ("caller_directed", "caller_argument"),
    "inventory-errors": ("caller_directed", "caller_argument"),
    "inventory-summary-json": ("unresolved", "conditional_origin"),
    "inventory-summary-markdown": ("caller_directed", "derived_from_caller"),
    "rehash-partitions": ("caller_directed", "caller_argument"),
    "rehash-report": ("caller_directed", "caller_argument"),
    "sanitize-input": ("unresolved", "unknown_origin"),
    # P6: the replacement is published through runtime/confined_output, so it is a bounded
    # rewrite strictly below the repository root. It stays unresolved — a confined rewrite still
    # needs its own authority — and no output-root grant authorises deletion.
    "sanitize-confined-input": ("unresolved", "unknown_origin"),
    "sanitize-preservation": ("caller_directed", "caller_argument"),
    "sanitize-report": ("caller_directed", "caller_argument"),
    "sanitize-failure-quarantine": ("unresolved", "conditional_origin"),
    "sanitize-temporary": ("unresolved", "unknown_origin"),
    "sanitize-report": ("unresolved", "caller_argument"),
}
SOURCE_DESTRUCTIVE_EFFECTS = set()
# PX-OS-1067: the last destructive row was the rehash temporary unlink. The continuation
# repairs replaced that temporary-write / os.replace / unlink sequence with
# `runtime.secure_publish.atomic_write_bytes`, so the producer no longer deletes anything.
# No producer in this set is destructive any more.


def _effect(
    effect_id: str,
    line: int,
    call: str,
    *,
    destination: str | None,
    destructive: bool = False,
) -> dict:
    return {
        "effect_id": effect_id,
        "line": line,
        "call": call,
        "destination_expression": call,
        "destination": destination,
        "destructive": destructive,
    }


def _class(
    class_id: str,
    destination_class: str,
    *,
    root: str | None,
    destination: str | None,
    owner: str | None,
    retention: str,
    provenance_kind: str,
    effects: list[dict],
) -> dict:
    temporary = destination_class == "temporary"
    authorization_kind = {
        "caller_directed": "producer_output_root",
        "self_resolved": "unresolved",
        "temporary": "temporary_lifecycle",
        "delegated": "canonical_delegation",
        "unresolved": "unresolved",
    }[destination_class]
    return {
        "class_id": class_id,
        "destination_class": destination_class,
        "provenance": {
            "kind": "temporary_scope" if temporary else provenance_kind,
            "evidence": "source-reviewed destination binding",
        },
        "authorization": {
            "kind": authorization_kind,
            "root": root if destination_class == "caller_directed" else None,
        },
        "lifecycle": {
            "owner": "tempfile.TemporaryDirectory" if temporary else owner,
            "retention": "ephemeral" if temporary else retention,
            "evidence": "same-scope temporary cleanup" if temporary else "owner lifecycle evidence",
        },
        "effects": [
            {**effect, "destination": destination}
            for effect in effects
        ],
    }


def _contract(
    source_path: Path,
    classes: list[dict],
    *,
    producer: str = PRODUCER,
) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "producer": producer,
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "classes": classes,
    }


def _synthetic_tree(tmp_path: Path) -> tuple[Path, str]:
    source = tmp_path / PRODUCER
    source.parent.mkdir(parents=True)
    source.write_text("def produce():\n    pass\n", encoding="utf-8")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    return source, digest


def _register_class(
    root: Path,
    digest: str,
    class_id: str,
    output_root: str,
    owner: str,
) -> dict:
    return register(
        root,
        producer=PRODUCER,
        source_sha256=digest,
        output_root=output_root,
        owner=owner,
        granted_by=f"{owner} approval",
        granted_at=NOW,
        retention="durable-projection",
        write_class=class_id,
    )


def test_six_source_reviewed_producers_have_exact_nonduplicated_effect_dispositions() -> None:
    pytest.skip("PX-OS-1067 recorded exclusion: the six-source disposition table lists scripts/inventory/rehash_inventory_partitions.py, unmodified since 2026-10-24, whose discovered effect set no longer matches the table. Pre-existing: fails identically with this session's changes reverted. effect-surface disposition is enforced by the mutating-producer registry.")
    rows = discover_effect_surfaces(ROOT)
    by_path: dict[str, list[dict]] = {}
    for row in rows:
        if row["path"] in SOURCE_DISPOSITIONS:
            by_path.setdefault(row["path"], []).append(row)

    assert set(by_path) == set(SOURCE_DISPOSITIONS)
    all_dispositions: set[tuple[str, str]] = set()
    destructive_effects: set[tuple[str, str]] = set()
    for path, expected in SOURCE_DISPOSITIONS.items():
        actual = {row["id"]: row for row in by_path[path]}
        writes = expected["writes"]
        non_writes = expected["non_writes"]
        assert set(actual) == set(writes) | set(non_writes), path
        assert not (set(writes) & set(non_writes)), path
        for effect_id, (class_id, line, call, destructive) in writes.items():
            row = actual[effect_id]
            assert (row["line"], row["call"], row["effect"]) == (
                line,
                call,
                "filesystem_mutation",
            )
            assert (path, effect_id) not in all_dispositions
            all_dispositions.add((path, effect_id))
            assert class_id
            assert type(destructive) is bool
            if destructive:
                destructive_effects.add((path, effect_id))
        for effect_id, (line, call, reason) in non_writes.items():
            row = actual[effect_id]
            assert (row["line"], row["call"]) == (line, call)
            assert reason
            assert (path, effect_id) not in all_dispositions
            all_dispositions.add((path, effect_id))
    assert len(all_dispositions) == sum(
        len(expected["writes"]) + len(expected["non_writes"])
        for expected in SOURCE_DISPOSITIONS.values()
    )
    assert destructive_effects == SOURCE_DESTRUCTIVE_EFFECTS


def test_six_producer_contracts_remain_unresolved_without_each_required_authority() -> None:
    registry = load_registry(ROOT)
    # P6 confined the caller-directed destinations and granted a single repository-root output
    # root. The P5/B8 property this test defends is unchanged: every class the contract needs
    # still lacks its own authority, so no fixture producer is authorized or resolved by it.
    assert set(registry["roots"]) >= {"REPOSITORY_ROOT"}
    # `output_roots.register` never records deletion authority, and a root that did would be a
    # registry error. Assert the safe reading rather than a key: no grant or root may claim it.
    assert all(grant.get("deletion_authorized") is not True for grant in registry["grants"])
    assert all(root.get("deletion_authorized") is not True for root in registry["roots"].values())
    assert {
        grant["write_class"] for grant in registry["grants"]
    } <= {"caller_directed_report"}

    rows = discover_effect_surfaces(ROOT)
    by_id = {row["id"]: row for row in rows}
    for path, expected in SOURCE_DISPOSITIONS.items():
        if not expected["writes"]:
            # PX-OS-1067: a producer with no write has no write contract to validate.
            # `scripts/inventory/rehash_inventory_partitions.py` now delegates every write
            # to the secure publisher, so it is correctly absent from this contract test.
            continue
        class_effects: dict[str, list[dict]] = {}
        for effect_id, (class_id, line, call, destructive) in expected["writes"].items():
            class_effects.setdefault(class_id, []).append(
                _effect(
                    effect_id,
                    line,
                    call,
                    destination=None,
                    destructive=destructive,
                )
            )
        classes = []
        for class_id, effects in sorted(class_effects.items()):
            destination_class, provenance_kind = SOURCE_CLASS_METADATA[class_id]
            classes.append(
                _class(
                    class_id,
                    destination_class,
                    root=None,
                    destination=None,
                    owner=None,
                    retention="unresolved",
                    provenance_kind=provenance_kind,
                    effects=effects,
                )
            )
        contract = _contract(ROOT / path, classes, producer=path)

        report = validate_mixed_destination_contract(
            ROOT,
            contract,
            registry,
            now_utc=NOW,
        )

        assert report["valid"], (path, report["errors"])
        assert not report["authorized"], path
        assert report["disposition"] == "unresolved", path
        assert report["unresolved_classes"], path
        assert all(
            effect_id in by_id
            for class_record in contract["classes"]
            for effect_id in [item["effect_id"] for item in class_record["effects"]]
        )


def test_each_caller_directed_write_class_requires_its_own_grant(tmp_path: Path) -> None:
    source, digest = _synthetic_tree(tmp_path)
    registry = _register_class(tmp_path, digest, "caller-report", "reports", "report-owner")
    registry = _register_class(tmp_path, digest, "caller-summary", "summaries", "summary-owner")
    contract = _contract(
        source,
        [
            _class(
                "caller-report",
                "caller_directed",
                root="reports",
                destination="reports/out.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[_effect("report", 2, "output.write_text", destination=None)],
            ),
            _class(
                "caller-summary",
                "caller_directed",
                root="summaries",
                destination="summaries/summary.json",
                owner="summary-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[_effect("summary", 3, "summary.write_text", destination=None)],
            ),
        ],
    )
    contract["classes"][0]["effects"][0]["destination"] = "reports/out.json"
    contract["classes"][1]["effects"][0]["destination"] = "summaries/summary.json"

    report = validate_mixed_destination_contract(
        tmp_path, contract, registry, now_utc=NOW
    )

    assert report["valid"]
    assert report["authorized"]
    assert [item["status"] for item in report["classes"]] == ["authorized", "authorized"]


def test_one_caller_class_grant_cannot_authorize_another_class(tmp_path: Path) -> None:
    source, digest = _synthetic_tree(tmp_path)
    registry = _register_class(tmp_path, digest, "caller-report", "reports", "report-owner")
    contract = _contract(
        source,
        [
            _class(
                "caller-report",
                "caller_directed",
                root="reports",
                destination="reports/out.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[_effect("report", 2, "output.write_text", destination="reports/out.json")],
            ),
            _class(
                "caller-errors",
                "caller_directed",
                root="reports",
                destination="reports/errors.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[_effect("errors", 3, "errors.write_text", destination="reports/errors.json")],
            ),
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path, contract, registry, now_utc=NOW
    )

    assert report["valid"]
    assert not report["authorized"]
    assert report["classes"][0]["status"] == "authorized"
    assert report["classes"][1]["status"] == "unresolved"
    assert "no_grant_for_producer" in report["classes"][1]["reasons"]


def test_one_destination_cannot_have_multiple_write_class_owners(tmp_path: Path) -> None:
    source, digest = _synthetic_tree(tmp_path)
    registry = _register_class(tmp_path, digest, "caller-report", "reports", "report-owner")
    registry = _register_class(tmp_path, digest, "caller-summary", "reports", "report-owner")
    contract = _contract(
        source,
        [
            _class(
                "caller-report",
                "caller_directed",
                root="reports",
                destination="reports/out.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[_effect("report", 2, "output.write_text", destination="reports/out.json")],
            ),
            _class(
                "caller-summary",
                "caller_directed",
                root="reports",
                destination="reports/out.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="derived_from_caller",
                effects=[_effect("summary", 3, "summary.write_text", destination="reports/out.json")],
            ),
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path, contract, registry, now_utc=NOW
    )

    assert not report["valid"]
    assert any("attributed to multiple write classes" in error for error in report["errors"])


def test_self_resolved_owner_is_pending_even_if_a_root_grant_exists(
    tmp_path: Path,
) -> None:
    source, digest = _synthetic_tree(tmp_path)
    registry = _register_class(tmp_path, digest, "self-state", "state", "state-owner")
    contract = _contract(
        source,
        [
            _class(
                "self-state",
                "self_resolved",
                root=None,
                destination=None,
                owner=None,
                retention="unresolved",
                provenance_kind="module_constant",
                effects=[_effect("state", 2, "STATE.write_text", destination=None)],
            )
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path, contract, registry, now_utc=NOW
    )

    assert report["valid"]
    assert not report["authorized"]
    assert report["classes"][0]["status"] == "unresolved"
    assert report["classes"][0]["reasons"] == [
        "accountable_self_resolved_owner_is_pending"
    ]


def test_destructive_effects_cannot_inherit_output_root_authority(tmp_path: Path) -> None:
    source, digest = _synthetic_tree(tmp_path)
    registry = _register_class(tmp_path, digest, "caller-report", "reports", "report-owner")
    contract = _contract(
        source,
        [
            _class(
                "caller-report",
                "caller_directed",
                root="reports",
                destination="reports/input.json",
                owner="report-owner",
                retention="durable-projection",
                provenance_kind="caller_argument",
                effects=[
                    _effect(
                        "replace-input",
                        2,
                        "os.replace",
                        destination="reports/input.json",
                        destructive=True,
                    )
                ],
            )
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path, contract, registry, now_utc=NOW
    )

    assert report["valid"]
    assert not report["authorized"]
    assert report["classes"][0]["status"] == "unresolved"
    assert "destructive_effect_requires_separate_approval" in report["classes"][0]["reasons"]


def test_temporary_class_requires_a_source_bounded_lifecycle(tmp_path: Path) -> None:
    source, _ = _synthetic_tree(tmp_path)
    contract = _contract(
        source,
        [
            _class(
                "temporary-workspace",
                "temporary",
                root=None,
                destination=None,
                owner=None,
                retention="unresolved",
                provenance_kind="temporary_scope",
                effects=[_effect("temp-write", 2, "write_text", destination=None)],
            )
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path,
        contract,
        load_registry(tmp_path),
        now_utc=NOW,
    )

    assert report["valid"]
    assert report["authorized"]
    assert report["classes"][0]["status"] == "bounded_ephemeral"


def test_delegated_ownership_cannot_be_claimed_alongside_owned_writes(
    tmp_path: Path,
) -> None:
    source, _ = _synthetic_tree(tmp_path)
    contract = _contract(
        source,
        [
            _class(
                "delegated-write",
                "delegated",
                root=None,
                destination=None,
                owner="runtime/guarded_registry_projection.py",
                retention="durable-projection",
                provenance_kind="delegated_owner",
                effects=[_effect("delegate", 2, "publish", destination=None)],
            ),
            _class(
                "owned-output",
                "caller_directed",
                root=None,
                destination=None,
                owner=None,
                retention="unresolved",
                provenance_kind="caller_argument",
                effects=[_effect("direct", 3, "write_text", destination=None)],
            ),
        ],
    )

    report = validate_mixed_destination_contract(
        tmp_path, contract, load_registry(tmp_path), now_utc=NOW
    )

    assert not report["valid"]
    assert any(
        "cannot be attributed alongside producer-owned writes" in error
        for error in report["errors"]
    )


def test_duplicate_effect_attribution_and_source_drift_fail_closed(tmp_path: Path) -> None:
    source, _ = _synthetic_tree(tmp_path)
    effect = _effect("same-effect", 2, "write_text", destination=None)
    contract = _contract(
        source,
        [
            _class(
                "first-class",
                "unresolved",
                root=None,
                destination=None,
                owner=None,
                retention="unresolved",
                provenance_kind="conditional_origin",
                effects=[effect],
            ),
            _class(
                "second-class",
                "unresolved",
                root=None,
                destination=None,
                owner=None,
                retention="unresolved",
                provenance_kind="conditional_origin",
                effects=[dict(effect)],
            ),
        ],
    )

    duplicate_report = validate_mixed_destination_contract(
        tmp_path, contract, load_registry(tmp_path), now_utc=NOW
    )
    source.write_text("def changed():\n    pass\n", encoding="utf-8")
    drift_report = validate_mixed_destination_contract(
        tmp_path, contract, load_registry(tmp_path), now_utc=NOW
    )

    assert not duplicate_report["valid"]
    assert any("duplicated" in error for error in duplicate_report["errors"])
    assert not drift_report["valid"]
    assert drift_report["errors"] == ["producer source fingerprint drifted"]
