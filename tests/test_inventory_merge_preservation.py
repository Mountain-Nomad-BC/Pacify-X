"""Inventory merges must preserve inputs and previously published outputs."""
import json
import os

import pytest

from scripts.inventory.merge_inventory_partitions import merge


def _partition(path, records=None):
    records = records if records is not None else [{"id": "a", "source_tree": "source", "path": "a"}]
    path.write_text("".join(json.dumps(record) + "\n" for record in records), encoding="utf-8")
    return path


@pytest.mark.parametrize("alias", ["output_input", "summary_input", "summary_output", "hardlink_input"])
def test_merge_refuses_aliases_without_changing_any_bytes(tmp_path, alias):
    source = _partition(tmp_path / "source.jsonl")
    output = tmp_path / "merged.jsonl"
    summary = tmp_path / "summary.json"
    output.write_bytes(b"previous output")
    summary.write_bytes(b"previous summary")
    if alias == "output_input":
        output = source
    elif alias == "summary_input":
        summary = source
    elif alias == "summary_output":
        summary = output
    else:
        output = tmp_path / "alias.jsonl"
        os.link(source, output)
    originals = {p: p.read_bytes() for p in {source, output, summary}}
    with pytest.raises(ValueError, match="distinct"):
        merge([source], output, summary)
    assert {p: p.read_bytes() for p in originals} == originals


@pytest.mark.parametrize("invalid", ["duplicate", "malformed"])
def test_failed_merge_preserves_published_output(tmp_path, invalid):
    record = {"id": "a", "source_tree": "source", "path": "a"}
    source = _partition(tmp_path / "source.jsonl", [record, record])
    if invalid == "malformed":
        source.write_text(json.dumps(record) + "\n{\n", encoding="utf-8")
    before = source.read_bytes()
    output = tmp_path / "merged.jsonl"
    summary = tmp_path / "summary.json"
    output.write_bytes(b"previous output")
    summary.write_bytes(b"previous summary")
    with pytest.raises(ValueError):
        merge([source], output, summary)
    assert source.read_bytes() == before
    assert output.read_bytes() == b"previous output"
    assert summary.read_bytes() == b"previous summary"


@pytest.mark.parametrize("records", [
    [{"id": "z", "source_tree": "s", "path": "z"}, {"id": "a", "source_tree": "s", "path": "a"}],
    [None],
    [{"id": "a", "path": "a"}],
    [{"id": 1, "source_tree": "s", "path": "a"}],
])
def test_merge_refuses_unsorted_or_invalid_partition_keys(tmp_path, records):
    source = _partition(tmp_path / "source.jsonl", records)
    output = tmp_path / "merged.jsonl"
    summary = tmp_path / "summary.json"
    output.write_bytes(b"previous output")
    summary.write_bytes(b"previous summary")
    with pytest.raises(ValueError, match="source.jsonl:"):
        merge([source], output, summary)
    assert output.read_bytes() == b"previous output"
    assert summary.read_bytes() == b"previous summary"


@pytest.mark.parametrize("invalid", ["directory", "file_parent", "symlink", "hardlink", "nested_output"])
def test_merge_preflights_summary_before_replacing_output(tmp_path, invalid):
    source = _partition(tmp_path / "source.jsonl")
    output = tmp_path / "merged.jsonl"
    summary = tmp_path / "summary.json"
    if invalid != "nested_output":
        output.write_bytes(b"previous output")
    if invalid == "directory":
        summary.mkdir()
    elif invalid == "file_parent":
        (tmp_path / "blocked").write_bytes(b"retained parent")
        summary = tmp_path / "blocked/summary.json"
    elif invalid in {"symlink", "hardlink"}:
        retained = tmp_path / "retained.json"
        retained.write_bytes(b"retained destination")
        if invalid == "symlink":
            summary.symlink_to(retained)
        else:
            os.link(retained, summary)
    else:
        summary = output / "summary.json"
    before = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with pytest.raises((ValueError, OSError)):
        merge([source], output, summary)
    assert {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before
