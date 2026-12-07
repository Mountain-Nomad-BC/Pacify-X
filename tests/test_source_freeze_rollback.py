"""PX-AUD-051: live equality does not establish retained rollback availability."""
import hashlib
import json
import zipfile

import pytest

from runtime.source_freeze import freeze_source, verify_freeze, _digest
from tests.test_source_freeze import _tiny_repo


@pytest.mark.parametrize('damage', ['missing', 'tampered', 'wrong-inventory', 'wrong-payload'])
def test_equal_source_does_not_imply_recoverable_archive(tmp_path, damage):
    root = _tiny_repo(tmp_path)
    receipt = freeze_source(root, freeze_id='rollback-fixture').receipt
    archive = root / receipt['archive']['path']
    if damage == 'missing':
        archive.rename(archive.with_suffix('.retained-unavailable'))
    elif damage == 'tampered':
        archive.write_bytes(archive.read_bytes() + b'tampered')
    else:
        with zipfile.ZipFile(archive) as original:
            contents = {name: original.read(name) for name in original.namelist()}
        with zipfile.ZipFile(archive, 'w') as changed:
            for name, data in contents.items():
                if damage == 'wrong-inventory' and name == 'runtime/a.py':
                    continue
                changed.writestr(name, b'A = 9\n' if damage == 'wrong-payload' and name == 'runtime/a.py' else data)
        receipt['archive']['sha256'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        receipt['archive']['byte_size'] = archive.stat().st_size
        receipt.pop('receipt_sha256')
        receipt['receipt_sha256'] = _digest(receipt)
        (root / 'registry/source_freeze.json').write_text(json.dumps(receipt))
    report = verify_freeze(root)
    assert report['valid'] is True  # Preserve the existing equality API.
    assert report['source_identity_equal'] is True
    assert report['rollback_readiness'] is False
    assert report['recoverable'] is False
    assert report['archive_present'] is (damage != 'missing')
    assert report['archive_sha_valid'] is (damage in {'wrong-inventory', 'wrong-payload'})


def test_valid_archive_remains_recoverable_after_live_drift(tmp_path):
    root = _tiny_repo(tmp_path)
    freeze_source(root, freeze_id='rollback-positive')
    report = verify_freeze(root)
    assert report['source_identity_equal'] is True
    assert report['rollback_readiness'] is True
    (root / 'runtime/a.py').write_text('A = 2\n')
    report = verify_freeze(root)
    assert report['valid'] is False
    assert report['source_identity_equal'] is False
    assert report['rollback_readiness'] is True
    assert report['recoverable'] is True


def test_recovery_probe_is_read_only_and_repeatable_concurrently(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    root = _tiny_repo(tmp_path)
    receipt = freeze_source(root, freeze_id='rollback-concurrent').receipt
    archive = root / receipt['archive']['path']
    before = archive.read_bytes()
    with ThreadPoolExecutor(max_workers=4) as pool:
        reports = list(pool.map(lambda _: verify_freeze(root), range(12)))
    assert all(report['rollback_readiness'] is True for report in reports)
    assert archive.read_bytes() == before
    # Reopening from the persisted receipt does not depend on in-memory issuer state.
    assert verify_freeze(root) == reports[0]


def test_probe_rejects_archive_descriptor_outside_repository(tmp_path):
    root = _tiny_repo(tmp_path)
    receipt = freeze_source(root, freeze_id='rollback-escape').receipt
    receipt['archive']['path'] = '../external.zip'
    receipt.pop('receipt_sha256')
    receipt['receipt_sha256'] = _digest(receipt)
    (root / 'registry/source_freeze.json').write_text(json.dumps(receipt))
    report = verify_freeze(root)
    assert report['source_identity_equal'] is True
    assert report['archive_present'] is False
    assert report['rollback_readiness'] is False
