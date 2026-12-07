"""Fail-closed ownership checks for producers with multiple destination classes."""

from __future__ import annotations

import hashlib
from pathlib import Path, PurePosixPath
import re
from typing import Any, Mapping

from .output_roots import (
    _normalize_write_class,
    resolve_grant,
    validate_registry,
)

SCHEMA_VERSION = "px.mixed-destination-effects/1.0"
_SHA256 = re.compile(r"[a-f0-9]{64}\Z")
_CONTRACT_FIELDS = {"schema_version", "producer", "source_sha256", "classes"}
_CLASS_FIELDS = {
    "class_id",
    "destination_class",
    "provenance",
    "authorization",
    "lifecycle",
    "effects",
}
_PROVENANCE_FIELDS = {"kind", "evidence"}
_AUTHORIZATION_FIELDS = {"kind", "root"}
_LIFECYCLE_FIELDS = {"owner", "retention", "evidence"}
_EFFECT_FIELDS = {
    "effect_id",
    "line",
    "call",
    "destination_expression",
    "destination",
    "destructive",
}
_DESTINATION_CLASSES = {
    "caller_directed",
    "self_resolved",
    "temporary",
    "delegated",
    "unresolved",
}
_PROVENANCE_KINDS = {
    "caller_directed": {"caller_argument", "derived_from_caller"},
    "self_resolved": {"producer_root", "module_constant"},
    "temporary": {"temporary_scope"},
    "delegated": {"delegated_owner"},
    "unresolved": {"conditional_origin", "unknown_origin"},
}


def _is_mapping(value: object) -> bool:
    return isinstance(value, Mapping)


def _safe_producer_path(value: object) -> str | None:
    if not isinstance(value, str) or "\\" in value:
        return None
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        return None
    normalized = path.as_posix()
    return normalized if normalized == value else None


def _valid_ref(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 512


def _report(
    *,
    valid: bool,
    producer: str | None,
    classes: list[dict[str, Any]],
    errors: list[str],
) -> dict[str, Any]:
    unresolved = [item["class_id"] for item in classes if item["status"] == "unresolved"]
    authorized = valid and not errors and not unresolved
    return {
        "valid": valid and not errors,
        "authorized": authorized,
        "disposition": "authorized" if authorized else "unresolved" if valid else "invalid",
        "producer": producer,
        "classes": classes,
        "unresolved_classes": unresolved,
        "errors": errors,
    }


def validate_mixed_destination_contract(
    root: Path,
    contract: Mapping[str, Any],
    registry: Mapping[str, Any],
    *,
    now_utc: str,
) -> dict[str, Any]:
    """Evaluate every write class independently without granting authority.

    A concrete output-root class must name a class-specific root grant and bind every
    destination to it. Temporary classes are limited to a source-evidenced, same-scope
    temporary lifecycle. Delegated classes must resolve through the existing canonical
    delegated-publication review. Destructive effects never inherit output-root authority.
    Self-resolved durable state remains unresolved until the accountable B7 owner decision exists.
    """
    errors: list[str] = []
    class_results: list[dict[str, Any]] = []
    if set(contract) != _CONTRACT_FIELDS:
        errors.append("contract fields are not exact")
    if contract.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported mixed-destination contract version")
    producer = _safe_producer_path(contract.get("producer"))
    if producer is None:
        errors.append("producer must be a contained repository-relative path")
    source_sha256 = contract.get("source_sha256")
    if not isinstance(source_sha256, str) or not _SHA256.fullmatch(source_sha256):
        errors.append("producer source fingerprint is invalid")
    raw_classes = contract.get("classes")
    if errors:
        return _report(valid=False, producer=producer, classes=[], errors=errors)
    if not isinstance(raw_classes, list):
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=["contract classes must be a list"],
        )
    if not raw_classes:
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=["contract must contain write classes"],
        )

    producer_path = Path(root) / str(producer)
    try:
        resolved_root = Path(root).resolve(strict=True)
        resolved_source = producer_path.resolve(strict=True)
        resolved_source.relative_to(resolved_root)
        actual_source_sha256 = hashlib.sha256(resolved_source.read_bytes()).hexdigest()
    except (OSError, ValueError):
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=["producer source is missing or outside the contract root"],
        )
    if actual_source_sha256 != source_sha256:
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=["producer source fingerprint drifted"],
        )

    if (
        not _is_mapping(registry)
        or not _is_mapping(registry.get("roots"))
        or not isinstance(registry.get("grants"), list)
    ):
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=["output-root registry shape is invalid"],
        )
    registry_errors = validate_registry(registry)
    if registry_errors:
        return _report(
            valid=False,
            producer=producer,
            classes=[],
            errors=[f"output-root registry: {item}" for item in registry_errors],
        )

    class_ids: set[str] = set()
    effect_ids: set[str] = set()
    parsed_classes: list[Mapping[str, Any]] = []
    for index, write_class in enumerate(raw_classes):
        if not _is_mapping(write_class) or set(write_class) != _CLASS_FIELDS:
            errors.append(f"class {index}: fields are not exact")
            continue
        class_id = write_class.get("class_id")
        try:
            normalized_class_id = _normalize_write_class(str(class_id))
        except ValueError:
            errors.append(f"class {index}: class identity is invalid")
            continue
        if normalized_class_id != class_id or class_id in class_ids:
            errors.append(f"class {index}: class identity is noncanonical or duplicated")
        class_ids.add(str(class_id))
        destination_class = write_class.get("destination_class")
        if (
            not isinstance(destination_class, str)
            or destination_class not in _DESTINATION_CLASSES
        ):
            errors.append(f"class {class_id}: destination class is unknown")
        provenance = write_class.get("provenance")
        if not _is_mapping(provenance) or set(provenance) != _PROVENANCE_FIELDS:
            errors.append(f"class {class_id}: provenance fields are invalid")
        elif (
            not _valid_ref(provenance.get("kind"))
            or not _valid_ref(provenance.get("evidence"))
            or (
                isinstance(destination_class, str)
                and provenance.get("kind")
                not in _PROVENANCE_KINDS.get(destination_class, set())
            )
        ):
            errors.append(f"class {class_id}: provenance is incomplete")
        authorization = write_class.get("authorization")
        if not _is_mapping(authorization) or set(authorization) != _AUTHORIZATION_FIELDS:
            errors.append(f"class {class_id}: authorization fields are invalid")
        elif destination_class == "caller_directed":
            if authorization.get("kind") != "producer_output_root":
                errors.append(f"class {class_id}: output-root authorization is required")
        elif destination_class == "self_resolved":
            if authorization.get("kind") != "unresolved" or authorization.get("root") is not None:
                errors.append(f"class {class_id}: self-resolved owner must remain unresolved")
        elif destination_class == "temporary":
            if authorization.get("kind") != "temporary_lifecycle" or authorization.get("root") is not None:
                errors.append(f"class {class_id}: temporary authorization is invalid")
        elif destination_class == "delegated":
            if authorization.get("kind") != "canonical_delegation" or authorization.get("root") is not None:
                errors.append(f"class {class_id}: delegated authorization is invalid")
        elif destination_class == "unresolved":
            if authorization.get("kind") != "unresolved" or authorization.get("root") is not None:
                errors.append(f"class {class_id}: unresolved class must not claim authority")
        lifecycle = write_class.get("lifecycle")
        if not _is_mapping(lifecycle) or set(lifecycle) != _LIFECYCLE_FIELDS:
            errors.append(f"class {class_id}: lifecycle fields are invalid")
        elif (
            not _valid_ref(lifecycle.get("retention"))
            or not _valid_ref(lifecycle.get("evidence"))
            or (lifecycle.get("owner") is not None and not _valid_ref(lifecycle.get("owner")))
        ):
            errors.append(f"class {class_id}: lifecycle is incomplete")
        effects = write_class.get("effects")
        if not isinstance(effects, list) or not effects:
            errors.append(f"class {class_id}: effects must be a non-empty list")
            continue
        valid_effects = True
        for effect in effects:
            if not _is_mapping(effect) or set(effect) != _EFFECT_FIELDS:
                errors.append(f"class {class_id}: effect fields are not exact")
                valid_effects = False
                continue
            effect_id = effect.get("effect_id")
            if not _valid_ref(effect_id) or effect_id in effect_ids:
                errors.append(f"class {class_id}: effect identity is missing or duplicated")
                valid_effects = False
            else:
                effect_ids.add(str(effect_id))
            if type(effect.get("line")) is not int or effect["line"] < 1:
                errors.append(f"class {class_id}: effect source line is invalid")
                valid_effects = False
            if not _valid_ref(effect.get("call")) or not _valid_ref(
                effect.get("destination_expression")
            ):
                errors.append(f"class {class_id}: effect source evidence is incomplete")
                valid_effects = False
            if effect.get("destination") is not None and not _valid_ref(
                effect.get("destination")
            ):
                errors.append(f"class {class_id}: concrete destination is invalid")
                valid_effects = False
            if type(effect.get("destructive")) is not bool:
                errors.append(f"class {class_id}: destructive marker must be boolean")
                valid_effects = False
        if valid_effects:
            parsed_classes.append(write_class)

    if errors:
        return _report(valid=False, producer=producer, classes=[], errors=errors)

    destination_classes: dict[str, str] = {}
    for write_class in parsed_classes:
        class_id = str(write_class["class_id"])
        for effect in write_class["effects"]:
            destination = effect.get("destination")
            if not isinstance(destination, str):
                continue
            normalized_destination = (
                PurePosixPath(destination.strip().translate({ord("\\"): "/"}))
                .as_posix()
                .casefold()
            )
            previous_class = destination_classes.setdefault(
                normalized_destination, class_id
            )
            if previous_class != class_id:
                errors.append(
                    f"destination {normalized_destination!r} is attributed to "
                    "multiple write classes"
                )
    if errors:
        return _report(valid=False, producer=producer, classes=[], errors=errors)

    delegated_verified = False
    has_delegated = any(
        item.get("destination_class") == "delegated" for item in parsed_classes
    )
    if has_delegated:
        if len(parsed_classes) != 1 or parsed_classes[0].get("destination_class") != "delegated":
            errors.append("delegated ownership cannot be attributed alongside producer-owned writes")
        else:
            from .mutating_producer_registry import (
                default_classification,
                discover_mutating_producers,
            )

            effects = discover_mutating_producers(Path(root)).get(str(producer), ())
            verdict = default_classification(Path(root), str(producer), effects)
            delegated_verified = bool(
                verdict and verdict.get("reason") == "canonical_lease_intent_delegate"
            )

    for write_class in parsed_classes:
        class_id = str(write_class["class_id"])
        destination_class = str(write_class["destination_class"])
        authorization = write_class["authorization"]
        lifecycle = write_class["lifecycle"]
        effects = write_class["effects"]
        result: dict[str, Any] = {
            "class_id": class_id,
            "destination_class": destination_class,
            "status": "unresolved",
            "reasons": [],
        }

        if any(effect["destructive"] for effect in effects):
            result["reasons"].append("destructive_effect_requires_separate_approval")
        elif destination_class == "temporary":
            if (
                write_class["provenance"]["kind"] == "temporary_scope"
                and lifecycle["owner"] == "tempfile.TemporaryDirectory"
                and lifecycle["retention"] == "ephemeral"
                and authorization["kind"] == "temporary_lifecycle"
                and authorization["root"] is None
            ):
                result["status"] = "bounded_ephemeral"
            else:
                result["reasons"].append("temporary_lifecycle_is_not_source_verified")
        elif destination_class == "delegated":
            if not delegated_verified:
                result["reasons"].append("canonical delegated publication proof is missing")
            elif lifecycle["owner"] != "runtime/guarded_registry_projection.py":
                result["reasons"].append("delegated lifecycle owner is unverified")
            else:
                result["status"] = "delegated"
        elif destination_class == "self_resolved":
            result["reasons"].append("accountable_self_resolved_owner_is_pending")
        elif destination_class == "caller_directed":
            grant_root = authorization.get("root")
            root_record = registry.get("roots", {}).get(grant_root)
            if authorization.get("kind") != "producer_output_root" or not _valid_ref(
                grant_root
            ):
                result["reasons"].append("independent_output_root_grant_is_missing")
            elif any(effect.get("destination") is None for effect in effects):
                result["reasons"].append("concrete_destination_is_unbound")
            elif not isinstance(root_record, dict):
                result["reasons"].append("authorized_root_is_missing")
            elif (
                lifecycle.get("owner") != root_record.get("owner")
                or lifecycle.get("retention") != root_record.get("retention")
                or not _valid_ref(lifecycle.get("owner"))
            ):
                result["reasons"].append("owner_or_lifecycle_does_not_match_root_registry")
            else:
                reasons = [
                    resolve_grant(
                        registry,
                        producer=str(producer),
                        source_sha256=str(source_sha256),
                        root=str(grant_root),
                        destination=str(effect["destination"]),
                        now_utc=now_utc,
                        write_class=class_id,
                    )[1]
                    for effect in effects
                ]
                if all(reason == "granted" for reason in reasons):
                    result["status"] = "authorized"
                else:
                    result["reasons"].extend(sorted(set(reasons)))
        else:
            result["reasons"].append("destination_origin_is_unresolved")

        class_results.append(result)

    return _report(
        valid=not errors,
        producer=producer,
        classes=class_results,
        errors=errors,
    )
