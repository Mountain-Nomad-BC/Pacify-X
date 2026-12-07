from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from runtime.memory_broker import build_memory_query_plan
from runtime.memory_vault import MemoryVault
from tests.test_memory_vault import record, NOW


def fixture_vault(tmp_path):
    vault = MemoryVault(tmp_path / 'memory', workspace_id='wsp', project_id='prj')
    value = record(certification_status='certified', retrieval_enabled=True, layer='L1')
    vault.append(value)
    return vault, value


def plan_for(vault):
    revision = vault.query_revisions()
    return build_memory_query_plan(
        project_id='prj', subject_id='task', actor_id='agent', agent_id='agent',
        binding_ids=('mem-one',), memory_classes=('decision',), tiers=('L1',),
        max_items=4, max_bytes=4096, max_tokens=1024, trust_floor=.8,
        max_age_seconds=3600, conflict_policy='quarantine', provenance_required=True,
        writeback_policy='deny', source_revision=revision['source_revision'],
        dependency_revisions=revision['dependency_revisions'],
    )


def test_native_revision_append_invalidates_old_plan_and_caller_record(tmp_path):
    vault, first = fixture_vault(tmp_path)
    old = plan_for(vault)
    assert vault.materialize_current_query(old, now_utc=NOW)['eligible'] is True
    second = replace(first, revision=2, summary='new canonical revision')
    vault.append(second)
    with pytest.raises(ValueError, match='stale'):
        vault.materialize_current_query(old, now_utc=NOW)
    current = plan_for(vault)
    with pytest.raises(PermissionError, match='differs'):
        vault.materialize_current_query(current, asserted_records=(first,), now_utc=NOW)
    result = vault.materialize_current_query(current, asserted_records=(second,), now_utc=NOW)
    assert result['eligible'] is True
    assert result['items'][0]['summary'] == second.summary


def test_native_lifecycle_revocation_invalidates_plan_and_quarantines_content(tmp_path):
    vault, _ = fixture_vault(tmp_path)
    old = plan_for(vault)
    vault.transition('mem-one', 'revoked', evidence=('owner-revocation',))
    with pytest.raises(ValueError, match='stale'):
        vault.materialize_current_query(old, now_utc=NOW)
    result = vault.materialize_current_query(plan_for(vault), now_utc=NOW)
    assert result['eligible'] is False
    assert result['items'] == []


def test_revision_owner_survives_restart_and_serializes_concurrent_readers(tmp_path):
    vault, _ = fixture_vault(tmp_path)
    plan = plan_for(vault)
    restarted = MemoryVault(vault.root, workspace_id='wsp', project_id='prj')
    assert restarted.query_revisions() == vault.query_revisions()
    with ThreadPoolExecutor(max_workers=4) as pool:
        receipts = list(pool.map(lambda _: restarted.materialize_current_query(plan, now_utc=NOW), range(12)))
    assert all(row['eligible'] for row in receipts)
    assert len({row['receipt_sha256'] for row in receipts}) == 1


def test_waiting_reader_rechecks_revision_after_native_writer_releases_lock(tmp_path):
    from threading import Event
    from runtime.file_lock import FileLock

    vault, first = fixture_vault(tmp_path)
    old = plan_for(vault)
    entered = Event()

    def waiting_reader():
        entered.set()
        return vault.materialize_current_query(old, now_utc=NOW)

    with ThreadPoolExecutor(max_workers=1) as pool:
        with FileLock(vault.root / '.memory-control/vault.lock'):
            future = pool.submit(waiting_reader)
            assert entered.wait(2)
            vault._append_locked(replace(first, revision=2, summary='writer committed new revision'))
        with pytest.raises(ValueError, match='stale'):
            future.result(timeout=10)


def test_foreign_plan_namespace_is_refused(tmp_path):
    vault, _ = fixture_vault(tmp_path)
    with pytest.raises(PermissionError, match='namespace'):
        vault.materialize_current_query(replace(plan_for(vault), project_id='foreign'), now_utc=NOW)


def test_linked_vault_lock_is_rejected_before_following_it(tmp_path):
    vault, _ = fixture_vault(tmp_path)
    lock = vault.root / '.memory-control/vault.lock'
    lock.rename(lock.with_suffix('.retained-fixture'))
    outside = tmp_path / 'outside-lock'
    outside.write_bytes(b'preserve')
    lock.symlink_to(outside)
    with pytest.raises(ValueError, match='link'):
        vault.query_revisions()
    assert outside.read_bytes() == b'preserve'


def test_unavailable_vault_is_not_initialized_by_revision_probe(tmp_path):
    root = tmp_path / 'absent-owner'
    vault = MemoryVault(root, workspace_id='wsp', project_id='prj')
    with pytest.raises(PermissionError, match='unavailable'):
        vault.query_revisions()
    assert not root.exists()
