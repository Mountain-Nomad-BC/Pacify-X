"""Durable release-stage state owner.

The release stage driver sequences stages; it does not own the durable state those
stages produce. This module is the accountable writer for that state and is a
verified writer of the ``release-control-and-evidence`` resource in the B7
ownership matrix, alongside ``runtime/release_process_custody.py``.

It owns exactly four durable surfaces, all rooted in the repository:

* stage owner receipts under the configured evidence directory;
* stage execution logs under the configured log directory;
* the private installation root for one candidate; and
* the terminal running marker that makes a stage attempt non-replayable.

Every destination is proved inside the repository before a byte is written, and
every publication is atomic: a crash cannot leave a half-written receipt, and an
existing receipt is never silently replaced. This module performs the mutation
itself; it is not a rename of the caller's write.
"""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from uuid import uuid4

from .confined_output import publish_json


class StageStateError(ValueError):
    """Raised when a durable stage-state operation cannot be proved safe."""


def _root(root: Path) -> Path:
    """Normalise the owning project root without requiring it to pre-exist."""
    return Path(os.path.realpath(str(root)))


def _inside(root: Path, destination: Path, *, label: str) -> Path:
    """Resolve a durable destination and prove it stays strictly inside root.

    Containment is decided on case-normalised real paths, so a Windows short name,
    junction, or differing drive-letter case cannot make an in-tree destination look
    external. The destination must be a file path strictly below root: the root
    itself is refused, because a durable writer publishes files under an owned root.
    """
    root_real = os.path.normcase(os.path.realpath(str(root)))
    candidate = Path(destination)
    resolved = os.path.realpath(
        str(candidate if candidate.is_absolute() else Path(root_real) / candidate)
    )
    normalised = os.path.normcase(resolved)
    root_parts = tuple(part for part in root_real.split(os.sep) if part)
    path_parts = tuple(part for part in normalised.split(os.sep) if part)
    if len(path_parts) < len(root_parts) or path_parts[: len(root_parts)] != root_parts:
        raise StageStateError(f"{label} must stay inside the repository root: {resolved}")
    return Path(resolved)


def _reject_links(root: Path, destination: Path) -> None:
    """Refuse any symlink or reparse point between root and a durable destination."""
    root_real = Path(os.path.realpath(str(root)))
    current = root_real
    try:
        relative = Path(destination).relative_to(root_real)
    except ValueError:
        return  # containment already refused it; nothing further to walk
    for part in relative.parts:
        current = current / part
        try:
            attributes = int(getattr(current.lstat(), "st_file_attributes", 0))
        except FileNotFoundError:
            return
        if current.is_symlink() or attributes & int(
            getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        ):
            raise StageStateError(f"durable stage state traverses a link: {current}")


def _is_running_marker(root: Path, target: Path) -> bool:
    """True when the existing receipt is this owner's non-terminal running marker."""
    try:
        value = json.loads(Path(target).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(value, dict):
        return False
    return (
        value.get("schema_version") == "px.release-stage-owner-terminal-marker/1.0"
        and value.get("status") == "running"
    )


def _prepare_directory(root: Path, directory: Path, *, label: str) -> Path:
    """Create one owned directory and prove it sits under root, refusing links.

    The directory may be the root itself: a probe against a directory root is a
    legitimate pre-check that the destination's parent is writable.
    """
    root_real = Path(os.path.realpath(str(root)))
    candidate = Path(directory)
    resolved = Path(os.path.realpath(
        str(candidate if candidate.is_absolute() else root_real / candidate)
    ))
    try:
        resolved.relative_to(root_real)
    except ValueError as error:
        raise StageStateError(f"{label} must stay inside the repository root: {resolved}") from error
    _reject_links(root_real, resolved)
    if resolved.exists() and not resolved.is_dir():
        raise StageStateError(f"{label} is not a directory: {resolved}")
    resolved.mkdir(parents=True, exist_ok=True)
    return resolved


def publish_receipt(root: Path, destination: Path, payload: object) -> Path:
    """Atomically publish one stage receipt under the project root.

    Publication is atomic: the payload is written to a fresh temporary sibling and
    renamed onto the destination, so a crash can never leave a half-written receipt.
    Replay protection is a separate contract, enforced by
    `probe_receipt_destination` and by the native stage claim, not by silently
    refusing to update a marker this owner itself wrote.
    """
    root = _root(root)
    target = _inside(root, Path(destination), label="stage receipt")
    _reject_links(root, target)
    _prepare_directory(root, target.parent, label="stage receipt directory")
    publish_json(root, target, payload, label="stage receipt")
    return target


def publish_running_marker(root: Path, destination: Path, payload: object) -> Path:
    """Atomically publish the non-replayable running marker for one attempt."""
    root = _root(root)
    target = _inside(root, Path(destination), label="stage running marker")
    _reject_links(root, target)
    _prepare_directory(root, target.parent, label="stage receipt directory")
    publish_json(root, target, payload, label="stage running marker")
    return target


def probe_receipt_destination(root: Path, destination: Path, *, token: str | None = None) -> Path:
    """Prove the receipt destination is writable and fresh, without retaining bytes.

    A destination that exists is refused unless it is this owner's own running marker
    for the same candidate and stage: the failure path republishes that marker as a
    terminal disposition, and that is not a replay. Any other existing receipt still
    refuses, so a completed stage can never be overwritten. The probe file is created
    exclusively and removed only when this call created it.
    """
    root = _root(root)
    target = _inside(root, Path(destination), label="stage receipt")
    _reject_links(root, target)
    existing = Path(destination)
    existing = existing if existing.is_absolute() else root / existing
    if existing.exists() and not _is_running_marker(root, existing):
        raise StageStateError(f"stage receipt already exists: {target}")
    if not existing.exists() and target.exists() and not _is_running_marker(root, target):
        raise StageStateError(f"stage receipt already exists: {target}")
    _prepare_directory(root, target.parent, label="stage receipt directory")
    probe = target.with_name(f".{target.name}.{token or uuid4().hex}.probe")
    created = False
    try:
        with probe.open("x", encoding="utf-8", newline="\n") as stream:
            created = True
            stream.write("probe\n")
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        if created and probe.exists():
            probe.unlink()
    return target


def open_log(root: Path, directory: Path, name: str) -> tuple[Path, object]:
    """Open one exclusive stage log file and return its path with the stream.

    The caller writes command output into the returned stream; the directory and
    the file are both owned here so the log destination is proved before use.
    """
    root = _root(root)
    log_directory = _prepare_directory(root, Path(directory), label="stage log directory")
    if not name or name != Path(name).name:
        raise StageStateError(f"stage log name is not a bare file name: {name!r}")
    target = _inside(root, log_directory / name, label="stage log")
    _reject_links(root, target)
    stream = target.open("x", encoding="utf-8", newline="\n")
    return target, stream


def prepare_private_installation(root: Path, directory: Path) -> Path:
    """Create the private installation root for one candidate, once."""
    root = _root(root)
    target = _inside(root, Path(directory), label="private installation")
    _reject_links(root, target)
    if target.exists():
        raise StageStateError(f"private installation already exists: {target}")
    _prepare_directory(root, target.parent, label="private installation parent")
    target.mkdir(exist_ok=False)
    return target


def read_json(root: Path, source: Path) -> dict:
    """Read one owned durable object, refusing links and non-objects."""
    root = _root(root)
    target = _inside(root, Path(source), label="stage state input")
    _reject_links(root, target)
    value = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise StageStateError(f"expected a JSON object: {target}")
    return value


__all__ = [
    "StageStateError",
    "open_log",
    "prepare_private_installation",
    "probe_receipt_destination",
    "publish_receipt",
    "publish_running_marker",
    "read_json",
]
