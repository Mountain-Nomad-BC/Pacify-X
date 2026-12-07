# PX-OS-1067 — investigation report, 2026-11-08

**Scope:** the 271 tracked deletions, the work-admission transaction, and the owner signer-enrollment
transaction. Read-only investigation; nothing was restored, appended, staged or discarded.

**Head:** `33edd1ece274cfff6ffee3cfb119bc243294cea8` · **Branch:** `work/px-os-1067-b7-runtime-state`

---

## Part 1 — The 271 tracked deletions

### 1.1 Verdict

| Question | Answer |
|---|---|
| Are the deletions real? | **Yes** — all 271 are in HEAD and absent from disk |
| Are they recoverable? | **Yes** — every one is one `git checkout -- <path>` away |
| Did this session cause them? | **No** — they predate every session by at least 12 days |
| Is there a baseline proving when/why? | **No** — provenance remains unverified |
| Do they break anything? | **No** — nothing removed is imported by live code |

### 1.2 When they happened

Evidence is convergent and does not depend on a single source:

| Evidence | Reading |
|---|---|
| `.audit-handoff/` | **does not exist** — directory is gone, not emptied |
| `.px/` mtime | **2026-10-27** |
| `docs/` mtime | **2026-10-27** |
| Git reflog | **clean** — no reset, checkout, or destructive operation recorded |
| HEAD commit | `33edd1ec`, 2026-11-03 |

The deletions happened in the working tree between **2026-10-27 and 2026-11-03**, before this
campaign's first recorded session. The reflog is clean because the deletions were never committed —
they exist only as working-tree state.

### 1.3 What was actually deleted

| Category | Count | Assessment |
|---|---:|---|
| `.audit-handoff/` audit records (patch/tar/log captures) | 184 | Retained handoff evidence. Content in HEAD. |
| `.px/preserved-skills/**/__pycache__/*.pyc` | 44 | Compiled bytecode committed by mistake. **Correct to be gone.** |
| `docs/` documentation and evidence | 42 | Campaign documentation. Content in HEAD. |
| `REPAIR_HANDOFF.md` | 1 | Superseded by the current handoff family. |

**The 44 `.pyc` deletions are a fix, not a loss.** Bytecode has no source value and should never
have been committed. Note that **44 `.pyc` files remain tracked elsewhere in HEAD** — so this was a
partial cleanup of one subtree (`preserved-skills`), not a systematic removal.

### 1.4 The one thing that genuinely matters

Among the deletions are **standalone campaign tooling**, including:

```
px-os-1067-publish-registry.py
register-custodians.py
accept-owners.py
```

These are not imported by any live Python file — I checked every `.py` deletion against `git grep`
across `runtime/`, `scripts/`, `tests/` and `px/`. They were one-shot repair scripts.

**But they are relevant to the current blocker.** A script named `publish-registry.py` that was
deleted on 2026-10-27 sits uncomfortably close to the fact that registry publication is now blocked
on a work admission. That is not proof of causation, and I will not assert it. It is a lead worth
following before Git integration, not a conclusion.

### 1.5 Why provenance stays unverified

I searched for a preserved git-status baseline. Exactly two exist:

| Snapshot | Status |
|---|---|
| `docs/repair/evidence/resume8-stop-status.z.txt` | **Does not establish provenance.** It lists `.audit-handoff/` and `REPAIR_HANDOFF.md` as `??` *untracked*, whereas the current state is `D` *deleted*. Different state, so it cannot date the change. |
| `docs/repair/evidence/day1-source-custody/status-main-20261025-114100.txt.txt` | Different lineage — `codex/repair-reconcile-20261025 @ 3df5e53e`. |

**Per instruction: nothing was restored or discarded.** The correct handling at Git integration is
to recover them into a commit whose message records that provenance is unknown, rather than
silently resurrecting 271 files.

---

## Part 2 — The work-admission transaction

### 2.1 Correction to my own earlier reports

I reported twice on admission state using `registry/operational_gap_ledger.snapshot.json`. **That
snapshot is stale and is not authoritative** — it is 49 events behind the live ledger. Two
conclusions I drew from it were wrong and are corrected here:

| Earlier claim | Correct position |
|---|---|
| "No admission covers the three exact roots" | **One** open mutating admission exists (`…036679`); it grants the repository root plus a temp path, not the three roots. |
| (implicit) card state is `reopened` per snapshot | Confirmed correct, but by a different route — see 2.3. |

### 2.2 What the guard actually requires

`guarded_registry_projection.py:48-56` requires the write scope to name three exact roots and
refuses an ancestor grant. `_validate_work_admission_append:3333` refuses a **new** mutating
admission while one is open for the active gap. Both must hold, which is why the transaction is
two events.

### 2.3 Preconditions verified against the live ledger

| Precondition | Live value | Status |
|---|---|---|
| Active checkpoint | `…036678` | ✅ |
| Active gap | `PX-OS-1067` | ✅ |
| Card last state transition | `reopened` (2026-08-29, event `…024768`) | ✅ not closed |
| Losing admission still open | `…036679` present and open | ✅ closable |
| Losing admission has `session_id` | yes | ✅ required for `work_session_closed` |
| Losing admission has `effect_scopes` list | yes | ✅ required for session closure |
| Open mutating conflict | exactly 1 (the one being closed) | ✅ clears after step 1 |

**Note on card state:** my first probe looked for `card_opened`/`card_reopened`/`card_closed` and
found **zero**. The real event type is **`card_transition`** with a `to_state` payload. Had I
stopped at the first probe I would have wrongly reported the card as non-existent and declared the
admission impossible. Recorded because it is exactly the class of error this campaign keeps
punishing.

### 2.4 Semantic soundness of the two events

**Step 1 — close as `superseded`.** The closed vocabulary is `completed | cancelled | superseded`.
`completed` would assert the work succeeded; it did not. `cancelled` implies abandonment.
`superseded` is the accurate word: replaced by a better-scoped admission.

**Step 2 — the new admission.** Scope is split by effect:
- `read` → repository root (reading is unrestricted; the guard does not require narrow reads)
- `write` → the three exact roots only

A **high-risk effect would have to be its own single-effect session** (`network`, `install`,
`service`, `destructive`). The proposal uses none, which is correct — it also means the admission
cannot be reused to build, install or publish a release.

**TTL.** 24 hours. The validator rejects `expires_utc` at or before the event timestamp, so a short
TTL is safer than a long one; 24h is enough for one regeneration pass and limits blast radius if
left open.

### 2.5 Residual risk in the transaction

| Risk | Assessment |
|---|---|
| Admission left open indefinitely | Real. Nothing auto-expires it. Recommendation: append `work_session_closed` immediately after regeneration, do not wait for the 24h TTL. |
| Repository-root `read` scope is broad | Accepted. Reading is not the controlled effect; only `write` is scoped tightly. Narrow this too if you prefer strict symmetry. |
| Closing `…036679` could orphan in-flight work | **Check before appending.** If any process still believes it holds that session, closing it mid-flight is a governance race. I found no active process, but I cannot prove none exists. |

---

## Part 3 — The owner signer-enrollment transaction

### 3.1 Verified against live policy

| Check | Result |
|---|---|
| Doc quotes the live fingerprint `SHA256:vt2SZ…` | ✅ |
| Doc quotes the live identity `pacify-x-release-2026` | ✅ |
| New signer scoped to `custody-review` / `human_approval` | ✅ |
| `provenance` kept out of the new signer's scope | ✅ |
| Existing signer not widened | ✅ |
| Local machine key `SHA256:Vrs08…` explicitly refused | ✅ |
| Private-key isolation stated | ✅ |
| Revocation path documented | ✅ |
| Owner decision required, not assumed | ✅ |

### 3.2 Enforcement re-confirmed live

```
_producer_authorized(signer, {'producer': 'custody-review', 'evidence_type': 'human_approval'}) -> False
_producer_authorized(signer, {'producer': 'project-revision-succession-policy', 'evidence_type': 'provenance'}) -> True
```

The mechanism works and rejects forged bodies, missing signatures, wrong scopes and tampered
records. Only the identity is missing.

### 3.3 Residual risk

| Risk | Assessment |
|---|---|
| Enrolling the local key by accident | The document forbids it, but nothing in code prevents someone pasting `Vrs08…`. **The only control is review of the policy diff.** |
| New signer also gets `producer-review` scope | It does. That was a deliberate choice — one signer for both review types. If you want custody separated from producer review, drop `producer-review` from the object. |
| No expiry on the signer | `valid_from_utc` is set; there is no `valid_until`. Revocation is the only off-switch. |

---

## Part 4 — What this changes

**Nothing about the two blockers.** Both transactions remain sound and remain unexecuted.

**Two things I would change** based on this investigation:

1. **Add a `work_session_closed` immediately after regeneration** rather than relying on the 24h
   TTL. The admission grants write access to `registry/` and two custody roots; leaving it open is
   an unnecessary standing grant.
2. **Before Phase 9 Git integration, recover the 271 deletions into a labelled commit.** They are
   recoverable now; they become archaeology if history diverges further. The commit message must
   record that provenance is unknown, not invent a reason.

## Part 5 — Corrections to my earlier reporting

| Earlier statement | Corrected |
|---|---|
| "No admission covers the three exact roots" | One exists; it grants the wrong scope. |
| "655 generated artifacts" was a large unknown defect | Cache debris from my own test runs; removed; hygiene check now passes. |
| Boundary rules reduced unmapped 278→227 | Reverted; they contradicted a documented decision and a test. |
| Archive test failure was a 120 s timeout | Policy defect: `.bin`/`.diff` were unapproved evidence suffixes. |

## Part 6 — Unresolved

- **Deletion provenance:** unverified. Recoverable, not explained.
- **The deleted `publish-registry.py`:** possible relevant precedent, unproven.
- **`dependency-closure`:** valid in isolation, fails only in composition; must be re-measured after
  regeneration.
- **120 unresolved producers + 1** (the commissioned-registry pin invalidated by my crash fix).
