# PX-OS-1067 — owner signer enrollment transaction, 2026-11-08

**This is an owner action, not an engineering task. Nothing here has been applied.**

You are the reviewer-of-record and sole release authority. The repository's enforcement layer already
supports exactly that; it simply has no signer configured for custody review. This document is the
exact transaction.

---

## 1. What already works (verified this session, not assumed)

`runtime/trusted_evidence.py` is a real Ed25519 signature-verified evidence system. Tested live:

| Case | Result |
|---|---|
| Genuine signed record (`rev1xx-day1-owner-policy`) | **ACCEPTED** — `signature_valid: true`, verified by `ssh-keygen -Y verify` on a 322-byte signature |
| Forged body, valid signature re-attached | **REJECTED** — `evidence_signature_invalid` |
| Signature file removed | **REJECTED** — `evidence_signature_missing` |
| Producer outside signer scope | **REJECTED** — `evidence_signer_producer_unapproved` |
| Evidence type outside scope | **REJECTED** |
| Body tampered, `content_sha256` recomputed | **REJECTED** — integrity passes, signature does not |

The last row matters: **integrity alone is not authority.** The signature is the control, and it holds.

## 2. The single gap

```json
// .agentic_engineering_os_px/project-revision-authority/rev1xx-day1-20261029/policy-evidence-trust.json
"trusted_signers": [{
  "identity": "pacify-x-release-2026",
  "fingerprint": "SHA256:vt2SZDhB9vW3PorjR0jFQvoOAFJ8KzpRl+HHKPWVIv0",
  "evidence_producers": { "project-revision-succession-policy": ["provenance"] }
}]
```

The only active signer is scoped to `project-revision-succession-policy` / `provenance`. It is **not**
authorized to emit `human_approval` custody evidence, so it cannot authorize a producer pin or an
ownership registration.

`_producer_authorized(signer, {"producer": "custody-review", "evidence_type": "human_approval"})` → `False`

**This machine also holds `SHA256:Vrs08lrLh3lQ9PgTk+FuUYQXvX7gWDmo3RBlYfHq9WU`, which is not enrolled.**
It was deliberately **not** auto-trusted merely because it exists locally.

## 3. The transaction — three steps, all yours

### Step 1 — generate or select the owner key

Use an Ed25519 key you control. If `~/.ssh/id_ed25519` is the owner key you want, use it; otherwise:

```powershell
ssh-keygen -t ed25519 -C "pacify-x-owner-review" -f "$HOME\.ssh\pacify-x-owner-review"
ssh-keygen -lf "$HOME\.ssh\pacify-x-owner-review.pub"
```

Copy the `.pub` contents — you will paste it in step 2.

### Step 2 — enroll the signer

Add this object to the `trusted_signers` array. Replace `FINGERPRINT` with the output of
`ssh-keygen -lf` (the `SHA256:…` token only) and `PUBLIC_KEY` with the full `.pub` line.

```json
{
  "identity": "pacify-x-owner",
  "publisher": "Mountain-Nomad-BC",
  "public_key": "PUBLIC_KEY",
  "fingerprint": "FINGERPRINT",
  "status": "active",
  "valid_from_utc": "2026-11-08T00:00:00Z",
  "evidence_producers": {
    "custody-review": ["human_approval"],
    "producer-review": ["human_approval"]
  }
}
```

Two deliberate choices:

- **A separate signer**, not a widened scope on `pacify-x-release-2026`. Expanding an unrelated
  signer's authority would silently make it able to approve custody forever. A dedicated identity can
  be revoked without touching release-signing capability.
- **Two producers only.** This signer cannot emit `provenance`, `policy_decision` or `tests` evidence.

### Step 3 — confirm enrollment verifies

```powershell
cd %USERPROFILE%\Documents\bootstrap_project\Pacify-X
& "%USERPROFILE%\AppData\Local\Programs\Python\Python311\python.exe" -B -c "import sys; sys.path.insert(0,'.'); from pathlib import Path; from runtime.release_signing import _trusted_signers; import json; p=json.loads(Path('.agentic_engineering_os_px/project-revision-authority/rev1xx-day1-20261029/policy-evidence-trust.json').read_text(encoding='utf-8')); t,_=_trusted_signers(p); print('enrolled:', sorted(t))"
```

Expected: both fingerprints listed, and `_trusted_signers` raising nothing.

## 4. Signing a custody review (after step 2)

The record must bind the exact source bytes. Minimum shape:

```json
{
  "schema_version": "2.0",
  "evidence_id": "custody-review-<producer-slug>-<yyyymmdd>",
  "evidence_type": "human_approval",
  "producer": "custody-review",
  "project_id": "prj_pacify-x",
  "subject_id": "<producer relative path>",
  "created_at": "<aware RFC3339>",
  "result": {"accepted": true},
  "artifact": {"path": "<path to reviewed source image>", "sha256": "<sha256 of those bytes>"}
}
```

Then sign it with the enrolled key:

```powershell
ssh-keygen -Y sign -f "$HOME\.ssh\pacify-x-owner-review" -n pacify-x-trusted-evidence <record>.json
```

Store `<record>.json` and `<record>.json.sig` under an evidence store that is a **contained
subdirectory** of the repository (the resolver rejects a store equal to the repository root).

**Private key never enters Git.** It stays in `$HOME\.ssh`. Add `.key`/`id_*` verification is already
covered by the release classifier's evidence rules.

## 5. Revocation

Append the fingerprint to `revoked_fingerprints`. Every record signed by it then fails with
`evidence_signer_untrusted`. No re-signing of history is required or possible.

## 6. What this unblocks, precisely

| Blocked work | Requires |
|---|---|
| 68 stale reviewed pins | one signed `human_approval` per producer, after review |
| 6 stale delegation owner pins | one signed owner-level acceptance |
| 17 pending ownership registrations | a signed owner decision naming the accountable owner |
| 3 pending resource decisions | separate per-resource signed decisions |
| G07 dependency-graph route | signed route acceptance |

That is **75 producers + 28 through the ownership registry** — essentially the whole remaining
campaign — gated on one enrollment and the review judgement behind each signature.

## 7. What I will NOT do

- Enroll `SHA256:Vrs08…` because it happens to be on this machine.
- Widen `pacify-x-release-2026` to cover custody review.
- Create a signed record and claim you reviewed something you have not seen.
- Re-pin a hash to make the gate green.

The enforcement is real; only the identity is missing.
