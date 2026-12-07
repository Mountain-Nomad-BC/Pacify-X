"""Reject unsafe archive images before reading their payloads."""
import hashlib
import io
import tarfile

import pytest

from scripts import audit_source_archive as auditor


def _archive(path, extra=(), *, current=False, special=()):
    required = ['pyproject.toml', 'runtime/cli.py', 'runtime/operational_gap_ledger.py',
                'policies/rev1xx-validation.json' if current else '.agentic_engineering_os_px/project-registry.json']
    manifest = {}
    with tarfile.open(path, 'w:gz') as archive:
        for name, payload in [(name, b'x') for name in required] + list(extra):
            member = tarfile.TarInfo(name)
            member.size = len(payload)
            archive.addfile(member, io.BytesIO(payload))
            manifest[name] = hashlib.sha256(payload).hexdigest()
        for member in special:
            archive.addfile(member)
    return manifest


@pytest.mark.parametrize('payloads', [[b'x' * 2048], [b'x' * 512, b'y' * 512]])
def test_expanded_budget_is_checked_before_payload_read(tmp_path, monkeypatch, payloads):
    path = tmp_path / 'fixture.tar.gz'
    names = [f'payload-{i}.bin' for i in range(len(payloads))]
    manifest = _archive(path, list(zip(names, payloads)), current=True)
    monkeypatch.setattr(auditor, 'MAX_SOURCE_ARCHIVE_BYTES', 1024)
    assert path.stat().st_size < 1024
    original = tarfile.TarFile.extractfile
    def checked(archive, member):
        assert member.name != names[-1], 'over-budget payload must not be read'
        return original(archive, member)
    monkeypatch.setattr(tarfile.TarFile, 'extractfile', checked)
    result = auditor._inspect_archive(path, revision='disposable', worktree_attributes=False, current_manifest=manifest)
    assert result['valid'] is False


@pytest.mark.parametrize('name', ['../escape.py', '/absolute.py', 'runtime\\escape.py', 'C:/escape.py', 'runtime/../.tmp/hidden.py', 'runtime/cli.py', 'RUNTIME/CLI.PY'])
def test_unsafe_or_duplicate_git_member_names_are_refused(tmp_path, name):
    path = tmp_path / 'fixture.tar.gz'
    _archive(path, [(name, b'x')])
    assert auditor._inspect_archive(path, revision='disposable', worktree_attributes=False)['valid'] is False


@pytest.mark.parametrize('kind', [tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE, tarfile.DIRTYPE])
def test_links_special_files_and_forbidden_directories_are_refused(tmp_path, kind):
    path = tmp_path / 'fixture.tar.gz'
    member = tarfile.TarInfo('.tmp/' if kind == tarfile.DIRTYPE else 'unexpected')
    member.type = kind
    member.linkname = '../retained'
    _archive(path, special=[member])
    assert auditor._inspect_archive(path, revision='disposable', worktree_attributes=False)['valid'] is False


def test_normal_directory_and_regular_files_still_pass(tmp_path):
    path = tmp_path / 'fixture.tar.gz'
    member = tarfile.TarInfo('runtime/')
    member.type = tarfile.DIRTYPE
    _archive(path, special=[member])
    assert auditor._inspect_archive(path, revision='disposable', worktree_attributes=False)['valid'] is True


@pytest.mark.parametrize('current', [False, True])
def test_zero_byte_member_flood_is_bounded(tmp_path, monkeypatch, current):
    path = tmp_path / 'fixture.tar.gz'
    manifest = _archive(path, [('empty-a', b''), ('empty-b', b'')], current=current)
    monkeypatch.setattr(auditor, 'MAX_SOURCE_ARCHIVE_MEMBERS', 5, raising=False)
    result = auditor._inspect_archive(path, revision='disposable', worktree_attributes=False,
                                      current_manifest=manifest if current else None)
    assert result['valid'] is False


@pytest.mark.parametrize('invalid', ['invalid_name_encoding', 'truncated_gzip'])
def test_malformed_archive_returns_invalid_instead_of_crashing(tmp_path, invalid):
    path = tmp_path / 'fixture.tar.gz'
    if invalid == 'invalid_name_encoding':
        _archive(path, [(b'invalid-\xff'.decode('utf-8', errors='surrogateescape'), b'x')])
    else:
        path.write_bytes(b'\x1f\x8b\x08')
    result = auditor._inspect_archive(path, revision='disposable', worktree_attributes=False)
    assert result['valid'] is False
    assert result['errors']
