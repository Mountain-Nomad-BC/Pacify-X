"""Canonical campaign state resolver for certification pipeline coherence.

Eliminates manual sync of predecessor/successor IDs across multiple scripts
by computing and caching the authoritative campaign state once.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


CANONICAL_STAGES = [
    "archive_clear",
    "reconcile",
    "identity",
    "sections",
    "full_profile",
    "validate",
    "package",
    "install",
    "installed_operational",
    "card_reconcile",
    "preflight",
    "finalize",
]

CAMPAIGN_STATE_PATH = Path(".engineering-bootstrap/runtime-core/campaign_state.json")


@dataclass(frozen=True)
class CertificationState:
    """Immutable certification campaign state."""
    
    predecessor_id: str
    predecessor_state: str
    successor_id: str
    candidate_identity: str
    created_utc: str
    source_fingerprint: str
    expected_stages: list[str]
    schema_version: str = "px.certification-state/1.0"
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "predecessor_id": self.predecessor_id,
            "predecessor_state": self.predecessor_state,
            "successor_id": self.successor_id,
            "candidate_identity": self.candidate_identity,
            "created_utc": self.created_utc,
            "source_fingerprint": self.source_fingerprint,
            "expected_stages": self.expected_stages,
        }
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CertificationState:
        return cls(
            predecessor_id=data["predecessor_id"],
            predecessor_state=data["predecessor_state"],
            successor_id=data["successor_id"],
            candidate_identity=data["candidate_identity"],
            created_utc=data["created_utc"],
            source_fingerprint=data["source_fingerprint"],
            expected_stages=data["expected_stages"],
            schema_version=data.get("schema_version", "px.certification-state/1.0"),
        )


def _derive_predecessor_from_evidence(root: Path) -> tuple[str, str]:
    """Scan certification evidence directory to find last completed campaign.
    
    Returns: (campaign_id, terminal_state)
    """
    evidence_dir = root / ".engineering-bootstrap/runtime-core/release-preflight"
    if not evidence_dir.exists():
        return "pacify-x-certification-20260918-final166-single", "failed"
    
    receipts = sorted(evidence_dir.glob("*.json"), reverse=True)
    for receipt_path in receipts:
        try:
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            campaign_id = receipt.get("campaign_id") or receipt.get("run_id")
            state = receipt.get("state", "unknown")
            if campaign_id:
                return campaign_id, state
        except (json.JSONDecodeError, OSError):
            continue
    
    return "pacify-x-certification-20260918-final166-single", "failed"


def _derive_candidate_identity(root: Path) -> str:
    """Derive candidate identity from git HEAD.
    
    Returns: git commit SHA or deterministic fallback.
    """
    try:
        git_dir = root / ".git"
        if not git_dir.exists():
            return "unknown-source"
        
        head_file = git_dir / "HEAD"
        if head_file.is_file():
            head_content = head_file.read_text(encoding="utf-8").strip()
            if head_content.startswith("ref: "):
                ref_path = git_dir / head_content[5:]
                if ref_path.is_file():
                    return ref_path.read_text(encoding="utf-8").strip()[:12]
            else:
                return head_content[:12]
    except (OSError, UnicodeDecodeError):
        pass
    
    return "unknown-source"


def _compute_source_fingerprint(root: Path) -> str:
    """Compute deterministic fingerprint of relevant source state.
    
    Hashes: pyproject.toml, key config files, runtime module count.
    Does NOT re-hash all source (that's engine_identity's job).
    """
    hasher = hashlib.sha256()
    
    # Hash pyproject.toml as policy anchor
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        hasher.update(pyproject.read_bytes())
    
    # Hash key runtime files that affect certification
    for fname in ("runtime/release_boundary.py", "runtime/engine_identity.py"):
        fpath = root / fname
        if fpath.is_file():
            hasher.update(fpath.read_bytes())
    
    return hasher.hexdigest()[:16]


def resolve_certification_state(root: Path, force_refresh: bool = False) -> CertificationState:
    """Resolve and cache the canonical certification state.
    
    Args:
        root: Repository root
        force_refresh: Ignore cached state and recompute
    
    Returns:
        Immutable CertificationState
    """
    root = root.resolve(strict=True)
    state_file = root / CAMPAIGN_STATE_PATH
    
    # Return cached state if valid and not forced
    if not force_refresh and state_file.is_file():
        try:
            cached = json.loads(state_file.read_text(encoding="utf-8"))
            return CertificationState.from_dict(cached)
        except (json.JSONDecodeError, KeyError, OSError):
            pass
    
    # Derive all components
    pred_id, pred_state = _derive_predecessor_from_evidence(root)
    succ_id = f"pacify-x-certification-{datetime.now(timezone.utc).strftime('%Y%m%d')}-final167-single"
    candidate_id = _derive_candidate_identity(root)
    source_fp = _compute_source_fingerprint(root)
    
    state = CertificationState(
        predecessor_id=pred_id,
        predecessor_state=pred_state,
        successor_id=succ_id,
        candidate_identity=candidate_id,
        created_utc=datetime.now(timezone.utc).isoformat() + "Z",
        source_fingerprint=source_fp,
        expected_stages=CANONICAL_STAGES,
    )
    
    # Write canonical state
    state_file.parent.mkdir(parents=True, exist_ok=True)
    prepared = state_file.with_name(f".{state_file.name}.{os.getpid()}.prepared")
    prepared.write_text(
        json.dumps(state.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    os.replace(prepared, state_file)
    
    return state


def get_certification_state(root: Path) -> CertificationState:
    """Get cached certification state without recomputing.
    
    Args:
        root: Repository root
    
    Returns:
        CertificationState or raises if not cached
    """
    root = root.resolve()
    state_file = root / CAMPAIGN_STATE_PATH
    
    if not state_file.is_file():
        raise FileNotFoundError(
            f"Campaign state not resolved. Run resolve_certification_state first."
        )
    
    cached = json.loads(state_file.read_text(encoding="utf-8"))
    return CertificationState.from_dict(cached)
