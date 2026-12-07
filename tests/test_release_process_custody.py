"""Native batch budget regression: quiet owners may report only at completion."""
import sys
import json
import pytest
from runtime.release_process_custody import (
    release_command_budget, release_command_supervision_budget,
)
from runtime.process_supervisor import ProcessSupervisor
from runtime.resource_lifecycle import ResourceManager


def test_profile_disk_envelope_composes_registered_group_work_units(tmp_path):
    from runtime.release_process_custody import release_command_disk_work_units
    from runtime.test_runner import TEST_DISK_CONSUMPTION_LIMIT_BYTES

    (tmp_path / "registry").mkdir()
    policy = tmp_path / "registry/test_profiles.json"
    policy.write_text(json.dumps({"groups": {"ordinary": {}, "derived": {"disk_work_units": 4}}}))
    units = release_command_disk_work_units(tmp_path, "full_profile")
    assert units == 6  # 1 ordinary + 4 derived + 1 cross-group.
    budget = release_command_supervision_budget(10, disk_work_units=units)
    assert budget["disk_consumption_limit_bytes"] == 6 * TEST_DISK_CONSUMPTION_LIMIT_BYTES
    assert release_command_disk_work_units(tmp_path, "sections-derived") == 1
    for invalid in (0, -1, True, "4"):
        policy.write_text(json.dumps({"groups": {"derived": {"disk_work_units": invalid}}}))
        with pytest.raises(ValueError):
            release_command_disk_work_units(tmp_path, "full_profile")


@pytest.mark.parametrize("work_units,expected", [(1, "disk_budget_exceeded"), (6, "exited")])
def test_native_profile_coordinator_disk_envelope_keeps_single_unit_ceiling(
    tmp_path, monkeypatch, work_units, expected
):
    """r regression: aggregate usage must not inherit one group's disk ceiling.

    Inject only the observed disk measurement; real native supervision still
    creates, bounds, terminates and proves closure of the actual child tree.
    """
    from types import SimpleNamespace
    gib = 1024 ** 3
    observations = iter((100 * gib, 88 * gib))
    monkeypatch.setattr("runtime.process_supervisor.shutil.disk_usage",
        lambda _path: SimpleNamespace(total=200 * gib, used=100 * gib,
                                      free=next(observations, 88 * gib)))
    budget = release_command_supervision_budget(5, disk_work_units=work_units)
    manager = ResourceManager(tmp_path / "resources.json")
    result = ProcessSupervisor(manager).run(
        [sys.executable, "-B", "-c", "import time;print('ready',flush=True);time.sleep(0.5)"],
        cwd=tmp_path,
        action={"action_id": "profile-disk-regression", "effects": ["process"],
                "allowed_effects": ["process"], "owned_paths": [str(tmp_path)],
                "target_paths": [], "budget": budget, "limits": budget,
                "approval": True, "policy_override_requested": False},
        project_id="fixture", run_id="profile-disk-regression", lane_id="causal", creator="test")
    assert result.status == expected
    assert result.tree_closed
    if expected == "exited":
        assert result.exit_code == 0 and "ready" in result.stdout.text


def test_quiet_batch_can_complete_after_the_former_startup_cutoff(tmp_path):
    script = tmp_path / "quiet.py"
    script.write_text("import time\ntime.sleep(31)\n", encoding="utf-8")
    manager = ResourceManager(tmp_path / "resources.json")
    budget = release_command_budget(45)
    result = ProcessSupervisor(manager).run(
        [sys.executable, "-B", str(script)], cwd=tmp_path,
        action={"action_id": "quiet-batch-regression", "effects": ["process"],
                "allowed_effects": ["process"], "owned_paths": [str(tmp_path)],
                "target_paths": [], "budget": budget, "limits": budget, "approval": True,
                "policy_override_requested": False},
        project_id="fixture", run_id="quiet-batch", lane_id="regression", creator="test",
    )
    assert result.status == "exited" and result.exit_code == 0
    assert result.tree_closed and result.stdout.total_bytes == 0


def test_nested_command_envelope_is_authoritative_and_shared():
    """The envelope function is the single source of nested command clocks."""
    from datetime import datetime, timedelta, timezone
    from runtime import test_profiles
    from runtime import release_process_custody

    envelope = test_profiles.nested_command_timeout_envelope(180)
    assert envelope == {
        "child_timeout_seconds": 180,
        "authority_expiry_seconds": (
            180 + test_profiles.NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS
        ),
    }
    # run_release_command derives its authority/lease expiry from the same
    # envelope; the child budget itself is never widened by the allowance.
    budget = release_process_custody.release_command_budget(180)
    assert budget["total_timeout_seconds"] == 180
    assert budget["total_timeout_seconds"] < envelope["authority_expiry_seconds"]
    try:
        test_profiles.nested_command_timeout_envelope(0)
    except ValueError:
        pass
    else:
        raise AssertionError("nonpositive child budget must be refused")
    # A stale clock is never reset after spawn: the expiry is computed once
    # from the envelope, not from supervision progress.
    expires = datetime.now(timezone.utc) + timedelta(
        seconds=envelope["authority_expiry_seconds"])
    assert expires > datetime.now(timezone.utc)


def test_nested_envelope_covers_slow_currentness_owner_around_short_child(tmp_path):
    """k terminal failure regression: nested native command clocks.

    The observed k failure spent about 142 seconds of pre-launch authority
    checks and suspended creation/Gremlin enrollment before the child process
    existed, and the enclosing lease expired while the wrapper was still
    settling. This regression exercises the same shape against the real
    supervisor: a currentness owner that blocks longer than the child's whole
    budget must not starve a short-lived child inside the shared envelope, the
    supervised child must still complete inside its own bounded budget, and
    the enclosing envelope must still reject genuine expiry and authority
    drift rather than silently widening.
    """
    import time
    from datetime import datetime, timedelta, timezone
    from runtime.test_profiles import nested_command_timeout_envelope
    from runtime.execution_context import ExecutionContext
    from runtime.process_supervisor import ProcessSupervisor
    from runtime.resource_lifecycle import ResourceManager

    child_seconds = 3
    envelope = nested_command_timeout_envelope(child_seconds)
    script = tmp_path / "short_child.py"
    script.write_text("print('child-complete', flush=True)\n", encoding="utf-8")
    manager = ResourceManager(tmp_path / "resources.json")

    def make_context(deadline):
        return ExecutionContext(
            execution_id="ctx-slow-currentness", parent_execution_id=None,
            root_execution_id="ctx-slow-currentness", project_id="fixture",
            session_id="slow-currentness-session", revision=1, epoch=1,
            generation_vector_sha256=None, authority_reference_sha256="a" * 64,
            effect_budget_sha256="b" * 64, cancellation_scope_id="scope",
            deadline_utc=deadline, actor_id="test", provider_id=None,
            trace_root_id="ctx-slow-currentness",
        )

    # Pre-launch checks exceed the nominal command budget. The former direct
    # release_command_budget(child_seconds) wiring times out before releasing
    # this trivial child, despite a live enclosing authority deadline.
    owner_calls = []

    def slow_currentness(context):
        owner_calls.append(time.monotonic())
        time.sleep(1)

    budget = release_command_supervision_budget(child_seconds)
    started = time.monotonic()
    result = ProcessSupervisor(manager).run(
        [sys.executable, "-B", str(script)], cwd=tmp_path,
        action={"action_id": "slow-currentness-regression", "effects": ["process"],
                "allowed_effects": ["process"], "owned_paths": [str(tmp_path)],
                "target_paths": [], "budget": budget, "limits": budget,
                "approval": True, "policy_override_requested": False},
        project_id="fixture", run_id="slow-currentness", lane_id="regression",
        creator="test", assert_execution_current=slow_currentness,
        execution_context=make_context(
            (datetime.now(timezone.utc) + timedelta(
                seconds=envelope["authority_expiry_seconds"])).isoformat().replace("+00:00", "Z")),
    )
    elapsed = time.monotonic() - started

    # Inner child completed validly inside its own bounded budget despite the
    # slow currentness owner.
    assert result.status == "exited" and result.exit_code == 0, result.status
    assert result.tree_closed
    assert "child-complete" in result.stdout.text
    assert elapsed < envelope["authority_expiry_seconds"]
    assert elapsed > child_seconds
    # The currentness owner actually ran (was not skipped).
    assert len(owner_calls) >= 1

    # Genuine expiry still rejects: a context whose deadline already passed
    # must fail closed before spawn, with no replay and no widened clock.
    manager_expired = ResourceManager(tmp_path / "resources-expired.json")
    try:
        ProcessSupervisor(manager_expired).run(
            [sys.executable, "-B", str(script)], cwd=tmp_path,
            action={"action_id": "expired-envelope", "effects": ["process"],
                    "allowed_effects": ["process"], "owned_paths": [str(tmp_path)],
                    "target_paths": [], "budget": budget, "limits": budget,
                    "approval": True, "policy_override_requested": False},
            project_id="fixture", run_id="expired-envelope", lane_id="regression",
            creator="test", assert_execution_current=slow_currentness,
            execution_context=make_context(
                (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat().replace("+00:00", "Z")),
        )
    except Exception as error:
        assert type(error).__name__ in {"PermissionError", "ProcessAdmissionExpired"}, error
    else:
        raise AssertionError("expired envelope must reject rather than widen")

    # Authority drift still rejects: a currentness owner that raises is
    # surfaced as a rejection, never converted into a cached approval.
    def rejecting_currentness(context):
        raise PermissionError("authority drift regression")

    manager_drift = ResourceManager(tmp_path / "resources-drift.json")
    try:
        ProcessSupervisor(manager_drift).run(
            [sys.executable, "-B", str(script)], cwd=tmp_path,
            action={"action_id": "drift-envelope", "effects": ["process"],
                    "allowed_effects": ["process"], "owned_paths": [str(tmp_path)],
                    "target_paths": [], "budget": budget, "limits": budget,
                    "approval": True, "policy_override_requested": False},
            project_id="fixture", run_id="drift-envelope", lane_id="regression",
            creator="test", assert_execution_current=rejecting_currentness,
            execution_context=make_context(
                (datetime.now(timezone.utc) + timedelta(
                    seconds=envelope["authority_expiry_seconds"])).isoformat().replace("+00:00", "Z")),
        )
    except PermissionError as error:
        assert "currentness" in str(error) or "drift" in str(error)
    else:
        raise AssertionError("rejecting currentness owner must fail closed")
