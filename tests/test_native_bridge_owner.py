"""Actual native JS producer consumed by the CPU bridge; no provider/network calls."""
import copy
import json
import os
from pathlib import Path
import shutil
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest

from runtime import vscode_model_bridge as bridge
from runtime.execution_context import execution_context_from_dict
from runtime.process_supervisor import ProcessSupervisor
from runtime.resource_lifecycle import ResourceManager, RunState

ROOT = Path(__file__).resolve().parents[1]
STATE = '.agentic_engineering_os_px/runtime-core/agent-console/task-state.json'


@pytest.fixture(scope='module')
def native():
    base = Path(os.environ['TMPDIR'])
    manager = ResourceManager(base / 'native-bridge-test-resources.json')
    name = 'native-bridge-' + uuid4().hex
    # Synthetic fixture lifetime ends with this managed pytest process. The
    # governed runner retains its own execution/cleanup receipts, not these bytes.
    workspace = manager.create_workspace(base, project_id='fixture', run_id=name, lane_id='repair', creator='test', retention_required=False)
    limits = dict(startup_timeout_seconds=60, idle_timeout_seconds=60, total_timeout_seconds=60,
                  graceful_shutdown_seconds=2, force_shutdown_seconds=5, stdout_limit_bytes=1048576, stderr_limit_bytes=65536)
    action = dict(action_id=name, effects=['process'], allowed_effects=['process'], owned_paths=[str(ROOT), workspace.path],
                  target_paths=[str(ROOT), workspace.path], budget=limits, limits=limits, approval=True, policy_override_requested=False)
    try:
        outcome = ProcessSupervisor(manager).run([shutil.which('node'), str(ROOT / 'tests/fixtures/native_bridge_state.js'), workspace.path],
            cwd=ROOT, action=action, project_id='fixture', run_id=name, lane_id='repair', creator='test',
            environment={**os.environ, 'TMP': workspace.path, 'TEMP': workspace.path, 'TMPDIR': workspace.path})
        assert outcome.tree_closed and not manager.ledger.get(outcome.resource_id).active
        assert outcome.exit_code == 0, outcome.stderr.text
        captured = json.loads(outcome.stdout.text)
        yield captured, Path(workspace.path)
    finally:
        manager.mark_run_ended(name, RunState.COMPLETED if 'captured' in locals() else RunState.FAILED)


@pytest.fixture
def prepared(native, monkeypatch):
    captured, base = native
    root = Path(captured['sourceRoot'])
    (root / STATE).write_text(json.dumps(captured['state']), encoding='utf-8')
    context = copy.deepcopy(captured['context'])
    profile = SimpleNamespace(max_output_tokens=128, context_tokens=12000, profile_id='fixture', profile_sha256='a'*64, lane='fast')
    monkeypatch.setattr(bridge, '_model', lambda *_: ({'model_sha256':'b'*64, 'session_id':'local-model-session-fixture', 'model_id':'fixture'}, profile, SimpleNamespace(_router_origin=lambda _: 'http://127.0.0.1:19876')))
    monkeypatch.setattr(bridge, '_gateway', lambda *_: pytest.fail('provider invocation forbidden'))
    payload = dict(profile_id='fixture', request_id=context['execution_id'], client_session_id=context['session_id'],
                   project_id=context['project_id'], messages=[{'role':'user','content':'fixture'}], execution_context=context)
    return root, payload, copy.deepcopy(captured['state']), base


def test_actual_js_context_accepts_original_physical_owner(prepared):
    root, payload, state, _ = prepared
    context = execution_context_from_dict(payload['execution_context'])
    assert context.as_dict() == payload['execution_context']
    assert context.task_owner_id == state['projectBinding']['taskOwnerId']
    assert context.native_task_id == state['runs'][0]['taskId']
    request, _ = bridge._request(ROOT, root, payload)
    bridge._recheck_native_execution(root, request)


def test_selected_profile_identity_matches_worker_context(prepared):
    """Reproduces the Nov19 dispatch-selection gap: an actual fabric host's selected
    profile/worker identity must survive into the Python request and recheck under a
    controlled model-readiness stub. Controlled stub replaces only model/profile
    resolution; the gateway is refused, so no provider or network call can occur."""
    root, payload, state, _ = prepared
    payload = dict(payload)
    payload['profile_id'] = 'selected-profile'
    profile = SimpleNamespace(max_output_tokens=512, context_tokens=4096, profile_id='selected-profile', profile_sha256='c'*64, lane='control')
    model = {'model_sha256': 'd'*64, 'session_id': 'local-model-session-selected', 'model_id': 'selected-model'}
    with patch.object(bridge, '_model', return_value=(model, profile, SimpleNamespace(_router_origin=lambda _: 'http://127.0.0.1:19876'))), \
            patch.object(bridge, '_gateway', side_effect=AssertionError('provider invocation forbidden')) as gateway:
        request, _ = bridge._request(ROOT, root, payload)
        bridge._recheck_native_execution(root, request)
        assert gateway.call_count == 0
    metadata = request.payload['metadata']
    assert metadata['profile_id'] == 'selected-profile'
    assert request.model_id == 'd' * 64
    assert metadata['native_task_owner']
    assert metadata['profile_sha256'] == 'c' * 64


def test_actual_js_legacy_context_keeps_original_field_set_and_digest(native):
    captured, _ = native
    legacy = captured['legacyContext']
    assert 'task_owner_id' not in legacy and 'native_task_id' not in legacy
    assert execution_context_from_dict(legacy).as_dict() == legacy


def test_copied_state_at_other_physical_root_is_refused(prepared):
    _, payload, state, base = prepared
    destination = base / 'copy' / 'project'
    (destination / STATE).parent.mkdir(parents=True)
    (destination / STATE).write_text(json.dumps(state), encoding='utf-8')
    with pytest.raises(ValueError, match='physical task owner'):
        bridge._request(ROOT, destination, payload)


@pytest.mark.parametrize('mutation', ['missing', 'malformed', 'uuid', 'directory', 'foreign-task', 'terminal-task', 'duplicate-task', 'terminal-run', 'task-revision'])
def test_changed_native_ownership_is_refused(prepared, mutation):
    root, payload, state, _ = prepared
    if mutation == 'missing': del state['projectBinding']
    elif mutation == 'malformed': state['projectBinding'] = []
    elif mutation == 'uuid': state['projectBinding']['taskOwnerId'] = str(uuid4())
    elif mutation == 'directory': state['projectBinding']['directoryIdentity']['inode'] = '1'
    elif mutation == 'foreign-task': state['runs'][0]['taskId'] = 'another-task'
    elif mutation == 'terminal-task': state['tasks'][0]['status'] = 'complete'
    elif mutation == 'duplicate-task': state['tasks'].append(copy.deepcopy(state['tasks'][0]))
    elif mutation == 'terminal-run': state['runs'][0]['status'] = 'cancelled'
    elif mutation == 'task-revision': state['tasks'][0]['revision'] += 1
    (root / STATE).write_text(json.dumps(state), encoding='utf-8')
    with pytest.raises(ValueError): bridge._request(ROOT, root, payload)


def test_same_path_replacement_is_refused(prepared):
    root, payload, state, base = prepared
    retained = base / 'retained-original-project'
    owned_root = base.resolve(strict=True)
    assert root.resolve(strict=True).is_relative_to(owned_root)
    assert retained.resolve(strict=False).is_relative_to(owned_root)
    assert (base / 'retained-replacement-project').resolve(strict=False).is_relative_to(owned_root)
    root.rename(retained)
    try:
        (root / STATE).parent.mkdir(parents=True)
        (root / STATE).write_text(json.dumps(state), encoding='utf-8')
        with pytest.raises(ValueError, match='physical task owner'): bridge._request(ROOT, root, payload)
    finally:
        root.rename(base / 'retained-replacement-project')
        retained.rename(root)


@pytest.mark.parametrize('operation', ['count', 'chat'])
def test_mutation_during_gateway_construction_refuses_dispatch(prepared, monkeypatch, operation):
    root, payload, state, _ = prepared
    calls = []
    def gateway(*_):
        state['tasks'][0]['revision'] += 1
        (root / STATE).write_text(json.dumps(state), encoding='utf-8')
        return SimpleNamespace(count_tokens=lambda *_: calls.append('count'), stream=lambda *_: calls.append('stream'))
    monkeypatch.setattr(bridge, '_gateway', gateway)
    with pytest.raises(ValueError, match='stale|changed before dispatch'):
        (bridge.count_tokens if operation == 'count' else bridge.stream_chat)(ROOT, root, payload)
    assert calls == []


def test_absent_native_identity_keeps_legacy_digest_but_cannot_authorize_native_bridge(prepared):
    root, payload, _, _ = prepared
    from dataclasses import replace
    legacy = replace(execution_context_from_dict(payload['execution_context']), task_owner_id=None, native_task_id=None, native_task_revision=None)
    assert 'task_owner_id' not in legacy.as_dict() and 'native_task_id' not in legacy.as_dict()
    assert execution_context_from_dict(legacy.as_dict()).as_dict() == legacy.as_dict()
    payload['execution_context'] = legacy.as_dict()
    with pytest.raises(ValueError, match='physical task owner'): bridge._request(ROOT, root, payload)


def test_non_agent_request_retains_separate_route(prepared):
    root, payload, _, _ = prepared
    del payload['execution_context']
    request, _ = bridge._request(ROOT, root, payload)
    assert 'native_task_owner' not in request.payload['metadata']
    bridge._recheck_native_execution(root, request)
