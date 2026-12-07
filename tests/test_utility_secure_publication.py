"""Exercise repair utility publication only against disposable fixtures."""
import hashlib
import json
import os

import pytest

from scripts.inventory import rehash_inventory_partitions as inventory
from scripts import repair_operational_gap_ledger_delta as delta


def _inventory_fixture(root, monkeypatch):
    script = root / "scripts/inventory/rehash_inventory_partitions.py"
    script.parent.mkdir(parents=True)
    monkeypatch.setattr(inventory, "__file__", str(script))
    partition = root / "parts/a"
    partition.mkdir(parents=True)
    (partition / "inventory.jsonl").write_bytes(b'{}\n')
    summary = partition / "file_inventory_summary.json"
    summary.write_text('{"inventory_sha256":"previous"}\n')
    return summary


def test_inventory_cli_rejects_output_escape_before_rewriting(tmp_path, monkeypatch):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    before = summary.read_bytes()
    outside = tmp_path / "outside.json"
    monkeypatch.setattr("sys.argv", ["rehash", "--parts-root", "parts", "--output", str(outside)])
    with pytest.raises(ValueError, match="inside the repository"):
        inventory.main()
    assert summary.read_bytes() == before
    assert not outside.exists()


def test_inventory_cli_publishes_valid_report(tmp_path, monkeypatch):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    monkeypatch.setattr("sys.argv", ["rehash", "--parts-root", "parts", "--output", "reports/rehash.json"])
    assert inventory.main() == 0
    assert json.loads(summary.read_text())["inventory_sha256"] == hashlib.sha256(b'{}\n').hexdigest()
    assert json.loads((root / "reports/rehash.json").read_text())["updated_count"] == 1


@pytest.mark.parametrize("invalid", ["malformed_json", "nonobject", "invalid_markdown"])
def test_inventory_preflights_all_partitions_before_rewriting(tmp_path, monkeypatch, invalid):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    before = summary.read_bytes()
    later = root / "parts/z"
    later.mkdir()
    (later / "inventory.jsonl").write_bytes(b'{}\n')
    second_summary = later / "file_inventory_summary.json"
    second_summary.write_text("{" if invalid == "malformed_json" else "[]" if invalid == "nonobject" else '{}')
    second_before = second_summary.read_bytes()
    if invalid == "invalid_markdown":
        (later / "file_inventory_summary.md").write_bytes(b"\xff")
    with pytest.raises(ValueError):
        inventory.rehash(root / "parts")
    assert summary.read_bytes() == before
    assert second_summary.read_bytes() == second_before


def test_inventory_batch_updates_json_and_markdown(tmp_path, monkeypatch):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    markdown = summary.with_suffix(".md")
    markdown.write_text("# Inventory\n- Inventory SHA-256: `old`\n- Keep: unchanged\n")
    report = inventory.rehash(root / "parts")
    digest = hashlib.sha256(b'{}\n').hexdigest()
    assert report["updated_count"] == 1
    assert json.loads(summary.read_text())["inventory_sha256"] == digest
    assert markdown.read_text() == f"# Inventory\n- Inventory SHA-256: `{digest}`\n- Keep: unchanged\n"


@pytest.mark.parametrize("text", ["", "# Summary\nNo digest field\n"])
def test_inventory_refuses_markdown_without_digest_before_any_rewrite(tmp_path, monkeypatch, text):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    later = root / "parts/z"
    later.mkdir()
    (later / "inventory.jsonl").write_bytes(b'{}\n')
    second_summary = later / "file_inventory_summary.json"
    second_summary.write_text('{"inventory_sha256":"previous"}\n')
    markdown = later / "file_inventory_summary.md"
    markdown.write_text(text)
    original = {path: path.read_bytes() for path in (summary, second_summary, markdown)}
    with pytest.raises(ValueError, match="digest marker"):
        inventory.rehash(root / "parts")
    assert {path: path.read_bytes() for path in original} == original


@pytest.mark.parametrize("destination", ["inventory.jsonl", "file_inventory_summary.json", "file_inventory_summary.md", "hardlink"])
def test_inventory_report_cannot_replace_partition_files(tmp_path, monkeypatch, destination):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    markdown = summary.with_suffix(".md")
    markdown.write_text("- Inventory SHA-256: `previous`\n")
    source = summary.with_name("inventory.jsonl")
    output = summary.with_name(destination)
    if destination == "hardlink":
        os.link(source, output)
    originals = {path: path.read_bytes() for path in (summary, markdown, source, output)}
    monkeypatch.setattr("sys.argv", ["rehash", "--parts-root", "parts", "--output", str(output)])
    with pytest.raises(ValueError):
        inventory.main()
    assert {path: path.read_bytes() for path in originals} == originals


@pytest.mark.parametrize("invalid", ["directory_report", "file_parent", "missing_parts", "file_parts"])
def test_inventory_rejects_invalid_paths_before_rewriting(tmp_path, monkeypatch, invalid):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    before = summary.read_bytes()
    parts = root / "parts"
    output = root / "reports/result.json"
    if invalid == "directory_report":
        output.mkdir(parents=True)
    elif invalid == "file_parent":
        output.parent.write_bytes(b"retained parent")
    elif invalid == "missing_parts":
        parts = root / "missing"
    else:
        parts = summary
    monkeypatch.setattr("sys.argv", ["rehash", "--parts-root", str(parts), "--output", str(output)])
    with pytest.raises((ValueError, OSError)):
        inventory.main()
    assert summary.read_bytes() == before
    if invalid != "directory_report":
        assert not output.exists()


@pytest.mark.parametrize("payload", [b"", b"inventory-record\n" * 150_000],
                         ids=["empty", "multi-chunk"])
def test_inventory_hash_reads_are_bounded(tmp_path, monkeypatch, payload):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    source = summary.with_name("inventory.jsonl")
    source.write_bytes(payload)
    expected = hashlib.sha256(payload).hexdigest()
    original_open = type(source).open
    reads = []

    class BoundedReader:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.stream.close()

        def read(self, size=-1):
            assert 0 < size <= 1024 * 1024, "inventory reads must be bounded"
            reads.append(size)
            return self.stream.read(size)

    def tracked_open(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return BoundedReader(stream) if path == source else stream

    monkeypatch.setattr(type(source), "open", tracked_open)
    result = inventory.rehash(root / "parts")
    assert reads
    assert result["partitions"][0]["inventory_sha256"] == expected
    assert json.loads(summary.read_text())["inventory_sha256"] == expected


@pytest.mark.parametrize("linked", ["inventory", "summary", "markdown", "parts_root"])
def test_inventory_rejects_links_before_reading_input(tmp_path, monkeypatch, linked):
    root = tmp_path / "project"
    summary = _inventory_fixture(root, monkeypatch)
    before = summary.read_bytes()
    parts = root / "parts"
    if linked == "parts_root":
        parts = root / "parts-link"
        parts.symlink_to(root / "parts", target_is_directory=True)
        link = parts
        target = root / "parts"
    else:
        link = summary.with_name("inventory.jsonl") if linked == "inventory" else summary if linked == "summary" else summary.with_suffix(".md")
        if link.exists():
            link.unlink()
        target = tmp_path / "external-input"
        target.write_bytes(b'{"inventory_sha256":"external"}\n')
        link.symlink_to(target)
    original_open = type(link).open

    def refuse_link_read(path, *args, **kwargs):
        assert path != link, "linked input must be rejected before opening it"
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(type(link), "open", refuse_link_read)
    with pytest.raises(ValueError):
        inventory.rehash(parts)
    assert link.is_symlink()
    if linked not in {"summary", "parts_root"}:
        assert summary.read_bytes() == before


@pytest.mark.parametrize("fail_replace", [False, True])
def test_inventory_publication_preserves_unrelated_staging(tmp_path, monkeypatch, fail_replace):
    target = tmp_path / "summary.md"
    target.write_bytes(b"previous summary")
    unrelated = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    unrelated.write_bytes(b"unrelated retained data")
    if fail_replace:
        def failed(*args, **kwargs):
            raise OSError("controlled publication failure")
        monkeypatch.setattr(os, "replace", failed)
        with pytest.raises(OSError, match="controlled publication failure"):
            inventory._publish(target, "cafÃ©\r\nnew summary\n")
        assert target.read_bytes() == b"previous summary"
    else:
        inventory._publish(target, "cafÃ©\r\nnew summary\n")
        assert target.read_bytes() == "cafÃ©\r\nnew summary\n".encode("utf-8")
    assert unrelated.read_bytes() == b"unrelated retained data"


@pytest.mark.parametrize("invalid", ["array", "null", "invalid_utf8", "unreadable"])
def test_delta_repair_rejects_invalid_source(tmp_path, monkeypatch, invalid):
    target, unrelated, _ = _delta_fixture(tmp_path)
    source = tmp_path / "registry/operational_gap_ledger.jsonl"
    head_path = tmp_path / "registry/operational_gap_ledger.head.json"
    if invalid in {"array", "null"}:
        event = [] if invalid == "array" else None
        image = delta._encode_event_canonically(event)
        source.write_bytes(image)
        head = json.loads(head_path.read_text())
        head["delta_projection"]["sha256"] = hashlib.sha256(image).hexdigest()
        head_path.write_text(json.dumps(head))
    elif invalid == "invalid_utf8":
        source.write_bytes(b"\xff\n")
    else:
        original_open = type(source).open
        def denied(path, *args, **kwargs):
            if path == source:
                raise PermissionError("controlled source read denial")
            return original_open(path, *args, **kwargs)
        monkeypatch.setattr(type(source), "open", denied)
    monkeypatch.chdir(tmp_path)
    assert delta.main() == 1
    assert not target.exists()
    assert unrelated.read_bytes() == b"unrelated retained data"


def _delta_fixture(root, *, wrong_hash=False):
    registry = root / "registry"
    registry.mkdir()
    event = {"event_id": "disposable-fixture:1", "payload": {"text": "cafÃ©"}}
    image = delta._encode_event_canonically(event)
    target = registry / "operational_gap_ledger.deltas/fixture-delta.jsonl"
    target.parent.mkdir()
    head = {"delta_projection": {"path": target.relative_to(root).as_posix(), "sha256": "0" * 64 if wrong_hash else hashlib.sha256(image).hexdigest(), "event_count": 1}}
    (registry / "operational_gap_ledger.head.json").write_text(json.dumps(head))
    (registry / "operational_gap_ledger.jsonl").write_bytes(json.dumps(event).encode() + b"\n")
    unrelated = target.with_suffix(target.suffix + ".tmp")
    unrelated.write_bytes(b"unrelated retained data")
    return target, unrelated, image


@pytest.mark.parametrize("fail_replace", [False, True])
def test_delta_repair_preserves_unrelated_staging(tmp_path, monkeypatch, fail_replace):
    target, unrelated, image = _delta_fixture(tmp_path)
    monkeypatch.chdir(tmp_path)
    if fail_replace:
        def failed(*args, **kwargs):
            raise OSError("controlled publication failure")
        monkeypatch.setattr(os, "replace", failed)
        assert delta.main() == 1
        assert not target.exists()
    else:
        assert delta.main() == 0
        assert target.read_bytes() == image
    assert unrelated.read_bytes() == b"unrelated retained data"


def test_delta_hash_mismatch_refuses_publication(tmp_path, monkeypatch):
    target, unrelated, _ = _delta_fixture(tmp_path, wrong_hash=True)
    monkeypatch.chdir(tmp_path)
    assert delta.main() == 1
    assert not target.exists()
    assert unrelated.read_bytes() == b"unrelated retained data"


def test_delta_reference_cannot_write_outside_checkpoint_directory(tmp_path, monkeypatch):
    target, unrelated, _ = _delta_fixture(tmp_path)
    head_path = tmp_path / "registry/operational_gap_ledger.head.json"
    head = json.loads(head_path.read_text())
    head["delta_projection"]["path"] = "registry/not-a-checkpoint.jsonl"
    head_path.write_text(json.dumps(head))
    monkeypatch.chdir(tmp_path)
    assert delta.main() == 1
    assert not (tmp_path / "registry/not-a-checkpoint.jsonl").exists()
    assert not (tmp_path / "registry/registry/not-a-checkpoint.jsonl").exists()
    assert not target.exists()
    assert unrelated.read_bytes() == b"unrelated retained data"


@pytest.mark.parametrize("invalid", ["malformed", "nonobject", "string_count", "boolean_count"])
def test_delta_repair_rejects_invalid_head_metadata(tmp_path, monkeypatch, invalid):
    target, unrelated, _ = _delta_fixture(tmp_path)
    head_path = tmp_path / "registry/operational_gap_ledger.head.json"
    head = json.loads(head_path.read_text())
    if invalid == "malformed":
        content = "{"
    elif invalid == "nonobject":
        content = "[]"
    else:
        head["delta_projection"]["event_count"] = "1" if invalid == "string_count" else True
        content = json.dumps(head)
    head_path.write_text(content)
    monkeypatch.chdir(tmp_path)
    assert delta.main() == 1
    assert not target.exists()
    assert unrelated.read_bytes() == b"unrelated retained data"


def test_orphan_repair_rebuilds_a_native_readable_checkpoint(tmp_path, monkeypatch):
    from scripts import resolve_operational_gap_ledger_orphan as orphan
    from runtime.operational_gap_ledger import write_snapshot, read_head, read_snapshot
    registry = tmp_path / "registry"
    registry.mkdir()
    ledger = registry / "operational_gap_ledger.jsonl"
    ledger.write_bytes(b"")
    expected = write_snapshot(tmp_path)
    head_path = registry / "operational_gap_ledger.head.json"
    head = json.loads(head_path.read_text())
    head["delta_projection"] = {"path": "registry/operational_gap_ledger.deltas/missing.jsonl", "sha256": "0" * 64, "event_count": 1}
    head_path.write_text(json.dumps(head))
    before = ledger.read_bytes()
    monkeypatch.chdir(tmp_path)
    assert orphan.main() == 0
    assert read_snapshot(tmp_path) == expected
    assert read_head(tmp_path)
    assert ledger.read_bytes() == before
