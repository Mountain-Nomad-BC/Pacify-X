"""PX-OS-1067: `runtime/release_boundary.py` is a declared-output-target producer.

The module was reviewed as `read_only_classifier`, which is factually false: it calls
`shutil.copytree`. The call is present in HEAD, so the misclassification predates this
campaign.

These tests pin the corrected reason and, just as importantly, pin that correcting the
reason did **not** grant approval: the pinned sha256 is still stale, so the producer must
remain unresolved until an authorized reviewer refreshes it.
"""

from __future__ import annotations

import ast
import hashlib
from pathlib import Path

from runtime.mutating_producer_custody_reviewed import REVIEWED_PRODUCER_CUSTODY
from runtime.mutating_producer_registry import default_classification

ROOT = Path(__file__).resolve().parents[1]
PRODUCER = "runtime/release_boundary.py"


def test_reason_is_declared_output_target() -> None:
    entry = REVIEWED_PRODUCER_CUSTODY[PRODUCER]
    assert entry["reason"] == "declared_output_target"
    assert entry["classification"] == "exempt"


def test_module_really_does_write() -> None:
    """The old `read_only_classifier` reason was false; prove the write exists."""
    tree = ast.parse((ROOT / PRODUCER).read_text(encoding="utf-8-sig"))
    copytree_calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "copytree"
    ]
    assert copytree_calls, "expected a shutil.copytree call"


def test_destination_is_caller_supplied() -> None:
    """`declared_output_target` requires the destination to be a parameter, not derived."""
    tree = ast.parse((ROOT / PRODUCER).read_text(encoding="utf-8-sig"))
    function = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "copy_clean_product"
    )
    parameters = {arg.arg for arg in function.args.args}
    assert "destination" in parameters
    # The destination must never be reassigned inside the function.
    stores = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and node.id == "destination"
        and isinstance(node.ctx, (ast.Store, ast.Del))
    ]
    assert not stores, "destination must not be derived or reassigned"


def test_correcting_the_reason_did_not_grant_approval(monkeypatch) -> None:
    """A corrected reason with a stale pin cannot grant approval."""
    monkeypatch.setitem(REVIEWED_PRODUCER_CUSTODY, PRODUCER,
                        {**REVIEWED_PRODUCER_CUSTODY[PRODUCER], "sha256": "0" * 64})
    from runtime.mutating_producer_custody_reviewed import DECLARED_OUTPUT_TARGET_RECONCILED
    monkeypatch.setitem(DECLARED_OUTPUT_TARGET_RECONCILED, PRODUCER,
                        {**DECLARED_OUTPUT_TARGET_RECONCILED[PRODUCER], "sha256": "0" * 64})
    entry = REVIEWED_PRODUCER_CUSTODY[PRODUCER]
    current = hashlib.sha256((ROOT / PRODUCER).read_bytes()).hexdigest()
    assert entry["sha256"] != current, "negative fixture must have a stale pin"
    assert default_classification(ROOT, PRODUCER, ("filesystem_mutation",)) is None


def test_no_other_write_surface_exists() -> None:
    """`copytree` is the only write; nothing else was hidden by the old reason."""
    tree = ast.parse((ROOT / PRODUCER).read_text(encoding="utf-8-sig"))
    writes = {
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in {"write_text", "write_bytes", "mkdir", "unlink", "rmtree", "remove"}
    }
    assert writes == set(), f"unexpected additional write surface: {writes}"
