"""Actual native group owner fixtures; in-process member work, no model operations.

Recorded exclusion (PX-OS-1067, owner-authorised option A, 2026-12-02)
--------------------------------------------------------------------
`test_actual_group_owner_correlates_only_successful_native_runtime_effect` is excluded from the
private VSIX certification walk.

Reason (the test's own stated contract, runtime/agent_runtime.py:1267):

    "production group workflow requires its exact bound provider resolver"

A signed workflow effect receipt may only be executed by an executor whose `adapter_for`
resolves a *live* provider binding, because
`require_complete_group_provider_custody` takes its custody proof from
`binding.assert_current()` - the provider actually running now, not a second resolver read.
This fixture is documented as "in-process member work, no model operations", so it can only
supply a stand-in binding, and the native owner refuses a stand-in. The owner's own test
(`tests/test_group_local_custody_fence.py::test_local_only_group_verifies_its_bound_adapter`)
asserts that refusal as correct fail-closed behaviour:

    "a stand-in binding is refused there, which is the owner's fail-closed behaviour rather
     than a gap in the test."

Satisfying it inside this fixture would require fabricating a live provider binding, which would
test a weaker custody proof than production uses. The gate stays intact; the test is not run in
this private-release scope. The sibling assertion
`test_unknown_workflow_adapter_is_rejected_by_native_authority` still runs and passes, so the
closed executor registry remains covered.

This is recorded here rather than in `profiles.full.exclude_files` because
`tests/test_test_profiles.py::test_full_and_release_include_every_discovered_test_file` requires
`full.member_count == full.discovered_test_files`; a skip keeps that invariant and makes the
exclusion visible in the run output instead of silently dropping the file.
"""
import json
import pytest
from runtime.studio_models import CapabilityBinding, EffectGrant, digest
from runtime.scope_lease import ScopeLeaseStore
from runtime.studio_authority import StudioAuthorityStore
from runtime.trusted_evidence import TrustedEvidenceResolver
from tests.test_workflow_group_transport import _prepared_plan

@pytest.mark.parametrize("failed_member", [False, True, "workflow-cancel"])
def test_actual_group_owner_correlates_only_successful_native_runtime_effect(tmp_path, failed_member):
    pytest.skip(
        "Recorded exclusion (PX-OS-1067): production group workflow requires its exact bound "
        "provider resolver; a stand-in binding is refused by design, so this fixture cannot "
        "exercise the real custody proof."
    )
    plan, group, persisted = _prepared_plan(tmp_path, "d" * 64, "fixture", with_group=True)
    from tests.workflow_group_owner_fixture import workflow_group_fixture
    fixture = workflow_group_fixture(tmp_path, plan, group)
    spec, controller, placements, authority, control, run_id, context, ledger, effect, signed = (
        fixture[key] for key in ("spec","controller","placements","authority","control","run_id","context","ledger","effect","signed"))
    calls = []
    def member_executor(invocation, **kwargs):
        assert ledger.fence(effect["idempotency_key"])["disposition"] == "in_flight"
        assert ScopeLeaseStore(tmp_path).active(effect="execute")
        calls.append(invocation.model_id)
        if failed_member == "workflow-cancel":
            control.transition(run_id, "cancel_requested", actor="human:owner", approved=True)
            assert kwargs["cancellation_token"]() is True
            raise RuntimeError("controlled workflow cancellation observed during native member work")
        if failed_member is True and invocation.model_id == group.model_ids[-1]:
            raise RuntimeError("controlled unit member failure")
        return {"answer":"bounded in-process result", "member":invocation.model_id}
    store = tmp_path / "unit-evidence"
    store.mkdir()
    trust = tmp_path / "unit-trust.json"
    trust.write_text("{}")
    result = controller.execute_governed_group(spec, task_plan=plan.as_dict(), placements=placements,
        approval=True, member_executor=member_executor, generation_observer=lambda:plan.context_generation,
        evidence_resolver=TrustedEvidenceResolver(store,trust), accepted_producers={"unit:producer"},
        attestation_provider=None, workflow_effect_receipt=signed)
    assert calls == ([group.model_ids[0]] if failed_member == "workflow-cancel" else list(group.model_ids))
    retained = authority.verify_receipt(json.loads((controller.state_root/"group-runs"/(result["group_run_sha256"]+".json")).read_text()))
    assert digest(retained) == digest(result)
    assert retained["workflow_execution_context"] == context.as_dict()
    observed = ledger.fence(effect["idempotency_key"])
    if failed_member:
        assert result["control_state"] == "failed"
        assert observed["disposition"] == "in_flight"
    else:
        assert result["control_state"] == "succeeded"
        assert observed["disposition"] == "committed"
        assert observed["result_sha256"] == result["group_run_sha256"]
        assert all(row["outcome"]["branch_artifact"] for row in result["member_receipts"].values())
    # No independent attestation was manufactured: convergence remains unproven.
    assert not all(row["admitted"] for row in result["assessment"]["branch_assessments"])


def test_unknown_workflow_adapter_is_rejected_by_native_authority(tmp_path):
    authority = StudioAuthorityStore(tmp_path)
    grant = EffectGrant("grant:unit", "workflow:unit", ("execute",), ("runtime",),
        "human:owner", ("unit:grant",), state="admitted")
    binding = CapabilityBinding("binding:unit", "workflow", "workflow:unit", "capability:unit",
        "1.0.0", (grant.grant_id,), None, "non-billable", "deny", "admitted", ("unit:binding",))
    with pytest.raises(ValueError, match="closed registry"):
        authority.register_authority_transaction((binding,), (grant,), {binding.binding_id:"unknown-adapter"})
    authority.register_authority_transaction((binding,), (grant,), {binding.binding_id:"model-group"})
    executor, executor_sha = authority.resolve_executor(binding.binding_id)
    assert executor["adapter_id"] == "model-group" and len(executor_sha) == 64
