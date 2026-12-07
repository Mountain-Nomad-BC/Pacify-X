"""Protect inventory data and repeatability at the builder CLI boundary."""
import json
import os
import io

import pytest

from scripts.inventory import build_file_inventory as builder


@pytest.mark.parametrize("custom", [False, True])
def test_builder_does_not_inventory_its_own_outputs(tmp_path, monkeypatch, custom):
    root = tmp_path / "source"
    root.mkdir()
    (root / "a.md").write_text("# Stable input\n")
    output = root / "inventory.jsonl"
    args = ["inventory", "--root", f"fixture={root}", "--output", str(output)]
    expected = {"a.md"}
    if custom:
        args += ["--summary", str(root / "custom-summary.json"), "--errors", str(root / "custom-errors.jsonl")]
        # Only the actual destinations are excluded, not generic report names.
        (root / "file_inventory_summary.json").write_text('{"ordinary_input":true}\n')
        expected.add("file_inventory_summary.json")
    monkeypatch.setattr("sys.argv", args)
    assert builder.main() == 0
    first = output.read_bytes()
    assert builder.main() == 0
    assert output.read_bytes() == first
    assert {row["path"] for row in map(json.loads, first.splitlines())} == expected


@pytest.mark.parametrize("collision", ["errors", "summary", "markdown", "sidecars", "hardlink"])
def test_builder_refuses_output_collisions_before_writing(tmp_path, monkeypatch, collision):
    root = tmp_path / "source"
    root.mkdir()
    (root / "a.md").write_text("# Retained input\n")
    output = tmp_path / ("file_inventory_summary.md" if collision == "markdown" else "inventory.jsonl")
    output.write_bytes(b"previous inventory")
    args = ["inventory", "--root", f"fixture={root}", "--output", str(output)]
    if collision in {"errors", "summary"}:
        args += ["--" + collision, str(output)]
    elif collision == "sidecars":
        args += ["--errors", str(tmp_path / "sidecar.json"), "--summary", str(tmp_path / "sidecar.json")]
    elif collision == "hardlink":
        summary = tmp_path / "linked-summary.json"
        os.link(output, summary)
        args += ["--summary", str(summary)]
    before = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    monkeypatch.setattr("sys.argv", args)
    with pytest.raises(ValueError):
        builder.main()
    assert {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


def test_builder_write_failure_preserves_previous_inventory(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    (root / "a.md").write_text("# Input\n")
    output = tmp_path / "inventory.jsonl"
    output.write_bytes(b"previous inventory")
    original_open = io.open

    class FailingWriter:
        def __init__(self, stream):
            self.stream = stream

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return self.stream.__exit__(*args)

        def write(self, data):
            self.stream.write(data)
            raise OSError("controlled partial write failure")

    def fail_open(file, mode="r", *args, **kwargs):
        stream = original_open(file, mode, *args, **kwargs)
        if "w" in mode and (isinstance(file, int) or file == output):
            return FailingWriter(stream)
        return stream

    monkeypatch.setattr(io, "open", fail_open)
    monkeypatch.setattr("sys.argv", ["inventory", "--root", f"fixture={root}", "--output", str(output)])
    with pytest.raises(OSError, match="controlled partial write failure"):
        builder.main()
    assert output.read_bytes() == b"previous inventory"
    assert not list(tmp_path.glob(".*.prepared"))


def test_builder_creates_explicit_sidecar_parent_directories(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    (root / "a.md").write_text("# Input\n")
    output = tmp_path / "inventory.jsonl"
    errors = tmp_path / "errors/run/errors.jsonl"
    summary = tmp_path / "summaries/run/summary.json"
    monkeypatch.setattr("sys.argv", ["inventory", "--root", f"fixture={root}", "--output", str(output), "--errors", str(errors), "--summary", str(summary)])
    assert builder.main() == 0
    assert errors.read_bytes() == b""
    assert json.loads(summary.read_text())["record_count"] == 1
