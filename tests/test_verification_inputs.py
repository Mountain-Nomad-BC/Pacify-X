"""Prepared verification-input counterexamples; next proof admission required."""
from collections import Counter
import json
import os
from pathlib import Path

import pytest

from runtime import test_profiles as owner
from runtime.verification_inputs import CapturedInputs, resolve_test_section
from runtime.input_files import cooperative_deadline
from tests.verification_fixtures import fixture
from tests.test_revision_campaign_lifecycle import project as revision_project


def test_revision_phase_publication_preserves_receipts_but_policy_changes_do_not(revision_project):
    from runtime import revision_campaign_lifecycle as lifecycle
    from runtime.project_revision_succession import ACTIVE_REVISION_PATH, current_revision_root
    from runtime.release_signing import canonical_bytes
    from runtime.verification_receipts import make_receipt
    from tests.test_revision_campaign_lifecycle import repair, receipt as operational_receipt, ADMISSION
    import hashlib

    root, revision, _ = revision_project
    fixture(root, count=2)
    repair(revision_project)
    lifecycle.close_intake(root, admission_event_id=ADMISSION, closure_authority='fixture-owner')
    lifecycle.freeze_repair(root, admission_event_id=ADMISSION,
                            evidence_path=operational_receipt(root, revision))
    lifecycle.advance_release_phase(root, before='repair_frozen', after='revision_reconciled',
                                    admission_event_id=ADMISSION)
    first = resolve_test_section(root, 'fixture')
    # A real receipt from a disposable successful execution, never live evidence.
    execution = {'valid': True, 'exit_code': 0, 'timed_out': False, 'duration_seconds': 1}
    receipt = make_receipt('section', first, execution)
    lifecycle.advance_release_phase(root, before='revision_reconciled', after='sections_current',
                                    admission_event_id=ADMISSION)
    second = resolve_test_section(root, 'fixture')
    assert first['input_sha256'] == second['input_sha256']
    assert first['chunks'] == second['chunks']
    assert receipt['input_sha256'] == second['input_sha256']

    # Semantic policy changes remain detectable even with a valid updated pointer.
    policy_path = revision / 'validation-policy.json'
    policy = json.loads(policy_path.read_text())
    policy['required_checks'] = ['new-real-requirement']
    policy_path.write_bytes(canonical_bytes(policy))
    pointer_path = root / ACTIVE_REVISION_PATH
    pointer = json.loads(pointer_path.read_text())
    pointer['policy_sha256'] = hashlib.sha256(policy_path.read_bytes()).hexdigest()
    pointer_path.write_bytes(canonical_bytes(pointer))
    assert current_revision_root(root) == revision
    third = resolve_test_section(root, 'fixture')
    assert third['input_sha256'] != second['input_sha256']
    assert third['chunks'][0]['input_sha256'] != second['chunks'][0]['input_sha256']

    # Raw authority tampering still fails the production selector.
    pointer['campaign_sha256'] = '0' * 64
    pointer_path.write_bytes(canonical_bytes(pointer))
    with pytest.raises(ValueError):
        resolve_test_section(root, 'fixture')


def test_successor_capture_keeps_authored_test_config_and_binds_revision_policy(tmp_path, monkeypatch):
    from runtime import project_revision_succession as succession
    policy = fixture(tmp_path, count=2)
    revision = tmp_path / '.agentic_engineering_os_px/project-revisions/prj_fixture'
    revision.mkdir(parents=True)
    validation = revision / 'validation-policy.json'
    validation.write_text('{"authority":"OWNER-FRESH-VALIDATION-001","campaign_id":"fixture"}')
    pointer = tmp_path / succession.ACTIVE_REVISION_PATH
    pointer.parent.mkdir(parents=True)
    pointer.write_text('{"fixture_generation":1}')
    # Isolate capture from the independently tested cryptographic selector.
    # The actual governed CLI regression also exercises the live selector.
    monkeypatch.setattr(succession, 'current_revision_root', lambda _root: revision)
    capture = CapturedInputs(tmp_path)
    capture.capture('registry/test_profiles.json')
    assert capture.config == policy
    first = resolve_test_section(tmp_path, 'fixture')
    assert 'registry/test_profiles.json' in first['inputs']
    assert validation.relative_to(tmp_path).as_posix() in first['inputs']
    assert succession.ACTIVE_REVISION_PATH.as_posix() in first['inputs']
    validation.write_text('{"authority":"OWNER-FRESH-VALIDATION-001","campaign_id":"changed"}')
    second = resolve_test_section(tmp_path, 'fixture')
    assert first['input_sha256'] != second['input_sha256']
    assert first['chunks'][0]['input_sha256'] != second['chunks'][0]['input_sha256']


def test_successor_capture_rejects_pointer_changes_after_acquisition(tmp_path, monkeypatch):
    from runtime import project_revision_succession as succession
    fixture(tmp_path, count=2)
    revision = tmp_path / '.agentic_engineering_os_px/project-revisions/prj_fixture'
    revision.mkdir(parents=True)
    (revision / 'validation-policy.json').write_text('{"campaign_id":"fixture"}')
    pointer = tmp_path / succession.ACTIVE_REVISION_PATH
    pointer.parent.mkdir(parents=True)
    pointer.write_text('{"fixture_generation":1}')
    monkeypatch.setattr(succession, 'current_revision_root', lambda _root: revision)
    capture = CapturedInputs(tmp_path)
    capture.capture('registry/test_profiles.json')
    pointer.write_text('{"fixture_generation":2}')
    with pytest.raises(ValueError, match='changed'):
        capture.verify()


def test_capture_has_no_hidden_timer_and_preserves_explicit_deadline(tmp_path):
    fixture(tmp_path)
    capture = CapturedInputs(tmp_path)
    assert capture.deadline == 1e99
    capture.capture("registry/test_profiles.json")
    capture.verify()
    explicit = CapturedInputs(tmp_path, deadline=1e98)
    assert explicit.deadline == 1e98
    assert cooperative_deadline() == 1e99
    assert cooperative_deadline(1e98) == 1e98


def test_multifile_chunks_preserve_the_exact_ordered_member_denominator(tmp_path):
    policy = fixture(tmp_path, count=19)
    policy["sections"]["fixture"]["chunk_size"] = 8
    (tmp_path / "registry/test_profiles.json").write_text(
        json.dumps(policy), encoding="utf-8"
    )

    section = owner.resolve_test_section(tmp_path, "fixture")
    expected = policy["sections"]["fixture"]["command"][3:]
    actual = [member for chunk in section["chunks"] for member in chunk["members"]]

    assert [chunk["member_count"] for chunk in section["chunks"]] == [8, 8, 3]
    assert actual == expected
    assert len(actual) == len(set(actual))


def test_one_section_does_not_reacquire_each_shared_input_for_every_chunk(tmp_path, monkeypatch):
    fixture(tmp_path)
    opened = Counter()
    original = Path.open

    def counted(path, *args, **kwargs):
        if path.is_relative_to(tmp_path):
            opened[path.relative_to(tmp_path).as_posix()] += 1
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", counted)
    result = owner.resolve_test_section(tmp_path, "fixture")
    assert result["valid"] is True and len(result["chunks"]) == 6
    assert opened["runtime/shared.py"] <= 2, dict(opened)
    assert opened["registry/test_profiles.json"] <= 2, dict(opened)


def test_policy_parse_and_input_identity_cannot_use_different_images(tmp_path, monkeypatch):
    fixture(tmp_path)
    policy_path = tmp_path / "registry/test_profiles.json"
    original = json.loads
    changed = False

    def loads(raw, *args, **kwargs):
        nonlocal changed
        value = original(raw, *args, **kwargs)
        if not changed and type(value) is dict and "fixture" in value.get("sections", {}):
            changed = True
            replacement = original(policy_path.read_text(encoding="utf-8"))
            replacement["sections"]["fixture"]["chunk_timeout_seconds"] = 11
            policy_path.write_text(json.dumps(replacement), encoding="utf-8")
        return value

    monkeypatch.setattr(json, "loads", loads)
    with pytest.raises(ValueError):
        owner.resolve_test_section(tmp_path, "fixture")
    assert changed


def test_same_size_same_mtime_edit_changes_next_request_identity(tmp_path):
    fixture(tmp_path)
    source = tmp_path / "runtime/shared.py"
    info = source.stat()
    before = owner.resolve_test_section(tmp_path, "fixture")
    source.write_text("VALUE = 2\n", encoding="utf-8")
    os.utime(source, ns=(info.st_atime_ns, info.st_mtime_ns))
    after = owner.resolve_test_section(tmp_path, "fixture")
    assert before["input_sha256"] != after["input_sha256"]
    assert before["chunks"][0]["input_sha256"] != after["chunks"][0]["input_sha256"]


def test_same_metadata_edit_during_resolution_cannot_produce_mixed_chunk_identity(tmp_path, monkeypatch):
    fixture(tmp_path)
    source = tmp_path / "runtime/shared.py"
    info = source.stat()
    original = Path.open
    changed = False

    class MutatingClose:
        def __init__(self, stream):
            self.stream = stream

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def __enter__(self):
            self.stream.__enter__()
            return self

        def __exit__(self, *args):
            nonlocal changed
            result = self.stream.__exit__(*args)
            if not changed:
                changed = True
                with original(source, "wb") as stream:
                    stream.write(b"VALUE = 2\n")
                os.utime(source, ns=(info.st_atime_ns, info.st_mtime_ns))
            return result

    def opened(path, *args, **kwargs):
        stream = original(path, *args, **kwargs)
        return MutatingClose(stream) if path == source and not changed else stream

    monkeypatch.setattr(Path, "open", opened)
    with pytest.raises(ValueError):
        owner.resolve_test_section(tmp_path, "fixture")
    assert changed


def test_sibling_workspace_creation_does_not_invalidate_captured_root(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    fixture(root)
    capture = CapturedInputs(root)
    result = resolve_test_section(root, "fixture", capture=capture)

    (tmp_path / "unrelated-sibling").mkdir()
    capture.verify()

    assert result["valid"] is True


@pytest.mark.parametrize("kind", ["absolute", "relative", "imported-submodule", "test-helper", "conftest", "literal-dynamic"])
def test_section_identity_covers_actual_local_dependency_edits(tmp_path, kind):
    policy = fixture(tmp_path, count=2)
    test = tmp_path / "tests/test_fixture_0.py"
    shared = tmp_path / "runtime/shared.py"
    dependent = tmp_path / "runtime/deep.py"
    dependent.write_text("VALUE = 1\n", encoding="utf-8")
    (tmp_path / "runtime/__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "tests/__init__.py").write_text("", encoding="utf-8")
    if kind == "absolute":
        shared.write_text("import runtime.deep\n", encoding="utf-8")
    elif kind == "relative":
        shared.write_text("from .deep import VALUE\n", encoding="utf-8")
    elif kind == "imported-submodule":
        shared.write_text("from runtime import deep\n", encoding="utf-8")
    elif kind == "test-helper":
        dependent = tmp_path / "tests/helpers.py"
        dependent.write_text("VALUE = 1\n", encoding="utf-8")
        test.write_text("from tests.helpers import VALUE\n", encoding="utf-8")
    elif kind == "conftest":
        dependent = tmp_path / "conftest.py"
        dependent.write_text("VALUE = 1\n", encoding="utf-8")
    else:
        shared.write_text("import importlib\nimportlib.import_module('runtime.deep')\n", encoding="utf-8")
    assert dependent.relative_to(tmp_path).as_posix() not in policy["sections"]["fixture"]["source_patterns"]
    before = owner.resolve_test_section(tmp_path, "fixture")
    dependent.write_text("VALUE = 2\n", encoding="utf-8")
    after = owner.resolve_test_section(tmp_path, "fixture")
    assert before["input_sha256"] != after["input_sha256"], kind
    assert before["chunks"][0]["input_sha256"] != after["chunks"][0]["input_sha256"], kind


@pytest.mark.parametrize("statement", ["from . import deep", "from runtime import deep", "from .deep import VALUE"])
def test_existing_group_dependency_owner_resolves_relative_and_submodule_imports(tmp_path, statement):
    fixture(tmp_path, count=2)
    (tmp_path / "runtime/__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "runtime/shared.py").write_text(statement + "\n", encoding="utf-8")
    (tmp_path / "runtime/deep.py").write_text("VALUE = 1\n", encoding="utf-8")
    result = owner._local_python_dependencies(tmp_path, ["runtime/shared.py"])
    assert "runtime/deep.py" in result


@pytest.mark.parametrize("statement", ["from . import deep", "from .deep import VALUE"])
def test_capture_relative_imports_under_nonidentifier_directory(tmp_path, statement):
    package = tmp_path / ".repair-tools/nested-work"
    package.mkdir(parents=True)
    (package / "writer.py").write_text(statement + "\n")
    dependency = package / "deep.py"
    dependency.write_text("VALUE = 1\n")
    capture = CapturedInputs(tmp_path)
    members = capture.closure([".repair-tools/nested-work/writer.py"])
    assert ".repair-tools/nested-work/deep.py" in members
    capture.verify()
    dependency.write_text("VALUE = 2\n")
    with pytest.raises(ValueError, match="changed"):
        capture.verify()


def test_declared_nonpython_asset_remains_an_input(tmp_path):
    policy = fixture(tmp_path, count=2)
    (tmp_path / "assets").mkdir()
    path = tmp_path / "assets/config.json"
    path.write_bytes(b'{"mode":1}')
    policy["sections"]["fixture"]["source_patterns"].append("assets/config.json")
    (tmp_path / "registry/test_profiles.json").write_text(json.dumps(policy), encoding="utf-8")
    before = owner.resolve_test_section(tmp_path, "fixture")
    path.write_bytes(b'{"mode":2}')
    after = owner.resolve_test_section(tmp_path, "fixture")
    assert before["input_sha256"] != after["input_sha256"]
