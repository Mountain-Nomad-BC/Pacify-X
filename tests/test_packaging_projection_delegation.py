"""PX-OS-1067 — the packaging-projection recognizer must resolve only real delegation.

Ceiling file for the `.px/skills` producers. Every case here is built so that exactly one fact
is wrong, and the recognizer must then decline. A recognizer that accepted any of these would
be a rubber stamp: it would convert "this file lives under .px/skills" into a classification
without establishing who publishes the bytes.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from runtime.mutating_producer_registry import _packaging_projection_verdict

START = "# BEGIN GENERATED OPERATIONAL SKILL DATA FILES"
END = "# END GENERATED OPERATIONAL SKILL DATA FILES"
RENDERER = "scripts/migration/sync_skill_packaging.py"
SKILL = ".px/skills/demo-skill/scripts/tool.py"

CLEAN = '''"""Demo skill script."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys_path_root = ROOT


def main() -> int:
    (ROOT / "out.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _workspace(tmp_path: Path, source: str, *, listed: bool = True, tracked: bool = True) -> Path:
    root = tmp_path / "repo"
    (root / ".px/skills/demo-skill/scripts").mkdir(parents=True)
    (root / RENDERER).parent.mkdir(parents=True)
    (root / RENDERER).write_text(f"START = {START!r}\nEND = {END!r}\n# .px/skills\n", encoding="utf-8")
    entries = [f'"{SKILL}" = [".px/skill-index.json"]'] if listed else []
    (root / "pyproject.toml").write_text(
        "\n".join(["[tool.setuptools]", START, *entries, END, ""]), encoding="utf-8"
    )
    (root / SKILL).write_text(source, encoding="utf-8")
    if tracked:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "add", "--", SKILL], cwd=root, check=True)
        subprocess.run(
            ["git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "add", SKILL],
            cwd=root,
            check=True,
        )
    return root


def test_tracked_shipped_inert_script_is_published_by_the_projection(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN)
    assert _packaging_projection_verdict(root, SKILL, CLEAN) == {
        "classification": "exempt",
        "reason": "delegated_publication",
    }


def test_script_missing_from_the_generated_block_is_not_resolved(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN, listed=False)
    assert _packaging_projection_verdict(root, SKILL, CLEAN) is None


def test_untracked_skill_is_not_resolved(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN, tracked=False)
    assert _packaging_projection_verdict(root, SKILL, CLEAN) is None


@pytest.mark.parametrize(
    ("body", "why"),
    [
        ('(ROOT / "x.json").write_text("{}", encoding="utf-8")\n', "module-level write"),
        ("open(ROOT / 'x.json', 'w').close()\n", "module-level open for writing"),
        ("import subprocess\nsubprocess.run(['x'])\n", "module-level process"),
        ("from .sibling import thing\n", "relative import of sibling code"),
        ("import sibling_module\n", "import of unproven module"),
    ],
)
def test_module_level_work_is_never_resolved(tmp_path: Path, body: str, why: str) -> None:
    source = f"from __future__ import annotations\n\nfrom pathlib import Path\n\nROOT = Path(__file__).resolve().parents[3]\n{body}"
    root = _workspace(tmp_path, source)
    assert _packaging_projection_verdict(root, SKILL, source) is None, why


def test_sys_path_insertion_of_a_caller_directory_is_not_inert(tmp_path: Path) -> None:
    # The same insertion at module level, from a name that is not the script's own location,
    # is refused: importing this file would execute it.
    source = "import sys\n\nscope = '/tmp/elsewhere'\nsys.path.insert(0, scope)\n"
    root = _workspace(tmp_path, source)
    assert _packaging_projection_verdict(root, SKILL, source) is None


def test_callers_pass_their_own_scope_at_runtime(tmp_path: Path) -> None:
    # A `sys.path` insertion inside a function is not an import-time effect at all; the module
    # is inert on import regardless of what a caller will pass.
    source = (
        "import sys\n\n"
        "def main(scope: str) -> int:\n"
        "    sys.path.insert(0, scope)\n"
        "    return 0\n"
    )
    root = _workspace(tmp_path, source)
    assert _packaging_projection_verdict(root, SKILL, source) == {
        "classification": "exempt",
        "reason": "delegated_publication",
    }


def test_path_outside_a_skill_is_not_this_recognizers_business(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN)
    other = "scripts/regular_script.py"
    (root / other).write_text(CLEAN, encoding="utf-8")
    assert _packaging_projection_verdict(root, other, CLEAN) is None


def test_traversal_in_the_relative_path_is_refused(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN)
    assert _packaging_projection_verdict(root, ".px/skills/../evil.py", CLEAN) is None


def test_missing_renderer_is_not_resolved(tmp_path: Path) -> None:
    root = _workspace(tmp_path, CLEAN)
    (root / RENDERER).unlink()
    assert _packaging_projection_verdict(root, SKILL, CLEAN) is None
