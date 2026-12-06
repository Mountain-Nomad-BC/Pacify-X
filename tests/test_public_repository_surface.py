from __future__ import annotations

import hashlib
import json
import re
from runtime.release_identity import authoritative_version
from pathlib import Path
import tomllib


ROOT = Path(__file__).resolve().parents[1]
IDENTITY = "PACIFY-X is the project and framework. `agentic-engineering-os-px` is its Python package and command-line control plane."


def test_product_naming_is_explicit_and_consistent() -> None:
    assert IDENTITY in (ROOT / "README.md").read_text(encoding="utf-8")
    assert IDENTITY in (ROOT / "docs/release-process.md").read_text(encoding="utf-8")
    assert IDENTITY in (ROOT / "evidence/README.md").read_text(encoding="utf-8")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    assert project["name"] == "engineering-loop-bootstrap"
    assert "PACIFY-X" in project["description"]
    cli = (ROOT / "runtime/cli.py").read_text(encoding="utf-8")
    assert "PACIFY-X package and command-line control plane" in cli


def test_status_language_does_not_claim_independent_certification() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "**Status:** Certified deployment-ready" not in readme
    assert re.search(r"\*\*Current release:\*\*\s+v" + re.escape(authoritative_version(ROOT)) + r"\b", readme)
    assert "**Release status:** See [GitHub Releases]" in readme
    assert "independent certification" in (ROOT / "evidence/README.md").read_text(
        encoding="utf-8"
    )


def test_readme_points_to_current_release_without_a_revocation_warning() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "[!WARNING]" not in readme
    assert "0.6.2" not in readme
    assert "GitHub Releases" in readme


def test_public_release_receipt_matches_canonical_certificate_and_signature() -> None:
    release_root = ROOT / "evidence/releases/0.6.3"
    receipt = json.loads(
        (release_root / "public-release-verification.json").read_text(encoding="utf-8")
    )
    certificate_path = release_root / "certificate.json"
    signature_path = release_root / "certificate.json.sig"
    certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
    assets = {item["filename"]: item for item in receipt["public_assets"]}

    assert receipt["valid"] is True
    assert receipt["release"] == certificate["release"] == "0.6.3"
    assert (
        receipt["source_control"]["commit_sha"]
        == certificate["source_control"]["commit_sha"]
    )
    assert receipt["certificate"]["product_digest"] == certificate["product_digest"]
    assert (
        receipt["certificate"]["trusted_key_fingerprint"]
        == certificate["signature"]["key_fingerprint"]
    )
    assert (
        assets["certificate.json"]["sha256"]
        == hashlib.sha256(certificate_path.read_bytes()).hexdigest()
    )
    assert (
        assets["certificate.json.sig"]["sha256"]
        == hashlib.sha256(signature_path.read_bytes()).hexdigest()
    )
    for artifact in certificate["artifacts"]:
        assert assets[artifact["filename"]]["sha256"] == artifact["sha256"]
        assert assets[artifact["filename"]]["size_bytes"] == artifact["size_bytes"]


def test_evidence_authority_index_identifies_revocation_and_limitations() -> None:
    index = (ROOT / "evidence/README.md").read_text(encoding="utf-8")
    for required in (
        "Release authority",
        "Revoked certificates",
        "Signing trust policy",
        "Verification command",
        "Limitations and audit disposition",
        "release-revocation-0.6.2.json",
    ):
        assert required in index


def test_public_governance_files_are_present_and_project_specific() -> None:
    required = (
        "SECURITY.md",
        "CONTRIBUTING.md",
        ".github/CODEOWNERS",
        ".github/pull_request_template.md",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/capability_request.yml",
        ".github/dependabot.yml",
        "docs/release-process.md",
    )
    for relative in required:
        path = ROOT / relative
        assert path.is_file(), relative
        assert path.stat().st_size > 20, relative
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "effect-grant" in security
    assert "revocation" in security
    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "No hard deletion" in contributing or "do not hard-delete" in contributing


def test_release_workflow_is_manual_post_certification_transport_only() -> None:
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "workflow_dispatch:" in workflow
    assert "push:" not in workflow
    assert "verify_release_publication.py" in workflow
    assert "gh release download" in workflow
    assert "release verify" in workflow
    assert "run-installed-vsix-smoke.js" in workflow
    assert "--replace-release-evidence" in workflow
    assert "PACIFY_X_CANDIDATE_ID" not in workflow
    assert "--candidate-id" not in workflow
    assert "final105" not in workflow
    for forbidden in (
        "release finalize",
        "pip download",
        "PACIFY_X_RELEASE_SIGNING_KEY",
        "npm run package",
        "gh release create",
        "gh release upload",
    ):
        assert forbidden not in workflow

    release_process = (ROOT / "docs/release-process.md").read_text(encoding="utf-8")
    assert "final105" not in release_process
    assert "$candidate" in release_process


def test_marketplace_publication_uses_oidc_and_the_exact_certified_vsix() -> None:
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "      id-token: write" in workflow
    assert "@vscode/vsce@3.9.2 publish --oidc --skip-duplicate --packagePath" in workflow
    for exact_artifact_value in (
        "PACIFY_X_VSIX_NAME: pacify-x-vscode-0.6.88.vsix",
        "PACIFY_X_VSIX_SHA256: 20bd61c360c5297e3277fe26b4efeb182561931e76d2057125d60c58c3262a24",
        'PACIFY_X_VSIX_SIZE: "4279223"',
    ):
        assert exact_artifact_value in workflow
    assert "Marketplace input differs from signed VSIX" in workflow
    assert "VSIX bytes changed during Marketplace publication" in workflow
    assert "VSCE_PAT" not in workflow
    assert "AZURE_DEVOPS_EXT_PAT" not in workflow
    marketplace_job = workflow.split("  publish-marketplace:", 1)[1].split(
        "  publish-github:", 1
    )[0]
    assert "npm run package" not in marketplace_job
    assert "npm ci" not in marketplace_job


def test_release_publication_is_ordered_least_privilege_and_idempotent() -> None:
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    marketplace = workflow.index("  publish-marketplace:")
    github = workflow.index("  publish-github:")
    assert marketplace < github
    assert "needs: verify-certified-draft" in workflow[marketplace:github]
    assert "needs: [verify-certified-draft, publish-marketplace]" in workflow[github:]
    assert "permissions: {}" in workflow
    assert "--skip-duplicate" in workflow[marketplace:github]
    assert "if ($release.isDraft)" in workflow[github:]
    assert "--draft=false" in workflow[github:]


def test_governed_ci_runs_independent_receipted_assurance_gates() -> None:
    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert (
        "gate: [contracts, dependencies, platform, lint, generated, registry, licensing, structural]"
        in workflow
    )
    assert "gates run --gate ${{ matrix.gate }}" in workflow
    assert "needs: assurance-gates" in workflow


def test_assurance_workflows_do_not_build_the_project_before_source_audits() -> None:
    exact_tools = "python -m pip install --require-hashes -r requirements-release.txt"
    for relative in (
        ".github/workflows/ci.yml",
        ".github/workflows/scheduled-assurance.yml",
    ):
        workflow = (ROOT / relative).read_text(encoding="utf-8")
        assert exact_tools in workflow
        assert "python -m pip install .[release]" not in workflow


def test_standalone_campaign_status_reserves_git_and_certification_authority() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    release = (ROOT / "docs/release-process.md").read_text(encoding="utf-8")
    assert "It has no current release certification" in readme
    assert "explicitly deferred by owner decision" in readme
    assert "historical release evidence does not certify this changing tree" in readme
    assert "no commit is fabricated" in release
    assert "no Git-specific acceptance criterion is satisfied" in release
    assert "not permission to alter Git during this campaign" in release
