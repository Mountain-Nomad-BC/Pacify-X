from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
import unittest

from runtime.release_certification import verify_release_certificate
from runtime.release_identity import authoritative_version


ROOT = Path(__file__).resolve().parents[1]


class Rel011RevocationTests(unittest.TestCase):
    def test_release_062_is_preserved_but_not_deployment_authoritative(self) -> None:
        certificate_path = ROOT / "evidence/release-certification-0.6.2.json"
        revocation = json.loads(
            (ROOT / "evidence/release-revocation-0.6.2.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(revocation["status"], "revoked")
        self.assertFalse(revocation["deployment_authoritative"])
        self.assertTrue(revocation["preservation"]["certificate_unchanged"])
        self.assertEqual(
            revocation["certificate_file_sha256"],
            hashlib.sha256(certificate_path.read_bytes()).hexdigest(),
        )

        state = json.loads(
            (ROOT / ".agentic_engineering_os_px/project-management/state.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertNotEqual(state["lifecycle"]["phase"], "post-release-hardening")
        self.assertIn(
            state["lifecycle"]["status"],
            {
                "integration-complete",
                "repair-in-progress",
                "downstream-green-release-pending",
                "inventory_complete_awaiting_plan",
            },
        )
        if state["lifecycle"]["status"] == "repair-in-progress":
            self.assertTrue(state["checkpoint"]["next_safe_action"])
        # Current truth: the tree claims no deployment verification receipt.
        self.assertIsNone(state["evidence"]["validation_receipt"])
        self.assertFalse(verify_release_certificate(ROOT, release="0.6.2")["valid"])

    def test_public_status_does_not_claim_revoked_release_is_ready(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        start = (ROOT / "START_HERE_FOR_AI.md").read_text(encoding="utf-8")
        self.assertNotIn("**Status:** Certified deployment-ready", readme)
        version = authoritative_version(ROOT)
        self.assertRegex(readme, rf"\*\*Current release:\*\*\s+v{re.escape(version)}\b")
        self.assertIn("**Release status:** See [GitHub Releases]", readme)
        self.assertIn(f"Version {version} is the current package line", start)
        self.assertNotIn("0.6.2", readme)
        self.assertNotIn("0.6.2", start)


if __name__ == "__main__":
    unittest.main()
