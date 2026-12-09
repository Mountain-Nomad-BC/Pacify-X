"""Identity, custody, and execution-lifetime separation regressions.

These lock the architectural correction made under explicit owner authorization
(2026-12-08): an applied release identity describes the source being certified and
therefore outlives any single stage's execution window, process lease, or
lifecycle state. Time elapsed is not source drift, and a recoverable custody
failure must never invalidate otherwise valid identity or completed evidence.

Every case below distinguishes the failure modes the owner required separating:

* genuine source identity mismatch;
* missing or unresolved identity evidence;
* expired execution custody or process lease;
* recoverable infrastructure/lifecycle failure;
* actual certification failure.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from runtime import cli as runtime_cli
from runtime import release_source_identity


def _status(state: str, *, valid: bool = True, errors=(), identity=None):
    return {
        "campaign_id": "pacify-x-private-20261122-test",
        "state": state,
        "valid": valid,
        "errors": list(errors),
        "identity": identity,
    }


def _kernel(release_version: str = "0.9.3"):
    """A complete applied-identity kernel: exactly the recorded release fields."""
    from runtime.release_source_identity import KERNEL_FIELDS

    return {
        "campaign_id": "pacify-x-private-20261122-test",
        "repair_campaign_id": "pacify-x-rev1xx-day1-test",
        "release_version": release_version,
        "extension_version": "0.9.3",
        "source_product_digest": "b" * 64,
        "source_harness_digest": "c" * 64,
        "source_manifest_sha256": "f" * 64,
        "source_file_count": 15388,
        "release_policy_sha256": "1" * 64,
        "release_identity_sha256": "a" * 64,
        "source_freeze": {
            "path": "registry/source-freeze/current-campaign/" + "0" * 64 + "/receipt.json",
            "sha256": "0" * 64,
        },
        **{name: None for name in KERNEL_FIELDS if name not in {
            "campaign_id", "repair_campaign_id", "release_version", "extension_version",
            "source_product_digest", "source_harness_digest", "source_manifest_sha256",
            "source_file_count", "release_policy_sha256", "release_identity_sha256",
        }},
    }


@pytest.fixture()
def project_root(tmp_path: Path) -> Path:
    """A real directory: the resolver resolves its root strictly."""
    root = tmp_path / "project"
    root.mkdir()
    return root


@pytest.fixture()
def captured(monkeypatch: pytest.MonkeyPatch):
    """Stub the two siblings so the test exercises the identity gate itself."""
    import runtime.release_identity as release_identity

    monkeypatch.setattr(
        release_source_identity, "current_campaign", lambda _root: True
    )
    monkeypatch.setattr(
        release_identity, "authoritative_version", lambda _root: "0.9.3"
    )
    seen = {}

    def anchor(root, reference, *, require_live=False):
        seen["require_live"] = require_live
        return {"reference": dict(reference), "receipt": {"tree_sha256": "d" * 64,
                                                          "archive": {"sha256": "e" * 64}}}

    import runtime.release_repository_context as context

    monkeypatch.setattr(context, "verify_source_anchor", anchor)
    return seen


@pytest.mark.parametrize("state", ["active", "certified", "failed", "cleared"])
def test_identity_stays_valid_across_lifecycle_state(project_root: Path, monkeypatch, captured, state):
    """Lifecycle state is not drift: every state resolves while the source matches."""
    import runtime.release_campaign as campaign

    monkeypatch.setattr(campaign, "release_campaign_status",
                        lambda _root, verify_source=True: _status(state, identity=_kernel()))

    result = release_source_identity.capture_release_source_identity(project_root, version="0.9.3")

    assert result["valid"] is True, result.get("errors")
    assert result["source_product_digest"] == "b" * 64
    assert result["source_harness_digest"] == "c" * 64
    # Live bytes are always revalidated against the anchor.
    assert captured["require_live"] is True


def test_identity_rejects_no_applied_record(project_root: Path, monkeypatch, captured):
    """Missing identity evidence is its own failure, never a silent pass."""
    import runtime.release_campaign as campaign

    monkeypatch.setattr(campaign, "release_campaign_status",
                        lambda _root, verify_source=True: _status("active", identity=None))

    result = release_source_identity.capture_release_source_identity(project_root, version="0.9.3")

    assert result["valid"] is False
    assert "no applied release identity" in result["errors"][0]


def test_identity_rejects_genuine_source_drift(project_root: Path, monkeypatch, captured):
    """Genuine mismatch is reported as drift, with the underlying reason attached."""
    import runtime.release_campaign as campaign

    monkeypatch.setattr(
        campaign,
        "release_campaign_status",
        lambda _root, verify_source=True: _status(
            "active", valid=False, errors=["source product digest changed after release identity apply"],
            identity=_kernel(),
        ),
    )

    result = release_source_identity.capture_release_source_identity(project_root, version="0.9.3")

    assert result["valid"] is False
    assert "source product digest changed" in result["errors"][0]


def test_identity_rejects_version_mismatch(project_root: Path, monkeypatch, captured):
    import runtime.release_campaign as campaign

    monkeypatch.setattr(campaign, "release_campaign_status",
                        lambda _root, verify_source=True: _status("active", identity=_kernel("0.9.2")))

    result = release_source_identity.capture_release_source_identity(project_root, version="0.9.3")

    assert result["valid"] is False
    assert "release version differs" in result["errors"][0]


def test_identity_resolution_failure_is_reported_not_compared(
    project_root: Path, monkeypatch, captured
):
    """A raising resolver yields invalid evidence, never a `None == None` success."""
    import runtime.release_repository_context as context

    def explode(*_args, **_kwargs):
        raise OSError("anchor unreadable")

    monkeypatch.setattr(context, "verify_source_anchor", explode)
    import runtime.release_campaign as campaign

    monkeypatch.setattr(campaign, "release_campaign_status",
                        lambda _root, verify_source=True: _status("active", identity=_kernel()))

    result = release_source_identity.capture_release_source_identity(project_root, version="0.9.3")

    assert result["valid"] is False
    assert "anchor unreadable" in result["errors"][0]
    assert result.get("source_product_digest") is None


def test_stage_admission_reference_is_immutable(tmp_path: Path, monkeypatch):
    """A stage-start identity is a frozen copy, never a live view."""
    import runtime.release_source_identity as rsi

    if not hasattr(rsi, "stage_start_identity"):
        pytest.skip("stage-start reference owner not present")

    source = _kernel()
    reference = rsi.stage_start_identity(
        tmp_path,
        kernel=source,
        campaign_id="pacify-x-private-20261122-test",
        stage="full_profile",
        admission_event_id="gap-event:test",
        predecessor_evidence=["evidence/release/x.json"],
    )
    assert reference["source_product_digest"] == "b" * 64

    source["source_product_digest"] = "z" * 64
    assert reference["source_product_digest"] == "b" * 64


def test_group_refresh_is_bounded_per_group(project_root: Path, monkeypatch):
    """Each stale group is its own supervised invocation; coverage is unchanged."""
    import runtime.cli as cli_mod
    import runtime.resource_lifecycle as lifecycle
    import runtime.test_orchestration_lock as lock
    import runtime.test_profiles as profiles
    import runtime.test_runner as runner_module

    monkeypatch.setenv(lock.OWNER_ENV, "owner-token")
    groups = {
        "a": {"group": "a", "timeout_seconds": 100, "disk_work_units": 1},
        "b": {"group": "b", "timeout_seconds": 200, "disk_work_units": 1},
    }
    state = {
        "groups": [
            {"group": "a", "current": False, "fresh": False, "passed": False},
            {"group": "b", "current": False, "fresh": False, "passed": False},
        ]
    }

    def group_status(_root):
        # Each invocation completes exactly one group, as the real owner does.
        return {"groups": [dict(row) for row in state["groups"]]}

    monkeypatch.setattr(profiles, "resolve_test_groups", lambda _root: list(groups.values()))
    monkeypatch.setattr(profiles, "group_status", group_status)
    monkeypatch.setattr(runner_module, "validate_timeout", lambda value: value)
    monkeypatch.setattr(
        runner_module,
        "aggregate_test_disk_consumption_limit",
        lambda _units: 1024,
        raising=False,
    )

    invocations: list[list[str]] = []

    def fake_run(argv, **_kwargs):
        invocations.append(list(argv))
        name = argv[-1]
        for row in state["groups"]:
            if row["group"] == name:
                row.update(fresh=True, passed=True, current=True)
        return {
            "valid": True,
            "returncode": 0,
            "exit_code": 0,
            "supervision_status": "exited",
            "process_tree_terminated": True,
            "timed_out": False,
        }

    monkeypatch.setattr(runner_module, "run_test_command", fake_run, raising=False)
    monkeypatch.setattr(lifecycle, "ResourceManager", lambda *a, **k: _FakeManager())

    result = cli_mod._refresh_stale_groups_for_full_profile(project_root)

    assert result["stale_groups"] == ["a", "b"]
    assert result["valid"] is True
    # One bounded invocation per group, each naming exactly its own group.
    assert [call[-1] for call in invocations] == ["a", "b"]
    assert all("run" in call for call in invocations)


class _FakeManager:
    class ledger:
        @staticmethod
        def load():
            return []

        @staticmethod
        def all():
            return []

    @staticmethod
    def reconcile(apply=False):
        return {"valid": True}
