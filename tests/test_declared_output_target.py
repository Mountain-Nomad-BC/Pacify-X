

"""The declared_output_target predicate must not be satisfiable by assignment.

These tests are the policy's enforcement: assigning the classification cannot
legalise a producer whose writes are not caller-directed.
"""
import json
from pathlib import Path

import pytest

from runtime.declared_output_target import POLICY_ID, evaluate

ROOT = Path(__file__).resolve().parents[1]


def _verdict(source: str, sites=None) -> dict:
    if sites is None:
        # Mirror the discovery contract: the callee text is exactly what is written.
        sites = [
            {"line": n, "call": line.strip().split("(")[0].strip(),
             "effect": "filesystem_mutation", "destructive": False}
            for n, line in enumerate(source.splitlines(), start=1)
            if "write_text" in line
        ]
    return evaluate("probe.py", source=source, sites=sites)


def test_policy_contract_is_registered_and_states_the_predicate():
    policy = json.loads((ROOT / "policies/declared-output-target.json").read_text(encoding="utf-8"))
    index = json.loads((ROOT / "policies/policy_index.json").read_text(encoding="utf-8"))
    assert policy["id"] == "declared-output-target"
    assert policy["status"] == "active"
    assert policy["predicate"]["id"] == POLICY_ID
    conditions = {item["condition"] for item in policy["predicate"]["all_of"]}
    assert conditions == {
        "target_provenance", "authorization", "ownership",
        "containment", "mutation_coverage", "destructive_effects", "evidence",
    }
    assert "policies/artifact-preservation.json" in policy["non_overrides"]
    assert "policies/resource-lifecycle-retention.json" in policy["non_overrides"]
    assert any(item["body"] == "policies/declared-output-target.json"
               for item in index["policies"])


def test_caller_parameter_output_qualifies():
    source = (
        "from pathlib import Path\n"
        "def persist(packet, path: Path) -> None:\n"
        "    path.write_text(packet, encoding='utf-8')\n"
    )
    verdict = _verdict(source)
    assert verdict["verdict"] == "qualified"
    assert verdict["origins"] == ["caller_parameter:path"]
    assert verdict["authorization_boundary"]
    assert verdict["enforcement_mechanism"]


@pytest.mark.parametrize(
    ("call", "site_call"),
    [
        ("os.replace(source, destination)", "os.replace"),
        ("os.replace(src=source, dst=destination)", "os.replace"),
        ("shutil.move(source, destination)", "shutil.move"),
        ("shutil.move(src=source, dst=destination)", "shutil.move"),
    ],
)
def test_module_filesystem_calls_use_the_destination_argument(call, site_call):
    source = (
        "import os\n"
        "import shutil\n"
        "from pathlib import Path\n"
        "def publish(source: Path, destination: Path) -> None:\n"
        f"    {call}\n"
    )
    verdict = _verdict(source, sites=[
        {"line": 5, "call": site_call,
         "effect": "filesystem_mutation", "destructive": False},
    ])
    assert verdict["verdict"] == "qualified"
    assert verdict["origins"] == ["caller_parameter:destination"]
    assert verdict["evidence"]["targets"][0]["target"] == "destination"


def test_self_owned_module_path_does_not_qualify():
    """A producer that resolves its own durable location is not a caller output."""
    source = (
        "from pathlib import Path\n"
        "STATE = Path('registry/state.json')\n"
        "def persist(packet) -> None:\n"
        "    STATE.write_text(packet, encoding='utf-8')\n"
    )
    verdict = _verdict(source)
    assert verdict["verdict"] == "unresolved"
    assert verdict["conditions"]["target_provenance"] is False


def test_literal_destination_does_not_qualify():
    source = (
        "def persist(packet) -> None:\n"
        "    open('/var/tmp/report.json', 'w').write(packet)\n"
    )
    verdict = _verdict(source, sites=[{"line": 2, "call": "open",
                                       "effect": "filesystem_mutation", "destructive": False}])
    assert verdict["verdict"] == "unresolved"


def test_destructive_site_is_never_covered_even_when_outputs_qualify():
    """Deletion stays under reclamation/lifecycle ownership; the label cannot cover it."""
    source = (
        "from pathlib import Path\n"
        "def persist(packet, path: Path) -> None:\n"
        "    path.write_text(packet, encoding='utf-8')\n"
        "    path.unlink()\n"
    )
    sites = [
        {"line": 3, "call": "path.write_text", "effect": "filesystem_mutation", "destructive": False},
        {"line": 4, "call": "path.unlink", "effect": "filesystem_mutation", "destructive": True},
    ]
    verdict = _verdict(source, sites=sites)
    assert verdict["verdict"] == "unresolved"
    assert verdict["conditions"]["destructive_effects"] is False
    assert len(verdict["evidence"]["destructive_sites"]) == 1


def test_one_unresolved_target_refutes_the_whole_producer():
    """Per-write coverage: a single self-resolved write leaves the producer unresolved."""
    source = (
        "from pathlib import Path\n"
        "CACHE = Path('.cache/index.json')\n"
        "def persist(packet, path: Path) -> None:\n"
        "    path.write_text(packet, encoding='utf-8')\n"
        "    CACHE.write_text(packet, encoding='utf-8')\n"
    )
    sites = [
        {"line": 4, "call": "path.write_text", "effect": "filesystem_mutation", "destructive": False},
        {"line": 5, "call": "CACHE.write_text", "effect": "filesystem_mutation", "destructive": False},
    ]
    verdict = _verdict(source, sites=sites)
    assert verdict["verdict"] == "unresolved"
    assert verdict["unresolved_targets"]


def test_unknown_origin_helper_is_unresolved_not_assumed():
    """A target produced by an unknown helper must not be assumed caller-directed."""
    source = (
        "def persist(packet) -> None:\n"
        "    location = compute_location()\n"
        "    location.write_text(packet, encoding='utf-8')\n"
    )
    verdict = _verdict(source)
    assert verdict["verdict"] == "unresolved"
    assert verdict["unresolved_targets"][0]["reason"] == (
        "target_origin_not_callable_to_parameter_or_temp"
    )


def test_generated_temporary_region_qualifies_through_its_handle():
    source = (
        "import tempfile\n"
        "from pathlib import Path\n"
        "def render(packet) -> None:\n"
        "    with tempfile.TemporaryDirectory() as workspace:\n"
        "        target = Path(workspace) / 'image.json'\n"
        "        target.write_text(packet, encoding='utf-8')\n"
    )
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 6, "call": "target.write_text",
         "effect": "filesystem_mutation", "destructive": False},
    ])
    assert verdict["verdict"] == "qualified"
    assert any(origin.startswith("governed_temp_region") for origin in verdict["origins"])


def test_self_root_without_containment_guard_does_not_qualify():
    source = (
        "class Store:\n"
        "    def __init__(self, root):\n"
        "        self.root = root\n"
        "    def save(self, packet):\n"
        "        (self.root / 'state.json').write_text(packet, encoding='utf-8')\n"
    )
    verdict = _verdict(source)
    assert verdict["verdict"] == "unresolved"


def test_self_root_with_containment_guard_qualifies():
    source = (
        "def _inside(root, candidate):\n"
        "    return candidate.is_relative_to(root)\n"
        "class Store:\n"
        "    def __init__(self, root, allowed):\n"
        "        self.root = _inside(allowed, root)\n"
        "    def save(self, packet):\n"
        "        (self.root / 'state.json').write_text(packet, encoding='utf-8')\n"
    )
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 7, "call": "(self.root / 'state.json').write_text",
         "effect": "filesystem_mutation", "destructive": False},
    ], containment=["Store.__init__"])
    assert verdict["verdict"] == "qualified"
    assert verdict["origins"] == ["validated_self_root:root"]


def test_multiline_call_site_is_attributed_to_the_right_call():
    """A multi-line call is reported at its closing line by discovery.

    The inner `json.dump` starts earlier and ends at the same line; without a span
    match the outer `open(...)` site would be attributed to the inner call and its
    destination silently dropped from the evidence.
    """
    source = (
        "from pathlib import Path\n"
        "def save(packet, destination: Path) -> None:\n"
        "    destination.write_text(\n"
        "        packet,\n"
        "        encoding='utf-8',\n"
        "    )\n"
    )
    # Discovery reports the call at its closing line (6); it begins on line 3. The
    # site must still bind to that call rather than be dropped as unresolvable.
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 6, "call": "destination.write_text",
         "effect": "filesystem_mutation", "destructive": False},
    ])
    assert verdict["verdict"] == "qualified"
    assert verdict["origins"] == ["caller_parameter:destination"]
    assert not any(site["reason"] == "call_not_resolved"
                   for site in verdict["unresolved_targets"])


def test_file_creation_alone_is_not_a_durable_output():
    """`open(path, 'w')` creates a file; the mutation is the handle write.

    Opening a destination is not by itself proof of a durable write contract, so a
    producer whose only site is the open() does not qualify.
    """
    source = (
        "from pathlib import Path\n"
        "def save(packet, destination: Path) -> None:\n"
        "    with open(destination, 'w', encoding='utf-8') as stream:\n"
        "        stream.write(packet)\n"
    )
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 4, "call": "open", "effect": "filesystem_mutation", "destructive": False},
    ])
    assert verdict["verdict"] == "unresolved"
    assert verdict["unresolved_targets"][0]["reason"] == "call_not_resolved"


def test_alias_receiver_that_is_not_a_parameter_stays_unresolved():
    source = (
        "from pathlib import Path\n"
        "def save(packet) -> None:\n"
        "    destination = Path(packet)\n"
        "    destination.write_text('x', encoding='utf-8')\n"
    )
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 4, "call": "destination.write_text",
         "effect": "filesystem_mutation", "destructive": False},
    ])
    # `Path(packet)` builds a path from *content*, not from a caller-supplied
    # destination; the parameter is not a path argument.
    assert verdict["verdict"] == "unresolved"


def test_delegated_mutation_through_helper_is_not_assumed_output():
    source = (
        "def _write(target, payload):\n"
        "    target.write_text(payload, encoding='utf-8')\n"
        "def save(packet, destination):\n"
        "    _write(destination, packet)\n"
    )
    verdict = evaluate("probe.py", source=source, sites=[
        {"line": 2, "call": "target.write_text",
         "effect": "filesystem_mutation", "destructive": False},
    ])
    # The helper's own parameter is caller-directed only at the helper boundary;
    # nothing here proves the outer caller supplied a destination.
    assert verdict["verdict"] == "unresolved"


def test_cli_output_qualifies_only_without_a_default_destination():
    """`--out PATH` is caller-directed; `--out` with a default is not.

    A defaulted option means the program writes a location it chose itself when the
    flag is omitted, so it supplies no authorization evidence.
    """
    qualified = (
        "import argparse\n"
        "from pathlib import Path\n"
        "def main():\n"
        "    ap = argparse.ArgumentParser()\n"
        "    ap.add_argument('--out')\n"
        "    a = ap.parse_args()\n"
        "    Path(a.out).write_text('x', encoding='utf-8')\n"
    )
    verdict = evaluate("probe.py", source=qualified, sites=[
        {"line": 7, "call": "write_text", "effect": "filesystem_mutation", "destructive": False},
    ])
    assert verdict["verdict"] == "qualified"
    assert verdict["origins"] == ["caller_parameter:argparse_output:--out"]

    defaulted = qualified.replace("ap.add_argument('--out')",
                                  "ap.add_argument('--out', default='AGENTS.md')")
    refused = evaluate("probe.py", source=defaulted, sites=[
        {"line": 7, "call": "write_text", "effect": "filesystem_mutation", "destructive": False},
    ])
    assert refused["verdict"] == "unresolved"
    assert refused["unresolved_targets"]
