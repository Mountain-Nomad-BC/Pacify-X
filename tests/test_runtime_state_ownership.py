from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from runtime.runtime_state_ownership import (
    RESOURCE_CLASS_ORDER,
    validate_candidate_registry,
    validate_matrix,
    validate_resource_candidate,
)


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs" / "repair" / "evidence"


def _load(name: str) -> dict[str, Any]:
    value = json.loads((EVIDENCE / name).read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return value


def _candidate(resource_class: str) -> dict[str, Any]:
    return {
        "resource_id": "sample-resource",
        "scope": "project/runtime-state",
        "resource_class": resource_class,
        "accountable_owner": None,
        "owner_approval_event_id": None,
        "provenance": ["runtime/sample.py:10"],
        "retention": "unresolved",
        "lifecycle": "unresolved",
        "concurrency": "unresolved",
        "authorization": {
            "per_run_governed_authorization_required": True,
            "existing_controls": ["effect_grant", "scope_lease", "effect_intent"],
            "standing_write_privilege": False,
            "registry_confers_write_authority": False,
            "registry_confers_deletion_authority": False,
        },
        "reclamation": "unresolved",
        "recovery": "unresolved",
    }


def test_matrix_covers_the_exact_runtime_census_without_owner_assignments() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")

    report = validate_matrix(matrix)

    assert report["valid"], report["errors"]
    assert report["producer_count"] == 68
    assert report["resource_count"] == len(matrix["resources"])
    assert report["unmapped_producer_count"] == len(
        matrix["producers_without_local_durable_resource"]
    )
    assert all(
        set(resource["candidate_owner"]).issubset(set(resource["writers"]))
        for resource in matrix["resources"]
    )


def test_candidate_registry_is_valid_but_keeps_every_resource_unresolved() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")
    registry = _load("px-os-1067-runtime-state-ownership-registry-candidate.json")

    report = validate_candidate_registry(registry, matrix)

    assert report["valid"], report["errors"]
    assert report["producer_count"] == 68
    assert report["resource_count"] == len(matrix["resources"])
    assert report["unresolved_resource_ids"] == [
        resource["resource_id"] for resource in matrix["resources"]
    ]
    assert registry["resources"] == []


@pytest.mark.parametrize("resource_class", RESOURCE_CLASS_ORDER)
def test_representative_candidate_record_classes_are_well_formed_but_unapproved(
    resource_class: str,
) -> None:
    record = _candidate(resource_class)

    assert validate_resource_candidate(record) == []
    assert record["accountable_owner"] is None
    assert record["owner_approval_event_id"] is None


def test_candidate_record_cannot_assign_an_owner_or_claim_approval() -> None:
    record = _candidate("authoritative_durable")
    record["accountable_owner"] = "runtime.sample"
    record["owner_approval_event_id"] = "gap-event:PX-OPERATIONAL-GAPS-20260816:1"

    errors = validate_resource_candidate(record)

    assert any("may not assign an accountable owner" in error for error in errors)
    assert any("may not claim owner approval" in error for error in errors)


def test_candidate_record_rejects_standing_write_and_deletion_authority() -> None:
    record = _candidate("shared_durable")
    record["authorization"]["standing_write_privilege"] = True
    record["authorization"]["registry_confers_deletion_authority"] = True

    errors = validate_resource_candidate(record)

    assert any("standing_write_privilege must be false" in error for error in errors)
    assert any(
        "registry_confers_deletion_authority must be false" in error
        for error in errors
    )


@pytest.mark.parametrize("scope", ["../outside", "/absolute/root", "C:/drive/root", "a//b"])
def test_candidate_scope_must_be_portable_and_contained(scope: str) -> None:
    record = _candidate("delegated_persistent")
    record["scope"] = scope

    assert any("portable repository-relative path" in error for error in validate_resource_candidate(record))


def test_candidate_registry_rejects_any_owner_registration() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")
    registry = _load("px-os-1067-runtime-state-ownership-registry-candidate.json")
    registry["resources"] = [_candidate("authoritative_durable")]

    report = validate_candidate_registry(registry, matrix)

    assert not report["valid"]
    assert any("may not contain owner registrations" in error for error in report["errors"])


def test_candidate_registry_rejects_duplicate_or_incomplete_coverage() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")
    registry = _load("px-os-1067-runtime-state-ownership-registry-candidate.json")
    registry["unresolved_resource_ids"].append(registry["unresolved_resource_ids"][0])

    report = validate_candidate_registry(registry, matrix)

    assert not report["valid"]
    assert any("must be unique" in error for error in report["errors"])
    assert any("exactly follow the matrix" in error for error in report["errors"])


def test_matrix_rejects_duplicate_producers_and_unknown_resource_references() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")
    duplicate = dict(matrix["producer_dispositions"][0])
    duplicate["resource_ids"] = ["not-a-registered-resource"]
    matrix["producer_dispositions"].append(duplicate)

    report = validate_matrix(matrix)

    assert not report["valid"]
    assert any("producer paths must be unique" in error for error in report["errors"])
    assert any("unknown resources" in error for error in report["errors"])


def test_representative_cases_cover_required_state_categories() -> None:
    matrix = _load("px-os-1067-runtime-state-ownership-matrix.json")

    assert set(matrix["representative_validation_cases"]) == {
        "authoritative_durable",
        "regenerable_durable",
        "ephemeral_process_local",
        "shared_state",
        "delegated_persistent_mutation",
    }
    assert all(
        resource_id in {resource["resource_id"] for resource in matrix["resources"]}
        for resource_id in matrix["representative_validation_cases"].values()
    )
