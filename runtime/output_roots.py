"""Named output-root grants (ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001).

A producer may write to a durable root only when an owner has granted that exact
`(root, producer, source_sha256, write_class)` tuple and the producer's arguments are
caller-directed. Legacy grants without `write_class` are confined to the `default` class.

This module never grants anything. It resolves a producer against the registered grants and
**fails closed**: an unknown root, a revoked grant, a drifted source, an expired grant or a
destination outside the root all resolve to `None`, which the caller must treat as unclassified.

Revocation is a first-class state, not an absence. A revoked grant keeps its record so replay
resolves `unresolved` with *revocation* evidence rather than silently falling back to "no grant".
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Any, Mapping

REGISTRY_RELATIVE = "registry/producer_output_roots.json"
SCHEMA_VERSION = "px.producer-output-roots/1.0"

# Retention classes. A root declares one; none of them grants deletion.
RETENTION_CLASSES = frozenset({
    "ephemeral", "run-scoped", "durable-projection", "append-only-evidence",
})
DEFAULT_WRITE_CLASS = "default"
_WRITE_CLASS = re.compile(r"[a-z0-9][a-z0-9._:-]{0,127}\Z")
_SHA256 = re.compile(r"[a-f0-9]{64}\Z")


class OutputRootError(ValueError):
    """Raised when a grant record is structurally invalid."""


def _normalize(path: str) -> str:
    return str(path).strip().replace("\\", "/").strip("/")


def _normalize_write_class(value: str) -> str:
    normalized = str(value).strip().casefold()
    if not _WRITE_CLASS.fullmatch(normalized):
        raise OutputRootError("write class must be a bounded lowercase identifier")
    return normalized


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_registry(root: Path) -> dict[str, Any]:
    """Load grants, failing closed on any structural defect."""
    path = Path(root) / REGISTRY_RELATIVE
    if not path.is_file():
        return {"schema_version": SCHEMA_VERSION, "roots": {}, "grants": []}
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        raise OutputRootError("output-root registry is not an object")
    if document.get("schema_version") != SCHEMA_VERSION:
        raise OutputRootError("unsupported output-root registry version")
    if not isinstance(document.get("roots"), dict) or not isinstance(
            document.get("grants"), list):
        raise OutputRootError("output-root registry lacks roots or grants")
    return document


def contained_in(root: str, candidate: str) -> bool:
    """Component-aware containment: no traversal, no sibling-prefix confusion.

    `root=/a/b` contains `/a/b/c` but not `/a/b` itself, not `/a/bc`, not `/a`, and not any
    path containing a `..` component. The comparison is on normalised components, never on a
    string prefix.

    The root itself is deliberately **not** contained. A grant authorizes writing *files
    under* a root; if the root counted as its own destination, a producer could truncate or
    replace the directory entry itself (`root.open('w')` on a real directory fails, but
    `rename` onto it, or a caller that resolves a path one level up, would not). Excluding
    the root is the fail-closed reading of "write under an authorized root".
    """
    root_parts = _normalize(root).split("/")
    candidate_parts = _normalize(candidate).split("/")
    if ".." in candidate_parts or ".." in root_parts:
        return False
    return (len(candidate_parts) > len(root_parts)
            and candidate_parts[:len(root_parts)] == root_parts)


def resolve_grant(
    registry: Mapping[str, Any], *, producer: str, source_sha256: str, root: str,
    destination: str, now_utc: str, write_class: str = DEFAULT_WRITE_CLASS,
) -> tuple[dict[str, Any] | None, str]:
    """Resolve a producer's authority to write `destination`; return (grant, reason).

    `reason` is always populated, including on success, so a refusal names which of the ten
    revocation points refused it. Grants are isolated by write class; legacy records without
    `write_class` belong only to ``default``.

    ``root`` names a registered grant root (`registry["roots"]`). A producer whose
    destinations are confined by its own published code declares the literal repository-root
    marker ``REPOSITORY_ROOT``; that marker is admitted by name only, and the registry must
    still carry a root record for it (owner, retention, invocation model).
    """
    producer = _normalize(producer)
    root = _normalize(root)
    try:
        write_class = _normalize_write_class(write_class)
    except OutputRootError:
        return None, "invalid_write_class"
    if registry.get("schema_version") != SCHEMA_VERSION:
        return None, "unsupported_registry_version"
    if not isinstance(registry.get("roots"), Mapping) or not isinstance(
        registry.get("grants"), list
    ):
        return None, "invalid_registry"
    if root not in registry.get("roots", {}):
        return None, "unauthorized_root"

    root_record = registry["roots"][root]
    if not isinstance(root_record, dict):
        return None, "unauthorized_root"

    producer_class_grants = [
        grant for grant in registry.get("grants", [])
        if _normalize(str(grant.get("producer"))) == producer
        and _normalize_write_class(str(grant.get("write_class", DEFAULT_WRITE_CLASS)))
        == write_class
    ]
    active_for_class = [grant for grant in producer_class_grants
                        if grant.get("status") == "active"]
    if len(active_for_class) > 1:
        return None, "conflicting_active_grants"

    matching = [grant for grant in producer_class_grants
                if _normalize(str(grant.get("producer"))) == producer
                and _normalize(str(grant.get("root"))) == root]
    if not matching:
        return None, "no_grant_for_producer"

    active = [grant for grant in matching if grant.get("status") == "active"]
    if not active:
        # Point 9: replay resolves from the revocation record, never from an older grant.
        return None, "grant_revoked"

    grant = active[-1]
    if _normalize(str(grant.get("source_sha256"))) != source_sha256:
        return None, "grant_source_drift"

    expires = grant.get("expires_utc")
    if expires and now_utc > str(expires):
        return None, "grant_expired"

    if not contained_in(root, destination):
        return None, "destination_outside_root"

    grant_root = root_record.get("retention")
    if grant_root not in RETENTION_CLASSES:
        return None, "unauthorized_retention_class"

    return grant, "granted"


def validate_registry(document: Mapping[str, Any]) -> list[str]:
    """Structural validation of the registry itself; returns human-readable errors."""
    errors: list[str] = []
    if document.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported output-root registry version")
    roots = document.get("roots", {})
    grants = document.get("grants", [])
    if not isinstance(roots, Mapping) or not isinstance(grants, list):
        return [*errors, "output-root registry lacks roots or grants"]
    for name, record in roots.items():
        if not isinstance(record, dict):
            errors.append(f"{name}: root record is not an object")
            continue
        for field in ("owner", "granted_by", "granted_at", "retention", "invocation_model"):
            if not str(record.get(field) or "").strip():
                errors.append(f"{name}: root is missing {field}")
        if record.get("retention") not in RETENTION_CLASSES:
            errors.append(f"{name}: unknown retention class {record.get('retention')!r}")
        if record.get("deletion_authorized"):
            # §3.5: no root may declare deletion rights.
            errors.append(f"{name}: a root may not authorize deletion")

    by_producer_root_class: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    by_producer_class: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for grant in grants:
        if not isinstance(grant, dict):
            errors.append("grant is not an object")
            continue
        producer = _normalize(str(grant.get("producer")))
        root = _normalize(str(grant.get("root")))
        try:
            write_class = _normalize_write_class(
                str(grant.get("write_class", DEFAULT_WRITE_CLASS))
            )
        except OutputRootError:
            errors.append(f"{producer}: grant has an invalid write class")
            continue
        if root not in roots:
            errors.append(f"{producer}: grant names an unauthorized root {root!r}")
        digest = str(grant.get("source_sha256") or "")
        if not _SHA256.fullmatch(digest):
            errors.append(f"{producer}: grant lacks a source fingerprint")
        if grant.get("status") not in {"active", "revoked"}:
            errors.append(f"{producer}: unknown grant status {grant.get('status')!r}")
        by_producer_root_class.setdefault((root, producer, write_class), []).append(grant)
        by_producer_class.setdefault((producer, write_class), []).append(grant)

    for (root, producer, write_class), group in by_producer_root_class.items():
        active = [grant for grant in group if grant.get("status") == "active"]
        if len(active) > 1:
            # Two live grants for one producer is a conflict; it must not silently win.
            errors.append(
                f"{producer}: conflicting active grants for {root!r} "
                f"and write class {write_class!r}"
            )
    for (producer, write_class), group in by_producer_class.items():
        active = [grant for grant in group if grant.get("status") == "active"]
        if len(active) > 1:
            errors.append(
                f"{producer}: write class {write_class!r} has active grants "
                "for multiple roots"
            )
    return errors


def register(root: Path, *, producer: str, source_sha256: str, output_root: str,
             owner: str, granted_by: str, granted_at: str, retention: str,
             write_class: str = DEFAULT_WRITE_CLASS) -> dict[str, Any]:
    """Add one class-specific grant bound to the reviewed producer fingerprint."""
    write_class = _normalize_write_class(write_class)
    producer_path = Path(root) / producer
    if not producer_path.is_file():
        raise OutputRootError(f"producer not found: {producer}")
    if _sha256_file(producer_path) != source_sha256:
        raise OutputRootError(
            f"{producer}: source does not match the reviewed fingerprint")
    if retention not in RETENTION_CLASSES:
        raise OutputRootError(f"unknown retention class {retention!r}")
    document = load_registry(root)
    document.setdefault("roots", {}).setdefault(
        _normalize(output_root), {
            "owner": owner, "granted_by": granted_by, "granted_at": granted_at,
            "retention": retention, "invocation_model": "stateless",
        })
    existing = [grant for grant in document.get("grants", [])
                if _normalize(str(grant.get("producer"))) == _normalize(producer)
                and _normalize_write_class(
                    str(grant.get("write_class", DEFAULT_WRITE_CLASS))
                ) == write_class
                and grant.get("status") == "active"]
    if existing:
        raise OutputRootError(
            f"{producer} already holds an active grant for write class {write_class!r}"
        )
    document["grants"].append({
        "producer": _normalize(producer), "root": _normalize(output_root),
        "source_sha256": source_sha256, "status": "active",
        "write_class": write_class,
    })
    registered = Path(root) / REGISTRY_RELATIVE
    registered.parent.mkdir(parents=True, exist_ok=True)
    registered.write_text(json.dumps(document, indent=1, sort_keys=True) + "\n",
                          encoding="utf-8")
    return document


def revoke(root: Path, *, producer: str, output_root: str, revoked_by: str,
           revoked_at: str, reason: str,
           write_class: str = DEFAULT_WRITE_CLASS) -> dict[str, Any]:
    """Revoke by naming the grant, never the root alone.

    The record is retained with `status: revoked`: replay then resolves `unresolved` from the
    revocation, and a later grant is a new record rather than an edited one.
    """
    write_class = _normalize_write_class(write_class)
    document = load_registry(root)
    target = None
    for grant in document.get("grants", []):
        if (_normalize(str(grant.get("producer"))) == _normalize(producer)
                and _normalize(str(grant.get("root"))) == _normalize(output_root)
                and _normalize_write_class(
                    str(grant.get("write_class", DEFAULT_WRITE_CLASS))
                ) == write_class
                and grant.get("status") == "active"):
            target = grant
            break
    if target is None:
        raise OutputRootError(
            f"no active grant for {producer} under {output_root} "
            f"and write class {write_class!r}"
        )
    target["status"] = "revoked"
    target["revoked_by"] = revoked_by
    target["revoked_at"] = revoked_at
    target["revocation_reason"] = reason
    registered = Path(root) / REGISTRY_RELATIVE
    registered.write_text(json.dumps(document, indent=1, sort_keys=True) + "\n",
                          encoding="utf-8")
    return document
