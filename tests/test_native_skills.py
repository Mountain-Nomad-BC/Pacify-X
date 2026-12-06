from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import pytest

from runtime.native_skills import (
    BACKUP_SCHEMA,
    build_skill_index,
    copy_verified,
    hydrate_skill,
    query_skills,
    restore_backup,
    tree_hash,
    validate_native_packages,
    validate_skill_index,
    verify_backup,
)
import runtime.native_skills as native_skills


@pytest.mark.parametrize("payload", [{}, {"schema_version": BACKUP_SCHEMA, "sources": []},
                                   {"schema_version": "wrong", "sources": []},
                                   {"schema_version": BACKUP_SCHEMA, "sources": "invalid"}])
def test_backup_rejects_empty_or_malformed_denominator(tmp_path, payload) -> None:
    (tmp_path / "manifest.json").write_text(json.dumps(payload), encoding="utf-8")
    result = verify_backup(tmp_path)
    assert result["valid"] is False
    assert result["errors"]


def test_backup_rejects_external_path_before_inventory(tmp_path, monkeypatch) -> None:
    from runtime import native_skills as native
    manifest = {"schema_version": BACKUP_SCHEMA, "sources": [{"id": "one",
                "relative_backup": "../external", "file_count": 1, "tree_sha256": "0" * 64}]}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(native, "inventory_tree", lambda *a, **k: pytest.fail("external tree enumerated before containment"))
    result = verify_backup(tmp_path)
    assert result["valid"] is False


def test_comparison_checks_total_bytes_before_hashing(tmp_path, monkeypatch) -> None:
    from runtime import native_skills as native
    (tmp_path / "large").write_bytes(b"x" * 129)
    monkeypatch.setattr(native, "MAX_COMPARISON_BYTES", 128)
    original = Path.open
    def no_body_read(path, *args, **kwargs):
        if path == tmp_path / "large":
            pytest.fail("body read before total byte budget")
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", no_body_read)
    with pytest.raises(ValueError):
        native._comparison_tree(tmp_path)


def test_hydration_reads_and_hashes_one_bounded_image(tmp_path, monkeypatch) -> None:
    from runtime import native_skills as native
    content = b"# inert skill\n"
    body = tmp_path / "SKILL.md"
    body.write_bytes(content)
    row = {"id": "one", "selection_eligible": True, "body_available": True,
           "body": "SKILL.md", "body_sha256": hashlib.sha256(content).hexdigest(),
           "domain": "px-standard", "origin": "test"}
    monkeypatch.setattr(native, "query_skills", lambda *a, **k: {"candidates": [row]})
    original = Path.open
    opens = []
    def once(path, *args, **kwargs):
        if path == body:
            opens.append(path)
            assert len(opens) == 1, "body reopened after hash verification"
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", once)
    result = hydrate_skill(tmp_path, "one")
    assert result["body"] == content.decode("utf-8")
    assert opens == [body]


@pytest.mark.parametrize("operation", ["verify", "restore"])
def test_backup_uses_one_inventory_image_through_verification_and_restore(tmp_path, monkeypatch, operation) -> None:
    snapshot = tmp_path / "snapshot"
    backup = snapshot / "one"
    backup.mkdir(parents=True)
    data = b"inert reference"
    (backup / "SKILL.md").write_bytes(data)
    files = [{"path": "SKILL.md", "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}]
    inventory = snapshot / "inventory.json"
    raw = json.dumps({"files": files}).encode("utf-8")
    inventory.write_bytes(raw)
    manifest = {"schema_version": BACKUP_SCHEMA, "sources": [{"id": "one", "relative_backup": "one",
                "file_count": 1, "tree_sha256": tree_hash(files), "inventory": "inventory.json",
                "inventory_size_bytes": len(raw), "inventory_sha256": hashlib.sha256(raw).hexdigest()}]}
    (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    original = Path.open
    acquired = []
    def once(path, *args, **kwargs):
        if path == inventory:
            acquired.append(path)
            assert len(acquired) == 1, "inventory reopened after shape/containment validation"
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", once)
    if operation == "verify":
        assert verify_backup(snapshot)["valid"]
    else:
        assert restore_backup(snapshot, "one", tmp_path / "restored")["restored"]
    assert acquired == [inventory]


class NativeSkillTests(unittest.TestCase):
    def test_backup_is_hash_verified_and_restore_reproduces_original(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            (source / "SKILL.md").write_text("---\nname: original\ndescription: original\n---\n", encoding="utf-8")
            snapshot = root / "snapshot"
            receipt = copy_verified(source, snapshot / "workspace-original")
            manifest = {
                "schema_version": BACKUP_SCHEMA,
                "sources": [{
                    "id": "workspace-original", "relative_backup": "workspace-original",
                    "file_count": receipt["file_count"], "tree_sha256": receipt["tree_sha256"]
                }]
            }
            (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertTrue(verify_backup(snapshot)["valid"])
            restored = root / "restored"
            restore = restore_backup(snapshot, "workspace-original", restored)
            self.assertTrue(restore["restored"])
            self.assertEqual(tree_hash([{**row} for row in receipt["files"]]), restore["tree_sha256"])

    def test_restore_reconstructs_manifest_bound_crlf_bytes_from_git_lf(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "snapshot"
            backup = snapshot / "workspace-original"
            backup.mkdir(parents=True)
            relative = "skill/SKILL.md"
            checkout_bytes = b"---\nname: original\n---\n"
            custody_bytes = checkout_bytes.replace(b"\n", b"\r\n")
            body = backup / relative
            body.parent.mkdir(parents=True)
            body.write_bytes(checkout_bytes)
            files = [{
                "path": relative,
                "size_bytes": len(custody_bytes),
                "sha256": hashlib.sha256(custody_bytes).hexdigest(),
            }]
            inventory = snapshot / "workspace-original.inventory.json"
            inventory.write_text(json.dumps({"files": files}), encoding="utf-8")
            manifest = {
                "schema_version": BACKUP_SCHEMA,
                "sources": [{
                    "id": "workspace-original",
                    "relative_backup": "workspace-original",
                    "inventory": inventory.name,
                    "inventory_size_bytes": inventory.stat().st_size,
                    "inventory_sha256": hashlib.sha256(inventory.read_bytes()).hexdigest(),
                    "file_count": 1,
                    "tree_sha256": tree_hash(files),
                }],
            }
            (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            self.assertTrue(verify_backup(snapshot)["valid"])
            restored = root / "restored"
            receipt = restore_backup(snapshot, "workspace-original", restored)
            self.assertEqual((restored / relative).read_bytes(), custody_bytes)
            self.assertEqual(receipt["tree_sha256"], tree_hash(files))

    def test_restore_preserves_manifest_order_across_host_path_ordering(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "snapshot"
            backup = snapshot / "workspace-original"
            backup.mkdir(parents=True)
            retained_order = ("a.txt", "Z.txt")
            for relative in retained_order:
                (backup / relative).write_bytes(relative.encode("utf-8"))
            files = [
                {
                    "path": relative,
                    "size_bytes": len(relative.encode("utf-8")),
                    "sha256": hashlib.sha256(relative.encode("utf-8")).hexdigest(),
                }
                for relative in retained_order
            ]
            inventory = snapshot / "workspace-original.inventory.json"
            inventory.write_text(json.dumps({"files": files}), encoding="utf-8")
            manifest = {
                "schema_version": BACKUP_SCHEMA,
                "sources": [{
                    "id": "workspace-original",
                    "relative_backup": "workspace-original",
                    "inventory": inventory.name,
                    "inventory_size_bytes": inventory.stat().st_size,
                    "inventory_sha256": hashlib.sha256(inventory.read_bytes()).hexdigest(),
                    "file_count": len(files),
                    "tree_sha256": tree_hash(files),
                }],
            }
            (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            receipt = restore_backup(
                snapshot, "workspace-original", root / "restored"
            )
            self.assertEqual(receipt["tree_sha256"], tree_hash(files))

    def test_default_query_cannot_bleed_vendor_enterprise_or_preserved_domains(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".px").mkdir()
            body = root / ".px" / "skills" / "standard" / "SKILL.md"
            body.parent.mkdir(parents=True)
            content = "---\nname: standard\ndescription: deploy model safely\n---\n"
            body.write_text(content, encoding="utf-8")
            records = [
                self._record("standard", "px-standard", ".px/skills/standard/SKILL.md", content, True),
                self._record("microsoft-vendor/deploy", "microsoft-vendor", ".px/vendor/SKILL.md", content, False),
                self._record("ms-enterprise/skill/deploy", "enterprise-restricted", None, None, False),
                self._record("user-preserved/deploy", "user-preserved", ".px/user/SKILL.md", content, False),
            ]
            (root / ".px" / "skill-index.json").write_text(json.dumps(build_skill_index(records)), encoding="utf-8")
            decision = query_skills(root, "deploy model")
            self.assertEqual([row["id"] for row in decision["candidates"]], ["standard"])
            denied = query_skills(root, "deploy", domains=["microsoft-vendor"])
            self.assertEqual(denied["candidates"], [])
            self.assertEqual(denied["denied_domains"], ["microsoft-vendor"])
            admitted = query_skills(root, "deploy", domains=["microsoft-vendor"], grants=["allow-microsoft-vendor"])
            self.assertEqual([row["id"] for row in admitted["candidates"]], ["microsoft-vendor/deploy"])
            self.assertFalse(admitted["candidates"][0]["selection_eligible"])
            with self.assertRaises(PermissionError):
                hydrate_skill(root, "microsoft-vendor/deploy", domains=["microsoft-vendor"], grants=["allow-microsoft-vendor"])

    def test_query_returns_at_most_three_and_hydrates_exactly_one_hash_bound_body(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            records = []
            for index in range(6):
                body = root / ".px" / "skills" / f"skill-{index}" / "SKILL.md"
                body.parent.mkdir(parents=True)
                content = f"---\nname: skill-{index}\ndescription: audit runtime {index}\n---\n"
                body.write_text(content, encoding="utf-8")
                records.append(self._record(f"skill-{index}", "px-standard", f".px/skills/skill-{index}/SKILL.md", content, True))
            (root / ".px" / "skill-index.json").write_text(json.dumps(build_skill_index(records)), encoding="utf-8")
            decision = query_skills(root, "audit runtime", limit=99)
            self.assertEqual(len(decision["candidates"]), 3)
            self.assertTrue(all(row["selection_eligible"] for row in decision["candidates"]))
            self.assertTrue(all(
                row["selection_rationale"]
                == "semantic-overlap=5; native-preference=0.5; domain=px-standard; selectable=True"
                for row in decision["candidates"]
            ))
            self.assertEqual(decision["hydrated"], 0)
            hydrated = hydrate_skill(root, decision["candidates"][0]["id"])
            self.assertEqual(hydrated["hydrated_count"], 1)
            self.assertEqual(hydrated["references_loaded"], 0)

    def test_index_derivatives_are_built_from_one_set_and_drift_is_refused(self) -> None:
        records = [
            self._record("one", "px-standard", ".px/skills/one/SKILL.md", "one", True),
            self._record("two", "microsoft-vendor", None, None, False),
        ]
        index = build_skill_index(records)
        self.assertEqual(index["record_count"], 2)
        self.assertEqual(index["counts"]["px-standard"], 1)
        self.assertEqual(index["counts"]["microsoft-vendor"], 1)
        self.assertTrue(validate_skill_index(index)["valid"])
        index["counts"]["px-standard"] = 2
        with self.assertRaises(ValueError, msg="denominator drift must fail closed"):
            validate_skill_index(index)

    def test_live_native_packages_and_domain_index_validate(self) -> None:
        root = Path(__file__).resolve().parents[1]
        if not (root / ".px" / "skill-index.json").is_file():
            self.skipTest("native migration has not run")
        result = validate_native_packages(root)
        self.assertTrue(result["valid"], result["errors"])
        self.assertLessEqual(result["maximum_candidates"], 3)
        preserved = root / ".px" / "preserved-skills" / "initial"
        if (preserved / "manifest.json").is_file():
            self.assertTrue(verify_backup(preserved)["valid"])

    def test_assurance_and_certification_skills_package_required_local_contracts(self) -> None:
        root = Path(__file__).resolve().parents[1]
        required = {
            "audit-ai-runtime-assurance": ("policies/runtime-assurance-privacy.json",),
            "certify-skeptical-engineering": ("contracts/skeptical-certification.schema.json", "policies/skeptical-certification.json"),
            "quarantine-external-tools": ("contracts/external-tool-intake.schema.json", "policies/external-tool-quarantine.json"),
        }
        for skill_id, paths in required.items():
            package = root / ".px" / "skills" / skill_id
            index = json.loads((package / "resources/index.json").read_text(encoding="utf-8"))
            for relative in paths:
                self.assertIn(relative, index["resources"])
                self.assertTrue((package / relative).is_file(), f"{skill_id}:{relative}")

    def test_codex_visible_tree_is_only_the_bounded_facade_taxonomy(self) -> None:
        root = Path(__file__).resolve().parents[1]
        expected = {
            "px-query-skills", "px-skill", "px-orchestrate", "px-plan", "px-engineer",
            "px-debug-repair", "px-audit", "px-test-verify", "px-research", "px-learn",
            "px-knowledge-memory", "px-security", "px-runtime-environment",
            "px-data-integrations", "px-release", "px-govern",
        }
        actual = {path.name for path in (root / ".agents" / "skills").iterdir() if path.is_dir()}
        self.assertEqual(actual, expected)
        self.assertGreaterEqual(len(actual), 10)
        self.assertLessEqual(len(actual), 20)
        self.assertEqual(len(list((root / ".agents" / "skills").glob("*/SKILL.md"))), len(expected))
        self.assertTrue(all("TODO" not in path.read_text(encoding="utf-8") for path in (root / ".agents" / "skills").glob("*/SKILL.md")))

    def test_live_workspace_original_backup_restores_exactly(self) -> None:
        root = Path(__file__).resolve().parents[1]
        snapshot = root / ".px" / "preserved-skills" / "initial"
        if not snapshot.is_dir():
            self.skipTest("native migration has not run")
        with tempfile.TemporaryDirectory() as directory:
            restored = Path(directory) / "restored"
            receipt = restore_backup(snapshot, "workspace-original", restored)
            manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
            source = next(row for row in manifest["sources"] if row["id"] == "workspace-original")
            inventory = json.loads(
                (snapshot / source["inventory"]).read_text(encoding="utf-8")
            )["files"]
            retained = [row for row in inventory if not native_skills._retained_snapshot_row(row)]
            if retained:
                # Legacy custody inventory lists regenerable bytecode the backup deliberately
                # omits, so the recorded hash covers a superset that no longer exists. The restore
                # is still exact for every retained file (checked by restore_backup itself and
                # below); only the unreconstructable superset hash is exempt.
                self.assertEqual(len(retained), sum(
                    1 for row in retained if "__pycache__" in row["path"] or row["path"].endswith(".pyc")
                ), "only regenerable bytecode may be exempt from the custody hash")
                self.assertEqual(receipt["restored"], True)
                restored_rows = native_skills.inventory_tree(restored)
                self.assertEqual(len(restored_rows), len(inventory) - len(retained))
                # The receipt hash binds the inventory's recorded order, which can differ from
                # host Path ordering, so compare the content itself rather than the ordering.
                restored_by_path = {row["path"]: row["sha256"] for row in restored_rows}
                retained_by_path = {
                    row["path"]: row["sha256"] for row in inventory
                    if native_skills._retained_snapshot_row(row)
                }
                self.assertEqual(restored_by_path, retained_by_path)
            else:
                self.assertEqual(receipt["tree_sha256"], source["tree_sha256"])

    @staticmethod
    def _record(skill_id: str, domain: str, body: str | None, content: str | None, native: bool) -> dict[str, object]:
        status = "active" if domain == "px-standard" else "preserved-not-admitted"
        return {
            "id": skill_id, "description": "deploy model audit runtime", "tags": ["deploy", "audit"],
            "domain": domain, "origin": "test", "native": native, "adapted": False,
            "default_eligible": domain == "px-standard", "body_available": body is not None,
            "body": body, "body_sha256": hashlib.sha256((content or "").encode()).hexdigest() if content is not None else None,
            "package_root": str(Path(body).parent) if body else None, "status": status, "admission": status,
        }


if __name__ == "__main__":
    unittest.main()


def test_native_resources_share_static_packaging_inventory(tmp_path, monkeypatch):
    from scripts import migrate_px_skills as migration
    from runtime import native_skills as native

    source = tmp_path / "source"
    source.mkdir()
    (source / "SKILL.md").write_text("# Fixture skill\n")
    (source / "memory").mkdir()
    (source / "memory/stats.json").write_text('{"observations": 7}')
    (source / "memory/usage.jsonl").write_text('{"event": "fixture"}\n')
    (source / "references").mkdir()
    (source / "references/guide.txt").write_text("Required static guidance")
    row = migration._native_package(tmp_path, source, {"id": "fixture", "status": "active"})
    package = tmp_path / ".px/skills/fixture"
    resources = json.loads((package / "resources/index.json").read_text())["resources"]
    assert "memory/stats.json" not in resources
    assert "memory/usage.jsonl" not in resources
    assert "references/guide.txt" in resources
    assert (package / "memory/stats.json").read_text() == '{"observations": 7}'
    monkeypatch.setattr(native, "load_index", lambda root: {"records": [row]})
    assert native.validate_native_packages(tmp_path)["valid"]
    (package / "references/guide.txt").unlink()
    result = native.validate_native_packages(tmp_path)
    assert result["valid"] is False
    assert "resource-missing:fixture:references/guide.txt" in result["errors"]
