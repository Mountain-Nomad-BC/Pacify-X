"""Shared fault injectors for archive custody tests.

Both archive owners (committed WAL and project-map history) need the same
adversarial case: the archive is replaced immediately after it verifies. The
injector was duplicated in both test modules; structural integrity reports that
as duplicated logic, so it lives here once.
"""

from __future__ import annotations

from pathlib import Path


def replace_after_verify(verify):
    """Return a `_verify_archive` replacement that corrupts the image after verifying.

    The returned callable preserves the verified digest, so the caller's own
    post-verification check is what must catch the substitution.
    """

    def replace_verified_image(path: Path, manifest):
        digest = verify(path, manifest)
        path.write_bytes(b"not the verified recovery archive")
        return digest

    return replace_verified_image


def flip_one_byte(archive: Path) -> None:
    """Corrupt an archive in place: same inode, same length, different bytes."""
    raw = bytearray(archive.read_bytes())
    raw[len(raw) // 2] ^= 0xFF
    archive.write_bytes(bytes(raw))


def rewrite_after_verify(verify):
    """Return a `_verify_archive` replacement that flips one byte in place.

    Same inode and same length, so identity checks alone cannot detect it; only
    the digest comparison can.
    """

    def rewrite_verified_image(path: Path, manifest):
        digest = verify(path, manifest)
        raw = bytearray(path.read_bytes())
        raw[len(raw) // 2] ^= 0xFF
        path.write_bytes(bytes(raw))
        return digest

    return rewrite_verified_image
