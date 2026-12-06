import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest

from runtime.test_profiles import (
    PROCESSING_PHASES,
    ProcessingOrderBlocked,
    begin_repair_phase,
    close_repair_intake,
    freeze_repair_campaign,
    initialize_project_repair_campaign,
    reopen_invalid_repair_campaign,
    reopen_pre_freeze_repair_campaign,
    register_repair_findings,
    resolve_repair_findings,
    processing_stage_allowed,
    repair_campaign_status,
    require_processing_stage,
)
from runtime.release_campaign import (
    ReleaseCampaignBlocked,
    apply_release_identity,
    claim_release_stage,
    clear_release_identity,
    finish_release_stage,
    mark_pre_identity_owner_failure,
    release_campaign_status,
    supersede_consumed_cleared_release_campaign,
    supersede_failed_release_campaign,
)

from runtime.test_profiles import (
    _section_files,
    _structural_scan_files,
    build_test_group_index,
    group_receipt,
    group_status,
    resolve_test_groups,
    resolve_test_profile,
    resolve_test_section,
    read_section_chunk_receipt,
    section_chunk_receipt,
    section_chunk_receipt_path,
    section_receipt,
    section_status,
    stale_section_execution_order,
    governed_full_profile_timeout_envelope,
    governed_section_timeout_envelope,
    write_section_chunk_receipt,
)


def test_governed_section_stage_envelope_composes_every_child_and_cleanup():
    from runtime.test_profiles import NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS
    config = json.loads((ROOT / "registry/test_profiles.json").read_text(encoding="utf-8"))
    envelope = governed_section_timeout_envelope(ROOT)
    assert envelope["__sequential_stage__"] == sum(
        definition["timeout_seconds"] + 120 + NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS
        for definition in config["sections"].values()
    )
    assert all(
        envelope[name] > definition["timeout_seconds"]
        for name, definition in config["sections"].items()
    )


def test_nested_command_envelope_is_authoritative_and_bounded():
    from runtime.test_profiles import (
        NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS,
        nested_command_timeout_envelope,
    )
    envelope = nested_command_timeout_envelope(180)
    assert envelope == {
        "child_timeout_seconds": 180,
        "authority_expiry_seconds": 180 + NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS,
    }
    with pytest.raises(ValueError):
        nested_command_timeout_envelope(0)
    with pytest.raises(ValueError):
        nested_command_timeout_envelope(-1)


def test_governed_full_profile_envelope_composes_refresh_certification_and_owners():
    from runtime.test_profiles import NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS
    config = json.loads((ROOT / "registry/test_profiles.json").read_text(encoding="utf-8"))
    envelope = governed_full_profile_timeout_envelope(ROOT)
    refresh = max(
        config["profiles"]["full"]["timeout_seconds"],
        sum(item["timeout_seconds"] for item in config["groups"].values())
        + max(60, 15 * len(config["groups"])),
    )
    assert envelope == {
        "__group_refresh__": refresh,
        "__cross_group__": config["certification"]["cross_group_timeout_seconds"],
        "__profile_owner__": refresh
        + config["certification"]["cross_group_timeout_seconds"]
        + 120,
        "__sequential_stage__": refresh
        + config["certification"]["cross_group_timeout_seconds"]
        + 240
        + NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS,
    }


ROOT = Path(__file__).resolve().parents[1]


def test_testing_governance_receipt_excludes_mutable_processing_order_state():
    config = json.loads((ROOT / "registry/test_profiles.json").read_text(encoding="utf-8"))
    patterns = config["sections"]["testing-governance"]["source_patterns"]
    assert "registry/repair_campaign.json" not in patterns
    assert not any("processing-order/repair-campaign.json" in pattern for pattern in patterns)


def test_test_group_index_help_is_side_effect_free():
    target = ROOT / "registry/test_group_index.json"
    before = hashlib.sha256(target.read_bytes()).hexdigest()
    result = subprocess.run(
        [sys.executable, "scripts/build_test_group_index.py", "--help"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert "usage:" in result.stdout
    assert hashlib.sha256(target.read_bytes()).hexdigest() == before


def test_full_and_release_include_every_discovered_test_file():
    full = resolve_test_profile(ROOT, "full")
    release = resolve_test_profile(ROOT, "release")
    assert full["member_count"] == full["discovered_test_files"]
    assert release["members"] == full["members"]
    assert release["gates"]


def test_fast_keeps_ordinary_contract_checks_and_excludes_expensive_artifact_gates():
    fast = resolve_test_profile(ROOT, "fast")
    assert "tests/test_declared_suite_support.py" in fast["members"]
    assert "tests/test_exact_tool_certification.py" not in fast["members"]
    assert "tests/test_installed_wheel_e2e.py" not in fast["members"]
    assert (
        fast["timeout_seconds"] < resolve_test_profile(ROOT, "full")["timeout_seconds"]
    )
    assert fast["environment"]["PYTHONNOUSERSITE"] == "0"
    assert (
        resolve_test_profile(ROOT, "release")["environment"]["PYTHONNOUSERSITE"] == "1"
    )


def test_cross_group_total_budget_exceeds_one_slow_member_chunk() -> None:
    config = json.loads((ROOT / "registry/test_profiles.json").read_text(encoding="utf-8"))
    certification = config["certification"]
    command_members = [
        value
        for value in certification["cross_group_command"]
        if value.startswith("tests/")
    ]
    governance_chunk_timeout = config["sections"]["testing-governance"][
        "chunk_timeout_seconds"
    ]

    assert certification["cross_group_command"][:3] == ["python", "-B", "-m"]
    assert len(command_members) == 4
    assert certification["cross_group_timeout_seconds"] == 900
    assert certification["cross_group_timeout_seconds"] > governance_chunk_timeout


def test_sections_are_content_addressed_bounded_and_dependency_governed(tmp_path):
    learning = resolve_test_section(ROOT, "learning-promotion")
    assert learning["inputs"]
    assert len(learning["input_sha256"]) == 64
    assert (
        learning["timeout_seconds"]
        < resolve_test_profile(ROOT, "full")["timeout_seconds"]
    )
    receipt = section_receipt(
        learning, {"valid": True, "exit_code": 0, "timed_out": False, "duration_seconds": 1.2}
    )
    assert receipt["passed"] and len(receipt["receipt_sha256"]) == 64
    assert receipt["cwd"] == "."
    placement = resolve_test_section(ROOT, "execution-placement")
    assert placement["dependencies"] == ["learning-promotion"]


def test_stale_sections_are_dependency_topological() -> None:
    status = {
        "sections": [
            {"section": "execution-placement", "dependencies": ["learning-promotion"], "current": False},
            {"section": "dashboard-extension", "dependencies": [], "current": True},
            {"section": "learning-promotion", "dependencies": [], "current": False},
            {"section": "hardware-routing", "dependencies": [], "current": False},
        ]
    }
    order = stale_section_execution_order(status)
    assert order == ["hardware-routing", "learning-promotion", "execution-placement"]


@pytest.mark.parametrize(
    "sections, match",
    [
        ([{"section": "one", "dependencies": ["missing"], "current": False}], "missing dependencies"),
        (
            [
                {"section": "one", "dependencies": ["two"], "current": False},
                {"section": "two", "dependencies": ["one"], "current": False},
            ],
            "stale cycle",
        ),
    ],
)
def test_stale_section_order_rejects_incomplete_or_cyclic_topology(
    sections: list[dict[str, object]], match: str
) -> None:
    with pytest.raises(ValueError, match=match):
        stale_section_execution_order({"sections": sections})


def test_builder_and_trace_control_planes_have_exact_section_owners():
    dashboard = resolve_test_section(ROOT, "dashboard-extension")
    assert dashboard["command"][:3] == ["node", "--test", "--test-concurrency=1"]
    assert "extension/src/studioCatalog.js" in dashboard["inputs"]
    assert "extension/src/workflowTraceProjection.js" in dashboard["inputs"]
    assert "extension/scripts/deduplicate-legacy-css.js" in dashboard["inputs"]
    assert "extension/scripts/owned-native-input-client.js" in dashboard["inputs"]
    assert "extension/scripts/owned_windows_native_input.py" in dashboard["inputs"]
    assert "tests/owned-native-input-client.test.js" in dashboard["command"]
    assert "tests/ui-scaffold.test.js" in dashboard["command"]
    governed_dashboard_owners = [
        "tests/studio-catalog-agent-builder.test.js",
        "tests/workflow-trace-projection.test.js",
        "tests/ui-action-inventory.test.js",
        "tests/operational-walk-status.test.js",
        "tests/operational-fault-recovery-walk.test.js",
        "tests/contained-ui-action-walk.test.js",
    ]
    assert [
        command
        for command in dashboard["command"]
        if command in governed_dashboard_owners
    ] == governed_dashboard_owners

    testing = resolve_test_section(ROOT, "testing-governance")
    assert "extension/scripts/owned_windows_native_input.py" in testing["inputs"]
    assert "extension/tests/test_owned_windows_native_input.py" in testing["inputs"]
    assert "extension/tests/test_owned_windows_native_input.py" in testing["command"]

    studios = resolve_test_section(ROOT, "studio-memory-graph")
    assert "runtime/agent_builder.py" in studios["inputs"]
    assert "runtime/studio_terminal_observer.py" in studios["inputs"]
    assert "tests/test_agent_builder.py" in studios["inputs"]
    assert "tests/test_agent_builder.py" in studios["command"]

    governance = resolve_test_section(ROOT, "testing-governance")
    reconciliation_test = "tests/test_reconcile_unverified_operational_controls.py"
    assert reconciliation_test in governance["inputs"]
    assert governance["command"].count(reconciliation_test) == 1
    assert "runtime/repository_scope.py" in governance["inputs"]
    assert "scripts/audit_source_archive.py" in governance["inputs"]
    assert "scripts/clean_source_export.py" in governance["inputs"]
    for boundary_test in (
        "tests/test_repository_scope.py",
        "tests/test_effect_surface.py",
        "tests/test_clean_source_export.py",
    ):
        assert boundary_test in governance["inputs"]
        assert governance["command"].count(boundary_test) == 1
    assert "scripts/cleanup_python_caches.py" in governance["inputs"]
    assert "tests/test_cache_quarantine.py" in governance["inputs"]
    assert governance["command"].count("tests/test_cache_quarantine.py") == 1


def test_repository_scope_change_stales_testing_governance_identity(tmp_path):
    config = {
        "sections": {
            "testing-governance": {
                "source_patterns": [
                    "runtime/repository_scope.py",
                    "scripts/cleanup_python_caches.py",
                    "tests/test_repository_scope.py",
                    "tests/test_effect_surface.py",
                    "tests/test_clean_source_export.py",
                    "tests/test_cache_quarantine.py",
                ],
                "command": ["python", "-m", "pytest", "tests/test_repository_scope.py"],
                "timeout_seconds": 30,
            }
        }
    }
    (tmp_path / "registry").mkdir()
    (tmp_path / "runtime").mkdir()
    (tmp_path / "scripts").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "registry/test_profiles.json").write_text(
        json.dumps(config), encoding="utf-8"
    )
    for relative in config["sections"]["testing-governance"]["source_patterns"]:
        (tmp_path / relative).write_text(f"# {relative}\n", encoding="utf-8")

    predecessor = resolve_test_section(tmp_path, "testing-governance")
    (tmp_path / "runtime/repository_scope.py").write_text(
        "# changed boundary\n", encoding="utf-8"
    )
    current = resolve_test_section(tmp_path, "testing-governance")

    assert predecessor["input_sha256"] != current["input_sha256"]
    cleanup = tmp_path / "scripts/cleanup_python_caches.py"
    cleanup.write_text("# changed cleanup boundary\n", encoding="utf-8")
    cleanup_current = resolve_test_section(tmp_path, "testing-governance")
    assert cleanup_current["input_sha256"] not in {
        predecessor["input_sha256"],
        current["input_sha256"],
    }


def test_studio_section_is_bounded_into_independently_addressed_chunks():
    studios = resolve_test_section(ROOT, "studio-memory-graph")
    chunks = studios["chunks"]
    members = [
        value for value in studios["command"] if value.startswith("tests/")
    ]
    # Several Studio members launch supervised child Python processes. Keep the
    # governed section serial so Windows process/resource contention cannot turn
    # a passing member into an output-less worker exit.
    assert studios["max_parallel_chunks"] == 1
    assert len(chunks) == (len(members) + 1) // 2
    assert all(1 <= chunk["member_count"] <= 2 for chunk in chunks)
    # The workflow/skill and workspace/dashboard pairs include real subprocess
    # boundaries and measured above 300 seconds on a loaded Windows host. Each
    # chunk remains bounded, but the bound must cover its owned behavior rather
    # than truncate a still-progressing test process.
    assert all(chunk["timeout_seconds"] == 900 for chunk in chunks)
    assert len({chunk["input_sha256"] for chunk in chunks}) == len(chunks)
    assert [member for chunk in chunks for member in chunk["members"]] == members
    first_inputs = set(chunks[0]["inputs"])
    second_inputs = set(chunks[1]["inputs"])
    assert "tests/test_agent_builder.py" in first_inputs
    assert "tests/test_agent_builder.py" not in second_inputs
    assert "runtime/studio_api.py" in first_inputs & second_inputs


def test_large_sections_are_serially_partitioned_with_exact_bounded_membership():
    expected = {
        "dashboard-extension": {
            "chunk_size": 1,
            "chunk_timeout": 600,
            "section_timeout": 3600,
        },
        "testing-governance": {
            "chunk_size": 8,
            "chunk_timeout": 850,
            "section_timeout": 6300,
        },
        "runtime-domain-contracts": {
            "chunk_size": 8,
            "chunk_timeout": 300,
            # Raised from 900 to 1800 (PX-OS-1067): worst observed section duration was 881 s
            # against a 900 s budget, leaving 19 s of headroom before a false timeout.
            "section_timeout": 1800,
        },
    }
    for name, limits in expected.items():
        section = resolve_test_section(ROOT, name)
        cwd = Path(section["cwd"])
        members = [
            value
            for value in section["command"]
            if not value.startswith("-") and (cwd / value).is_file()
        ]
        chunks = section["chunks"]

        assert members, "governed sections must have native test members"
        assert len(members) == len(set(members)), "native test members must be unique"
        if name == "testing-governance":
            assert members.count("tests/test_test_evidence_inputs.py") == 1
        assert section["max_parallel_chunks"] == 1
        assert section["timeout_seconds"] == limits["section_timeout"]
        expected_chunk_count = (
            len(members) + limits["chunk_size"] - 1
        ) // limits["chunk_size"]
        assert len(chunks) == expected_chunk_count
        assert [member for chunk in chunks for member in chunk["members"]] == members
        assert all(
            chunk["member_count"] == len(chunk["members"])
            and 1 <= chunk["member_count"] <= limits["chunk_size"]
            for chunk in chunks
        )
        assert all(
            chunk["member_count"] == limits["chunk_size"] for chunk in chunks[:-1]
        )
        assert all(
            chunk["timeout_seconds"] == limits["chunk_timeout"] for chunk in chunks
        )
        assert len({chunk["input_sha256"] for chunk in chunks}) == len(chunks)

    dashboard_source = (ROOT / "extension/tests/dashboard-e2e.test.js").read_text(
        encoding="utf-8"
    )
    dashboard_internal_timeouts = {
        int(value) for value in re.findall(r"\{ timeout: (\d+) \}", dashboard_source)
    }
    assert dashboard_internal_timeouts == {120_000, 180_000, 300_000}
    assert max(dashboard_internal_timeouts) < expected["dashboard-extension"][
        "chunk_timeout"
    ] * 1000
    studio_source = (ROOT / "extension/tests/studio-bootstrap.test.js").read_text(
        encoding="utf-8"
    )
    assert studio_source.count("{ timeout: 300000 }") == 2


def test_section_identity_includes_its_executable_registry_definition(tmp_path):
    source = tmp_path / "tests/test_owner.py"
    source.parent.mkdir(parents=True)
    source.write_text("def test_owner():\n    assert True\n", encoding="utf-8")
    second_source = tmp_path / "tests/test_owner_second.py"
    second_source.write_text(
        "def test_owner_second():\n    assert True\n", encoding="utf-8"
    )
    registry = tmp_path / "registry/test_profiles.json"
    registry.parent.mkdir()
    config = {
        "sections": {
            "owner": {
                "source_patterns": ["tests/test_owner*.py"],
                "command": [
                    "python",
                    "-m",
                    "pytest",
                    "tests/test_owner.py",
                    "tests/test_owner_second.py",
                ],
                "chunk_size": 1,
                "max_parallel_chunks": 1,
                "chunk_timeout_seconds": 30,
                "timeout_seconds": 60,
            }
        }
    }
    registry.write_text(json.dumps(config), encoding="utf-8")
    predecessor = resolve_test_section(tmp_path, "owner")

    config["sections"]["owner"]["chunk_timeout_seconds"] = 45
    registry.write_text(json.dumps(config), encoding="utf-8")
    current = resolve_test_section(tmp_path, "owner")

    assert "registry/test_profiles.json" in current["inputs"]
    assert predecessor["input_sha256"] != current["input_sha256"]
    assert predecessor["chunks"][0]["input_sha256"] != current["chunks"][0][
        "input_sha256"
    ]


def test_section_chunk_receipt_is_atomic_bounded_and_content_addressed(tmp_path):
    section = {
        "section": "studio-memory-graph",
    }
    chunk = {
        "chunk_id": "chunk-03",
        "input_sha256": "a" * 64,
        "member_count": 2,
        "members": ["tests/test_a.py", "tests/test_b.py"],
    }
    receipt = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 0,
            "timed_out": False,
            "duration_seconds": 0.25,
            "stdout": "2 passed\n",
            "stderr": "",
        },
    )
    target = write_section_chunk_receipt(tmp_path, receipt)
    assert target == section_chunk_receipt_path(
        tmp_path, "studio-memory-graph", "chunk-03"
    )
    assert read_section_chunk_receipt(
        tmp_path, "studio-memory-graph", "chunk-03"
    ) == receipt
    assert receipt["passed"] is True
    assert receipt["members"] == ["tests/test_a.py", "tests/test_b.py"]
    assert receipt["output_evidence"]["stdout_bytes"] == len("2 passed\n")
    assert receipt["output_evidence"]["failure_nodes"] == []
    assert len(receipt["receipt_sha256"]) == 64
    assert not list(target.parent.glob("*.tmp"))

    failed = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 1,
            "timed_out": False,
            "duration_seconds": 0.3,
            "stdout": "FAILED tests/test_b.py::test_case - AssertionError: secret\n",
            "stderr": "private diagnostic",
        },
    )
    assert failed["output_evidence"]["failure_nodes"] == [
        "tests/test_b.py::test_case"
    ]
    assert "secret" not in json.dumps(failed)
    assert "private diagnostic" not in json.dumps(failed)

    node_failed = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 1,
            "timed_out": False,
            "duration_seconds": 0.2,
            "stdout": "✖ request-bound navigation settles exactly (12.34ms)\n",
            "stderr": "",
        },
    )
    assert node_failed["output_evidence"]["failure_nodes"] == [
        "node:details-redacted"
    ]

    node_summary = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 1,
            "timed_out": False,
            "duration_seconds": 0.2,
            "stdout": "✖ failing tests:\n",
            "stderr": "",
        },
    )
    assert node_summary["output_evidence"]["failure_nodes"] == [
        "unattributed-process-exit:1"
    ]

    tap_failed = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 1,
            "timed_out": False,
            "duration_seconds": 0.2,
            "stdout": "not ok 7 - exact modal continuity\n",
            "stderr": "",
        },
    )
    assert tap_failed["output_evidence"]["failure_nodes"] == [
        "tap:details-redacted"
    ]

    unattributed = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": True,
            "exit_code": 2,
            "timed_out": False,
            "duration_seconds": 0.2,
            "stdout": "",
            "stderr": "process loader failed",
        },
    )
    assert unattributed["output_evidence"]["failure_nodes"] == [
        "unattributed-process-exit:2"
    ]

    supervised = section_chunk_receipt(
        section,
        chunk,
        {
            "valid": False,
            "exit_code": 3221225786,
            "timed_out": False,
            "duration_seconds": 30.0,
            "stdout": "",
            "stderr": "",
            "supervision_status": "disk_budget_exceeded",
        },
    )
    assert supervised["output_evidence"]["failure_nodes"] == [
        "supervision:disk_budget_exceeded"
    ]

    unsafe_body = {
        key: value for key, value in receipt.items() if key != "receipt_sha256"
    }
    unsafe_body["output_evidence"] = {
        **unsafe_body["output_evidence"],
        "stdout": "secret raw output",
    }
    unsafe = {
        **unsafe_body,
        "receipt_sha256": hashlib.sha256(
            json.dumps(
                unsafe_body, sort_keys=True, separators=(",", ":")
            ).encode()
        ).hexdigest(),
    }
    target.write_text(json.dumps(unsafe), encoding="utf-8")
    assert read_section_chunk_receipt(
        tmp_path, "studio-memory-graph", "chunk-03"
    ) == {}

    target.write_text(
        json.dumps({**receipt, "passed": False}), encoding="utf-8"
    )
    assert read_section_chunk_receipt(
        tmp_path, "studio-memory-graph", "chunk-03"
    ) == {}


def test_trailing_recursive_section_pattern_includes_nested_files(tmp_path):
    nested = tmp_path / "extension" / "media" / "nested" / "view.js"
    nested.parent.mkdir(parents=True)
    nested.write_text("export const ready = true;\n", encoding="utf-8")
    assert _section_files(tmp_path, ["extension/media/**"]) == [
        "extension/media/nested/view.js"
    ]


def test_section_status_refuses_missing_or_stale_receipts(monkeypatch):
    from runtime import verification_status

    original = verification_status.resolve_test_section

    def stale(root, name, *, capture=None):
        value = original(root, name, capture=capture)
        return {**value, "input_sha256": "0" * 64}

    monkeypatch.setattr(verification_status, "resolve_test_section", stale)
    status = section_status(ROOT)
    assert not status["valid"]
    assert set(status["required_sections"]) == {
        "testing-governance",
        "dashboard-extension",
        "studio-memory-graph",
        "learning-promotion",
        "execution-placement",
        "hardware-routing",
        "runtime-domain-contracts",
        "source-authority",
        "revision-lifecycle",
        # Added by the resumed repair source as mandatory sections. They are
        # genuinely required (secure publisher, native runtime integration, real
        # Windows Job operating proof, host containment), so the governed set grows.
        "secure-persistence",
        "native-runtime-integration",
        "native-job-operating",
        "host-containment",
        "event-integrity",
        "ui-event-integrity",
        "agent-task-lifecycle",
        "billing-budget",
        "provider-settlement-contract",
        "billing-settlement",
        "release-lifecycle",
        "source-inventory",
        "provider-stream-custody",
        "native-provider-protocol",
        "context-provenance",
        "remote-profile-catalog",
        "agent-gateway-integration",
        "agent-tool-authority",
        "model-group-execution",
        "billing-accounting",
    }


def test_certification_groups_are_exhaustive_exclusive_and_bounded():
    groups = resolve_test_groups(ROOT)
    members = [member for group in groups for member in group["members"]]
    discovered = sorted(
        path.relative_to(ROOT).as_posix() for path in (ROOT / "tests").glob("test_*.py")
    )
    assert sorted(members) == discovered
    assert len(members) == len(set(members))
    assert sum(group["parallel_safe"] for group in groups) == 0
    assert all(group["inputs"] and len(group["input_sha256"]) == 64 for group in groups)
    names = [group["group"] for group in groups]
    core_groups = [
        group for group in groups if group["group"].startswith("core-")
    ]
    assert all(group["parallel_safe"] is False for group in core_groups)
    assert names.index("derived-integrity") > names.index("structural-adversarial")
    derived = next(group for group in groups if group["group"] == "derived-integrity")
    assert "tests/test_completion_status.py" in derived["members"]
    assert derived["disk_work_units"] == 6
    assert derived["disk_consumption_limit_bytes"] == 48 * 1024**3
    exact = next(group for group in groups if group["group"] == "exact-installed")
    assert exact["disk_work_units"] == 1
    assert exact["disk_consumption_limit_bytes"] == 8 * 1024**3
    assert "tests/test_installed_wheel_e2e.py" in exact["members"]
    assert "registry/python_surface_ownership.json" in exact["inputs"]
    assert "registry/artifact_reachability.json" in exact["inputs"]
    structural = next(
        group for group in groups if group["group"] == "structural-adversarial"
    )
    assert structural["scan_inventory_current"] is True
    assert not any(
        path.startswith((".tmp/", ".px/preserved-extension-installations/"))
        for path in structural["scan_inputs"]
    )
    assert ".tmp_query_controls.js" not in structural["scan_inputs"]
    assert ".tmp_surface_controls.js" not in structural["scan_inputs"]
    assert (
        ".px/skills/audit-incomplete-implementations/scripts/audit_incomplete.py"
        in structural["inputs"]
    )
    assert "registry/incomplete_finding_reviews.json" in structural["inputs"]
    receipt = group_receipt(
        {**exact, "valid": True},
        {
            "valid": True,
            "exit_code": 0,
            "timed_out": False,
            "duration_seconds": 1.0,
            "stdout": f"{len(exact['members'])} passed\n",
            "stderr": "",
        },
    )
    assert receipt["passed"] and len(receipt["receipt_sha256"]) == 64
    assert receipt["output_evidence"]["stdout_bytes"] == len(
        f"{len(exact['members'])} passed\n"
    )
    assert receipt["output_evidence"]["failure_nodes"] == []

    failed = group_receipt(
        exact,
        {
            "exit_code": 1,
            "timed_out": False,
            "duration_seconds": 1.0,
            "stdout": "FAILED tests/test_example.py::test_case - AssertionError: secret\n",
            "stderr": "private diagnostic",
        },
    )
    assert failed["output_evidence"]["failure_nodes"] == [
        "tests/test_example.py::test_case"
    ]
    assert "secret" not in json.dumps(failed)
    assert "private diagnostic" not in json.dumps(failed)


def test_structural_group_identity_rejects_new_scannable_file(tmp_path):
    root = tmp_path / "project"
    (root / "tests").mkdir(parents=True)
    (root / "runtime").mkdir()
    (root / "registry").mkdir()
    (root / "tests/test_structural_integrity.py").write_text(
        "def test_ok():\n    assert True\n", encoding="utf-8"
    )
    (root / "registry/test_profiles.json").write_text(
        json.dumps(
            {
                "environment": {},
                "certification": {"required_groups": ["structural-adversarial"]},
                "groups": {
                    "structural-adversarial": {
                        "include_patterns": ["tests/test_*.py"],
                        "input_patterns": [],
                        "parallel_safe": False,
                        "timeout_seconds": 30,
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    index = build_test_group_index(root)
    (root / "registry/test_group_index.json").write_text(
        json.dumps(index), encoding="utf-8"
    )
    assert resolve_test_groups(root)[0]["index_current"] is True
    lock = root / ".agentic_engineering_os_px/test-evidence/.test-orchestration.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text("first owner\n", encoding="utf-8")
    assert resolve_test_groups(root)[0]["index_current"] is True
    lock.write_text("second owner with changed metadata\n", encoding="utf-8")
    assert resolve_test_groups(root)[0]["index_current"] is True
    (root / "runtime/new_surface.py").write_text("VALUE = 1\n", encoding="utf-8")
    assert "runtime/new_surface.py" in _structural_scan_files(root)
    changed = resolve_test_groups(root)[0]
    assert changed["scan_inventory_current"] is False
    assert changed["index_current"] is False


def test_group_status_is_receipt_driven_and_covers_every_test_file():
    status = group_status(ROOT)
    assert status["member_count"] == len(tuple((ROOT / "tests").glob("test_*.py")))
    assert set(status["required_groups"]) == {
        "core-a-f",
        "core-g-m",
        "core-n-s",
        "core-t-z",
        "process-recovery",
        "exact-installed",
        "release-build",
        "release-audit",
        "derived-integrity",
        "structural-adversarial",
    }


def _write_repair_campaign(root: Path, **changes: object) -> None:
    value = {
        "schema_version": "px.repair-campaign/1.0",
        "campaign_id": "test-campaign",
        "phase": "repair",
        "intake_open": True,
        "unresolved": ["studio-operability"],
    }
    value.update(changes)
    path = root / "registry/repair_campaign.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def test_processing_order_allows_focused_work_but_blocks_expensive_closure(tmp_path):
    _write_repair_campaign(tmp_path)
    assert require_processing_stage(tmp_path, "focused_test")["stage_allowed"] is True
    assert require_processing_stage(tmp_path, "governed_section")["stage_allowed"] is True
    for stage in ("revision_reconciliation", "full_profile", "validate", "package", "certify"):
        with pytest.raises(ProcessingOrderBlocked, match=stage):
            require_processing_stage(tmp_path, stage)


def _write_managed_repair_campaign(root: Path, **changes: object) -> Path:
    marker = root / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(json.dumps({"project_id": "prj_lifecycle"}) + "\n", encoding="utf-8")
    path = root / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    value = {
        "schema_version": "px.repair-campaign/1.0",
        "campaign_id": "lifecycle-campaign",
        "phase": "repair",
        "intake_open": True,
        "unresolved": [],
    }
    value.update(changes)
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")
    return path


def _admit_campaign_write(monkeypatch, root: Path) -> str:
    event_id = "gap-event:test:admitted"
    campaign_scope = (root / ".agentic_engineering_os_px/processing-order/repair-campaign.json").resolve().as_posix()
    scope = [
        "C:/Users/Ben/Documents/bootstrap_project/Pacify-X/runtime/test_profiles.py",
        "C:/Users/Ben/Documents/bootstrap_project/Pacify-X/tests/test_test_profiles.py",
        "C:/Users/Ben/Documents/bootstrap_project/Pacify-X/tests/test_cli_commands.py",
        campaign_scope,
        "C:/Users/Ben/Downloads/validations/validations/_report/**",
    ]
    snapshot = {
        "work_checkpoints": [{"event_id": "checkpoint:test", "active_gap_id": "PX-TEST"}],
        "work_admissions": [{
            "event_id": event_id,
            "sequence": 2,
            "gap_id": "PX-TEST",
            "session_id": "test-session",
            "expires_utc": "2099-01-01T00:00:00Z",
            "effect_scopes": [{"effect": "write", "scope": scope}],
        }],
        "work_session_closures": [],
    }
    monkeypatch.setattr("runtime.operational_gap_ledger.read_snapshot", lambda _root: snapshot)
    return event_id


def test_campaign_mutation_rejects_forged_admission_before_writing(tmp_path, monkeypatch):
    from runtime.test_profiles import PROJECT_REPAIR_CAMPAIGN_PATH

    path = _write_managed_repair_campaign(
        tmp_path, phase="intake", intake_open=True, unresolved=["finding-a"]
    )
    before = path.read_bytes()
    monkeypatch.setattr(
        "runtime.operational_gap_ledger.read_snapshot",
        lambda _root: {
            "work_checkpoints": [{"event_id": "checkpoint:test", "active_gap_id": "PX-TEST"}],
            "work_admissions": [],
            "work_session_closures": [],
        },
    )
    with pytest.raises(ProcessingOrderBlocked, match="current exact-scope work admission"):
        begin_repair_phase(tmp_path, admission_event_id="gap-event:forged")
    assert path.read_bytes() == before
    assert PROJECT_REPAIR_CAMPAIGN_PATH.as_posix() in str(path).replace("\\", "/")


def test_close_repair_intake_requires_zero_denominator_and_records_user_authority(tmp_path, monkeypatch):
    _write_managed_repair_campaign(tmp_path, unresolved=["remaining"])
    with pytest.raises(ProcessingOrderBlocked, match="zero unresolved"):
        close_repair_intake(
            tmp_path, admission_event_id="gap-event:test:1", closure_authority="user directive"
        )
    _write_managed_repair_campaign(tmp_path)
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    result = close_repair_intake(
        tmp_path,
        admission_event_id=admission,
        closure_authority="user:2026-09-26:complete the remaining work",
    )
    assert result["phase"] == "operational_verification"
    assert result["intake_open"] is False
    assert result["unresolved"] == []
    state = json.loads(
        (tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json").read_text()
    )
    assert state["phase_history"][-1]["admission_event_id"] == admission
    assert state["intake_closure_authority"].startswith("user:")


def test_pre_freeze_reopen_binds_new_findings_and_rejects_post_freeze(tmp_path, monkeypatch):
    path = _write_managed_repair_campaign(
        tmp_path, phase="operational_verification", intake_open=False
    )
    previous_digest = hashlib.sha256(path.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    result = reopen_pre_freeze_repair_campaign(
        tmp_path,
        finding_ids=["version-drift", "freeze-proof"],
        admission_event_id=admission,
    )
    assert result["phase"] == "intake"
    assert result["intake_open"] is True
    assert result["unresolved"] == ["version-drift", "freeze-proof"]
    history = json.loads(path.read_text())["reopen_history"][-1]
    assert history["prior_state_sha256"] == previous_digest
    assert history["admission_event_id"] == admission
    with pytest.raises(ProcessingOrderBlocked, match="operational verification"):
        reopen_pre_freeze_repair_campaign(
            tmp_path, finding_ids=["duplicate"], admission_event_id="gap-event:ledger:000005"
        )
    _write_managed_repair_campaign(tmp_path, phase="repair_frozen", intake_open=False)
    with pytest.raises(ProcessingOrderBlocked, match="operational verification"):
        reopen_pre_freeze_repair_campaign(
            tmp_path, finding_ids=["too-late"], admission_event_id="gap-event:ledger:000006"
        )


def test_register_repair_findings_extends_open_denominator_with_custody(tmp_path, monkeypatch):
    path = _write_managed_repair_campaign(tmp_path, unresolved=["existing"])
    prior = hashlib.sha256(path.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    result = register_repair_findings(
        tmp_path, finding_ids=["new-security-finding"],
        admission_event_id=admission,
    )
    assert result["unresolved"] == ["existing", "new-security-finding"]
    record = json.loads(path.read_text())["finding_history"][-1]
    assert record["registered"] == ["new-security-finding"]
    assert record["prior_state_sha256"] == prior
    with pytest.raises(ProcessingOrderBlocked, match="duplicate unresolved"):
        register_repair_findings(
            tmp_path, finding_ids=["existing"], admission_event_id="gap-event:ledger:000008"
        )
    _write_managed_repair_campaign(tmp_path, phase="repair_frozen", intake_open=False)
    with pytest.raises(ProcessingOrderBlocked, match="open repair intake"):
        register_repair_findings(
            tmp_path, finding_ids=["too-late"], admission_event_id="gap-event:ledger:000009"
        )


def test_repair_freeze_requires_passing_campaign_bound_operational_receipt(tmp_path, monkeypatch):
    path = _write_managed_repair_campaign(
        tmp_path, phase="operational_verification", intake_open=False
    )
    proof = tmp_path / "evidence/operational-verification.json"
    proof.parent.mkdir(parents=True)
    artifact = proof.parent / "host-walk.json"
    artifact.write_text('{"execution_valid":true,"exit_code":0}\n')
    artifact_digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    campaign_digest = hashlib.sha256(path.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    proof.write_text(json.dumps({
        "schema_version": "px.operational-verification/1.0",
        "valid": True,
        "campaign_id": "lifecycle-campaign",
        "campaign_state_sha256": campaign_digest,
        "unresolved_count": 0,
        "checks": [{"name": "host-walk", "passed": False}],
    }) + "\n")
    with pytest.raises(ProcessingOrderBlocked, match="artifact evidence"):
        freeze_repair_campaign(
            tmp_path, admission_event_id="gap-event:test:3",
            evidence_path="evidence/operational-verification.json",
        )
    proof.write_text(json.dumps({
        "schema_version": "px.operational-verification/1.0",
        "valid": True,
        "campaign_id": "lifecycle-campaign",
        "campaign_state_sha256": campaign_digest,
        "unresolved_count": 0,
        "checks": [{
            "name": "host-walk", "passed": True, "exit_code": 0,
            "artifact": "evidence/host-walk.json", "artifact_sha256": artifact_digest,
        }],
    }) + "\n")
    result = freeze_repair_campaign(
        tmp_path, admission_event_id=admission,
        evidence_path="evidence/operational-verification.json",
    )
    assert result["phase"] == "repair_frozen"
    state = json.loads(path.read_text())
    assert state["freeze"]["evidence_sha256"] == hashlib.sha256(proof.read_bytes()).hexdigest()
    assert state["phase_history"][-1]["to"] == "repair_frozen"


def test_repair_freeze_rejects_self_asserted_or_tampered_evidence(tmp_path):
    path = _write_managed_repair_campaign(
        tmp_path, phase="operational_verification", intake_open=False
    )
    proof = tmp_path / "evidence/operational-verification.json"
    proof.parent.mkdir(parents=True)
    artifact = proof.parent / "host-walk.json"
    artifact.write_text('{"execution_valid":true,"exit_code":0}\n')
    receipt = {
        "schema_version": "px.operational-verification/1.0",
        "valid": True,
        "campaign_id": "lifecycle-campaign",
        "campaign_state_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "unresolved_count": 0,
        "checks": [{
            "name": "host-walk", "passed": True, "exit_code": 0,
            "artifact": "evidence/host-walk.json",
            "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        }],
    }
    bare = dict(receipt, checks=[{"name": "host-walk", "passed": True}])
    proof.write_text(json.dumps(bare))
    with pytest.raises(ProcessingOrderBlocked, match="artifact evidence"):
        freeze_repair_campaign(
            tmp_path, admission_event_id="gap-event:test:5",
            evidence_path="evidence/operational-verification.json",
        )
    proof.write_text(json.dumps(receipt))
    artifact.write_text('{"execution_valid":false,"exit_code":1}\n')
    with pytest.raises(ProcessingOrderBlocked, match="hash is stale"):
        freeze_repair_campaign(
            tmp_path, admission_event_id="gap-event:test:6",
            evidence_path="evidence/operational-verification.json",
        )
    artifact.write_text('{"execution_valid":true,"exit_code":0}\n')
    state = json.loads(path.read_text())
    state["intake_closed_at"] = "later"
    path.write_text(json.dumps(state))
    with pytest.raises(ProcessingOrderBlocked, match="stale"):
        freeze_repair_campaign(
            tmp_path, admission_event_id="gap-event:test:7",
            evidence_path="evidence/operational-verification.json",
        )


def test_processing_order_open_work_blocks_closure_even_with_advanced_phase(tmp_path):
    _write_repair_campaign(tmp_path, phase="validated")
    with pytest.raises(ProcessingOrderBlocked, match="intake_open=true"):
        require_processing_stage(tmp_path, "package")
    _write_repair_campaign(tmp_path, phase="validated", intake_open=False)
    with pytest.raises(ProcessingOrderBlocked, match="studio-operability"):
        require_processing_stage(tmp_path, "package")


def test_processing_order_advances_only_after_each_predecessor(tmp_path):
    _write_repair_campaign(tmp_path, phase="repair_frozen", intake_open=False, unresolved=[])
    assert require_processing_stage(tmp_path, "revision_reconciliation")["stage_allowed"] is True
    with pytest.raises(ProcessingOrderBlocked, match="full_profile"):
        require_processing_stage(tmp_path, "full_profile")
    _write_repair_campaign(tmp_path, phase="sections_current", intake_open=False, unresolved=[])
    assert require_processing_stage(tmp_path, "full_profile")["stage_allowed"] is True
    with pytest.raises(ProcessingOrderBlocked, match="validate"):
        require_processing_stage(tmp_path, "validate")


def test_processing_order_is_exact_and_cannot_replay_or_skip_stages():
    expected = {
        "intake": {"diagnose"},
        "repair": {"diagnose", "repair", "focused_test", "governed_section"},
        "operational_verification": {"operational_verification"},
        "repair_frozen": {"revision_reconciliation"},
        "revision_reconciled": {"governed_section"},
        "sections_current": {"full_profile"},
        "full_profile_passed": {"validate"},
        "validated": {"package"},
        "packaged": {"install"},
        "installed": {"installed_operational_test"},
        "installed_operational": {"certify"},
        "certified": set(),
    }
    stages = set().union(*expected.values())
    assert tuple(expected) == PROCESSING_PHASES
    for phase, allowed in expected.items():
        assert {
            stage
            for stage in stages
            if processing_stage_allowed(phase, False, [], stage)
        } == allowed


def test_processing_order_open_denominator_blocks_every_closure_stage():
    closure = {
        "revision_reconciliation",
        "full_profile",
        "validate",
        "package",
        "install",
        "installed_operational_test",
        "certify",
    }
    exact_phase = {
        "revision_reconciliation": "repair_frozen",
        "full_profile": "sections_current",
        "validate": "full_profile_passed",
        "package": "validated",
        "install": "packaged",
        "installed_operational_test": "installed",
        "certify": "installed_operational",
    }
    for stage in closure:
        phase = exact_phase[stage]
        assert not processing_stage_allowed(phase, True, [], stage)
        assert not processing_stage_allowed(phase, False, ["open"], stage)


def test_processing_order_absent_campaign_preserves_unmanaged_repository(tmp_path):
    status = repair_campaign_status(tmp_path)
    assert status["managed"] is False
    assert require_processing_stage(tmp_path, "certify")["managed"] is False


def test_reopen_invalid_repair_campaign_preserves_predecessor_and_findings(tmp_path, monkeypatch):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    initialize_project_repair_campaign(tmp_path)
    path = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state.update(phase="revision_reconciled", intake_open=False, unresolved=[])
    path.write_text(json.dumps(state) + "\n", encoding="utf-8")
    previous_digest = hashlib.sha256(path.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    monkeypatch.setattr(
        "runtime.release_campaign.release_campaign_status",
        lambda *args, **kwargs: {
            "state": "active", "apply_count": 1, "active_claim": None,
            "valid": False, "errors": ["source product digest changed after release identity apply"],
            "stages": {name: {"status": "pending"} for name in (
                "sections", "full_profile", "validate", "package", "install",
                "installed_operational", "certify",
            )},
        },
    )
    reopened = reopen_invalid_repair_campaign(
        tmp_path,
        finding_ids=["PX-OS-1067/archive-budget", "PX-OS-1067/skill-projection"],
        admission_event_id=admission,
    )
    assert reopened["phase"] == "intake"
    assert reopened["intake_open"] is True
    assert reopened["unresolved"] == ["PX-OS-1067/archive-budget", "PX-OS-1067/skill-projection"]
    history = json.loads(path.read_text(encoding="utf-8"))["reopen_history"]
    assert history[-1]["prior_state_sha256"] == previous_digest
    assert history[-1]["admission_event_id"] == admission


def test_reopen_invalid_repair_campaign_fails_closed_without_source_invalid_identity(tmp_path, monkeypatch):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    initialize_project_repair_campaign(tmp_path)
    path = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state.update(phase="revision_reconciled", intake_open=False, unresolved=[])
    path.write_text(json.dumps(state) + "\n", encoding="utf-8")
    monkeypatch.setattr("runtime.release_campaign.release_campaign_status", lambda *a, **k: {"state": "active", "apply_count": 1, "active_claim": None, "valid": True, "errors": [], "stages": {}})
    with pytest.raises(ProcessingOrderBlocked, match="source-invalid"):
        reopen_invalid_repair_campaign(tmp_path, finding_ids=["finding-1"], admission_event_id="gap-event:test")


def test_begin_repair_phase_preserves_open_intake_and_denominator(tmp_path, monkeypatch):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    path = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "schema_version": "px.repair-campaign/1.0",
        "campaign_id": "repair-demo",
        "phase": "intake",
        "intake_open": True,
        "unresolved": ["finding-a", "finding-b"],
    }) + "\n", encoding="utf-8")
    prior_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    status = begin_repair_phase(tmp_path, admission_event_id=admission)
    assert status["phase"] == "repair"
    assert status["intake_open"] is True
    assert status["unresolved"] == ["finding-a", "finding-b"]
    history = json.loads(path.read_text(encoding="utf-8"))["phase_history"]
    assert history[-1]["prior_state_sha256"] == prior_hash
    assert history[-1]["admission_event_id"] == admission


def test_begin_repair_phase_fails_closed_without_open_denominator(tmp_path):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    path = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "schema_version": "px.repair-campaign/1.0",
        "campaign_id": "repair-demo",
        "phase": "intake",
        "intake_open": False,
        "unresolved": [],
    }) + "\n", encoding="utf-8")
    with pytest.raises(ProcessingOrderBlocked, match="open intake"):
        begin_repair_phase(tmp_path, admission_event_id="gap-event:ledger:000001")


def test_resolve_repair_findings_retains_open_intake_and_evidence_history(tmp_path, monkeypatch):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    campaign = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    campaign.parent.mkdir(parents=True)
    campaign.write_text(json.dumps({
        "schema_version": "px.repair-campaign/1.0", "campaign_id": "repair-demo",
        "phase": "repair", "intake_open": True,
        "unresolved": ["fixed", "blocked"],
    }) + "\n", encoding="utf-8")
    previous_hash = hashlib.sha256(campaign.read_bytes()).hexdigest()
    admission = _admit_campaign_write(monkeypatch, tmp_path)
    status = resolve_repair_findings(
        tmp_path, evidence_by_finding={"fixed": "tests/test_fix.py::test_cause"},
        admission_event_id=admission,
    )
    assert status["phase"] == "repair"
    assert status["intake_open"] is True
    assert status["unresolved"] == ["blocked"]
    history = json.loads(campaign.read_text(encoding="utf-8"))["finding_history"][-1]
    assert history["prior_state_sha256"] == previous_hash
    assert history["resolved"] == [{"finding_id": "fixed", "evidence": "tests/test_fix.py::test_cause"}]


def test_resolve_repair_findings_rejects_missing_evidence_and_unknown_finding(tmp_path):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    campaign = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    campaign.parent.mkdir(parents=True)
    campaign.write_text(json.dumps({
        "schema_version": "px.repair-campaign/1.0", "campaign_id": "repair-demo",
        "phase": "repair", "intake_open": True, "unresolved": ["open"],
    }) + "\n", encoding="utf-8")
    with pytest.raises(ProcessingOrderBlocked, match="admission and evidence"):
        resolve_repair_findings(tmp_path, evidence_by_finding={"open": " "}, admission_event_id="gap-event:test")
    with pytest.raises(ProcessingOrderBlocked, match="currently unresolved"):
        resolve_repair_findings(tmp_path, evidence_by_finding={"other": "test evidence"}, admission_event_id="gap-event:test")


def test_managed_project_missing_campaign_fails_closed_and_initializer_is_idempotent(
    tmp_path,
):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(
        json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8"
    )
    with pytest.raises(ProcessingOrderBlocked, match="managed project is missing"):
        require_processing_stage(tmp_path, "focused_test")
    created = initialize_project_repair_campaign(tmp_path)
    assert created["initialized"] is True
    assert created["phase"] == "intake"
    assert created["intake_open"] is True
    assert created["unresolved"] == ["initial-operational-intake"]
    repeated = initialize_project_repair_campaign(tmp_path)
    assert repeated["initialized"] is False
    with pytest.raises(ProcessingOrderBlocked, match="certify requires"):
        require_processing_stage(tmp_path, "certify")


def test_managed_revision_reconciliation_requires_a_cleared_release_identity(
    tmp_path,
):
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True)
    marker.write_text(json.dumps({"project_id": "prj_demo"}) + "\n", encoding="utf-8")
    initialize_project_repair_campaign(tmp_path)
    campaign = tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    value = json.loads(campaign.read_text(encoding="utf-8"))
    value.update(phase="repair_frozen", intake_open=False, unresolved=[])
    campaign.write_text(json.dumps(value) + "\n", encoding="utf-8")
    with pytest.raises(ProcessingOrderBlocked, match="one-shot release identity"):
        require_processing_stage(tmp_path, "revision_reconciliation")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    assert require_processing_stage(tmp_path, "revision_reconciliation")[
        "stage_allowed"
    ] is True


def _release_repair_state(
    root: Path, phase: str, unresolved: list[str] | None = None
) -> None:
    path = root / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "schema_version": "px.repair-campaign/1.0",
                "campaign_id": "repair-1",
                "phase": phase,
                "intake_open": False,
                "unresolved": unresolved or [],
            }
        ),
        encoding="utf-8",
    )
    extension = root / "extension/package.json"
    extension.parent.mkdir(parents=True, exist_ok=True)
    extension.write_text('{"version":"1.2.3"}\n', encoding="utf-8")


@pytest.fixture
def release_classification(monkeypatch):
    value = {
        "valid": True,
        "product_valid": True,
        "errors": [],
        "product_digest": "1" * 64,
        "harness_digest": "2" * 64,
        "policy_sha256": "3" * 64,
        "product_records": [
            {"path": "runtime/a.py", "size": 1, "sha256": "4" * 64}
        ],
    }
    monkeypatch.setattr(
        "runtime.release_campaign.classify_tree", lambda _root: dict(value)
    )
    monkeypatch.setattr(
        "runtime.release_campaign.authoritative_version", lambda _root: "1.2.3"
    )
    return value


def test_release_identity_is_cleared_then_applied_exactly_once(
    tmp_path: Path, release_classification
) -> None:
    _release_repair_state(tmp_path, "repair")
    cleared = clear_release_identity(tmp_path, campaign_id="certification-1")
    assert cleared["state"] == "cleared"
    assert cleared["apply_count"] == 0
    assert cleared["identity"] is None
    _release_repair_state(tmp_path, "revision_reconciled")
    applied = apply_release_identity(tmp_path)
    assert applied["valid"] is True
    assert applied["state"] == "active"
    assert applied["apply_count"] == 1
    assert len(applied["identity"]["release_identity_sha256"]) == 64
    with pytest.raises(ReleaseCampaignBlocked, match="already applied"):
        apply_release_identity(tmp_path)
    _release_repair_state(tmp_path, "repair")
    with pytest.raises(ReleaseCampaignBlocked, match="cannot be cleared and reused"):
        clear_release_identity(tmp_path, campaign_id="certification-1")
    with pytest.raises(ReleaseCampaignBlocked, match="already owns"):
        clear_release_identity(tmp_path, campaign_id="certification-2")


def test_release_stage_claim_is_ordered_one_shot_and_failure_ends_campaign(
    tmp_path: Path, release_classification
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    _release_repair_state(tmp_path, "revision_reconciled")
    apply_release_identity(tmp_path)
    _release_repair_state(tmp_path, "sections_current")
    with pytest.raises(ReleaseCampaignBlocked, match="incomplete predecessor"):
        claim_release_stage(tmp_path, "full_profile")
    _release_repair_state(tmp_path, "revision_reconciled")
    sections = claim_release_stage(tmp_path, "sections")
    finish_release_stage(
        tmp_path, stage="sections", claim_id=sections["claim_id"], passed=True
    )
    _release_repair_state(tmp_path, "sections_current")
    full = claim_release_stage(tmp_path, "full_profile")
    with pytest.raises(ReleaseCampaignBlocked, match="not available"):
        claim_release_stage(tmp_path, "full_profile")
    failed = finish_release_stage(
        tmp_path, stage="full_profile", claim_id=full["claim_id"], passed=False
    )
    assert failed["state"] == "failed"
    with pytest.raises(ReleaseCampaignBlocked, match="not available"):
        claim_release_stage(tmp_path, "full_profile")


def test_terminal_failed_campaign_is_archived_before_one_cleared_successor(
    tmp_path: Path, release_classification
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-failed")
    _release_repair_state(tmp_path, "revision_reconciled")
    apply_release_identity(tmp_path)
    sections = claim_release_stage(tmp_path, "sections")
    failed = finish_release_stage(
        tmp_path, stage="sections", claim_id=sections["claim_id"], passed=False
    )
    assert failed["state"] == "failed"
    _release_repair_state(tmp_path, "repair_frozen")

    cleared = supersede_failed_release_campaign(
        tmp_path,
        campaign_id="certification-successor",
        reason="complete failed-stage denominator repaired",
    )

    assert cleared["state"] == "cleared"
    assert cleared["campaign_id"] == "certification-successor"
    assert cleared["apply_count"] == 0
    assert all(
        stage["status"] == "pending" for stage in cleared["stages"].values()
    )
    archive = tmp_path / cleared["superseded_archive"]
    retained = json.loads(archive.read_text(encoding="utf-8"))
    assert retained["campaign_state"]["campaign_id"] == "certification-failed"
    assert retained["campaign_state"]["apply_count"] == 1
    assert retained["campaign_state"]["stages"]["sections"]["status"] == "failed"
    with pytest.raises(ReleaseCampaignBlocked, match="only a terminal failed"):
        supersede_failed_release_campaign(
            tmp_path,
            campaign_id="certification-second-successor",
            reason="must not supersede a cleared successor",
        )


def test_chained_preidentity_successor_requires_exact_terminal_failure_marker(
    tmp_path: Path, release_classification
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-reconciled-empty")
    _release_repair_state(tmp_path, "repair_frozen")

    cleared = supersede_consumed_cleared_release_campaign(
        tmp_path,
        campaign_id="certification-preidentity-successor",
        reason="focused reconciliation denominator failed before identity apply",
    )

    assert cleared["state"] == "cleared"
    assert cleared["identity"] is None
    assert cleared["apply_count"] == 0
    assert cleared["pre_identity_reconciliation_successor"] is True
    archive = tmp_path / cleared["superseded_archive"]
    retained = json.loads(archive.read_text(encoding="utf-8"))
    assert retained["campaign_state"]["campaign_id"] == (
        "certification-reconciled-empty"
    )
    assert retained["campaign_state"]["identity"] is None
    with pytest.raises(ReleaseCampaignBlocked, match="terminal pre-identity marker"):
        supersede_consumed_cleared_release_campaign(
            tmp_path,
            campaign_id="certification-forbidden-second-successor",
            reason="must not chain pre-identity successors",
        )
    marked = mark_pre_identity_owner_failure(
        tmp_path,
        campaign_id="certification-preidentity-successor",
        owner="reconcile",
        error="ValueError: candidate source classification failed",
    )
    assert marked["changed"] is True
    second = supersede_consumed_cleared_release_campaign(
        tmp_path,
        campaign_id="certification-proven-second-successor",
        reason="preserve the terminal reconcile attempt before continuing",
    )
    assert second["state"] == "cleared"
    assert second["pre_identity_reconciliation_attempt"] == 2
    second_archive = json.loads(
        (tmp_path / second["superseded_archive"]).read_text(encoding="utf-8")
    )
    assert second_archive["campaign_state"]["pre_identity_failure"]["owner"] == (
        "reconcile"
    )


def test_claimed_package_stage_remains_admitted_for_its_exact_command(
    tmp_path: Path, release_classification
) -> None:
    marker = tmp_path / ".agentic_engineering_os_px/project-record.json"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text('{"project_id":"prj_demo"}\n', encoding="utf-8")
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    _release_repair_state(tmp_path, "revision_reconciled")
    apply_release_identity(tmp_path)
    for stage, phase in (
        ("sections", "revision_reconciled"),
        ("full_profile", "sections_current"),
        ("validate", "full_profile_passed"),
    ):
        _release_repair_state(tmp_path, phase)
        claimed = claim_release_stage(tmp_path, stage)
        finish_release_stage(
            tmp_path, stage=stage, claim_id=claimed["claim_id"], passed=True
        )
    _release_repair_state(tmp_path, "validated")
    assert require_processing_stage(tmp_path, "package")["stage_allowed"] is True
    package = claim_release_stage(tmp_path, "package")
    admitted = require_processing_stage(tmp_path, "package")
    assert admitted["stage_allowed"] is True
    status = release_campaign_status(tmp_path)
    assert status["active_claim"]["claim_id"] == package["claim_id"]
    with pytest.raises(ReleaseCampaignBlocked, match="not available"):
        claim_release_stage(tmp_path, "package")


def test_release_source_digest_change_blocks_the_next_stage(
    tmp_path: Path, release_classification, monkeypatch
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    _release_repair_state(tmp_path, "revision_reconciled")
    apply_release_identity(tmp_path)
    release_classification["product_digest"] = "9" * 64
    monkeypatch.setattr(
        "runtime.release_campaign.classify_tree",
        lambda _root: dict(release_classification),
    )
    status = release_campaign_status(tmp_path, verify_source=True)
    assert status["valid"] is False
    with pytest.raises(ReleaseCampaignBlocked, match="source changed"):
        claim_release_stage(tmp_path, "sections")


def test_release_source_digest_change_during_stage_permanently_fails_campaign(
    tmp_path: Path, release_classification, monkeypatch
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    _release_repair_state(tmp_path, "revision_reconciled")
    apply_release_identity(tmp_path)
    sections = claim_release_stage(tmp_path, "sections")
    release_classification["product_digest"] = "9" * 64
    monkeypatch.setattr(
        "runtime.release_campaign.classify_tree",
        lambda _root: dict(release_classification),
    )
    failed = finish_release_stage(
        tmp_path, stage="sections", claim_id=sections["claim_id"], passed=True
    )
    assert failed["state"] == "failed"
    assert failed["stages"]["sections"]["status"] == "failed"


def test_release_status_rejects_identity_from_another_repair_campaign(
    tmp_path: Path, release_classification
) -> None:
    _release_repair_state(tmp_path, "repair")
    clear_release_identity(tmp_path, campaign_id="certification-1")
    repair_path = (
        tmp_path / ".agentic_engineering_os_px/processing-order/repair-campaign.json"
    )
    repair = json.loads(repair_path.read_text(encoding="utf-8"))
    repair["campaign_id"] = "repair-2"
    repair_path.write_text(json.dumps(repair), encoding="utf-8")
    status = release_campaign_status(tmp_path)
    assert status["valid"] is False
    assert status["errors"] == [
        "release identity belongs to another repair campaign"
    ]
