# PX-OS-1067 — resolution plan, 2026-11-06

**HEAD `33edd1ec`. Working tree intentionally dirty. Nothing staged.**

| Metric | Value |
|---|---:|
| Effect records | 1,581 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | 231 |
| **Unresolved** | **128** |
| **Gate findings** | **323** |
| **Gate valid** | **false** |

### The unresolved population, measured today

| Root cause | Count | Change since pass 9 |
|---|---:|---|
| Stale reviewed pins | **69** | +1 (the WAL archive repair) |
| Predicate-rejected | 43 | — |
| No custody contract | 8 | — |
| Stale delegation pins | 6 | — |
| Stale output-root grants | 2 | — |
| Never audited | **0** | −1 (reclassified to stale pin) |
| **Total** | **128** | — |

---

## The shape of the problem

**128 producers, 5 root causes, 2 kinds of blocker.**

| Kind | Count | What clears it |
|---|---:|---|
| **Fingerprint** — a pin no longer matches | **77** | A reviewer identity |
| **Custody** — no valid contract exists | **51** | An architectural decision |

Everything else is an artifact (index, fingerprints, graph route), not a producer.

---

## Phase 0 — The decision that gates everything (blocks 77)

### D1 — Reviewer of record

> **Who is the reviewer of record for PX-OS-1067, and how is that identity recorded so the
> contracts can verify it?**

**Why this is first:** 77 of 128 producers are blocked by nothing but a fingerprint. No
engineering work can clear them.

**The measured problem:** `output_roots.register` takes `granted_by` as free text and validates
only the source hash. `mutating_producer_registry` has no `reviewer`, `authorized_by`, `attest`
or `signature` concept. There is no mechanism to record who approved a pin.

| Option | Work required | Unblocks |
|---|---|---:|
| **A.** Add a verifiable review contract | Design + implement a signed review record the classifier checks | 77 |
| **B.** Record the owner as reviewer in the ledger | One ledger event naming the owner as reviewer of record | 77 |
| **C.** Disclose permanently | None | 0 |

**Recommendation: B.** It is the smallest change that makes `granted_by` have a verifiable
referent. Option A is more rigorous but is a design project in itself.

**Deliverable:** a ledger event, or a contract change, that a reviewer can point at.

---

## Phase 1 — Clear the 77 fingerprint blockers (after D1)

### 1a. Six delegation pins

All six pin owner `98e24c36…`; the owner is now `7320e6e7…`.

**Already verified:** callers byte-exact, zero direct writes, all route through the owner,
`call_locations` accurate, owner confinement tested (`../outside`, `/etc` refused; sibling
`registry-evil` does not satisfy `registry`).

**Steps:**
1. Reviewer examines the owner's hardening diff.
2. Update six `owner_sha256` values in `REVIEWED_DELEGATED_PUBLICATION`.
3. Re-census; expect **+6 resolved**.

**Effort:** one review, one edit.

### 1b. Sixty-nine reviewed pins

| Group | Count | Method |
|---|---:|---|
| Reachable in git history | 15 | Differential review (reviewed revision → current) |
| Unreachable | 54 | Fresh review of current bytes |

**Steps:**
1. For the 15: reviewer diffs each against its reachable revision.
2. For the 54: reviewer reviews current bytes fresh; record that the historical bytes were
   unavailable.
3. Update pins through the authorized path.
4. Re-census; expect **+69 resolved**.

**Effort:** 15 diffs + 54 fresh reviews. This is the bulk of the work.

### 1c. Two output-root grants

`scripts/cleanup_python_caches.py` and `scripts/inventory/rehash_inventory_partitions.py`.

**Steps:**
1. Reviewer confirms confinement and non-destructive behaviour.
2. `output_roots.revoke` (history retained) → `output_roots.register` current hash.
3. Re-census; expect **+2 resolved**.

**Effort:** one review, two governed calls.

---

## Phase 2 — Clear the 51 custody blockers

### 2a. The foundational pair (2) — highest value

`runtime/secure_publish.py` and `runtime/confined_output.py`.

**What changed:** a direct in-process observation method now exists
(`evidence/px1067-library-observation-2026-11-06/`, 52 focused tests, negative control refused).
This closes the gap I recorded as unresolvable in pass 9.

**What it does not do:** it does not touch the canonical evidence file
(`px-os-1067-sandbox-evidence.json`), and it does not assign custody.

**Steps:**
1. Reviewer accepts the observation method and its stated limits (Python audit hooks are not OS
   isolation).
2. Decide whether to promote the four cases into the canonical evidence file.
3. Decide the custody contract: these are **publication primitives**, not root enforcers — the
   caller chooses the destination. That is `declared_output_target`, not durable-state custody.
4. Register the classification.
5. Re-census; expect **+2 resolved**.

**Effort:** one review + one decision. **Do this first** — every producer delegating to
`secure_publish` rests on it.

### 2b. The remaining 49

43 predicate-rejected + 6 with no contract.

**The architectural question:**

> **Who owns durable state that only its own writers touch?**

**Steps:**
1. For each producer, classify the write: caller-directed / self-created temporary / generated /
   durable application state.
2. Where a verified existing contract applies, use it.
3. Where durable state has no owner, write an ADR naming the custodian.
4. Re-census; expect up to **+49 resolved**.

**Effort:** this is the largest single block. It is genuine architectural work, not a review.

---

## Phase 3 — The three artifacts

### 3a. Test-group index

Stale on parser identity only; content digest valid. The AST budget defect is fixed.

**Steps:**
1. Mint an admission with **all three** exact write roots: `registry`,
   `.agentic_engineering_os_px/runtime-core`, `.agentic_engineering_os_px/resource-lifecycle`.
2. Run `scripts/build_test_group_index.py --admission-event-id <id>`.
3. Run `tests/test_test_profiles.py`.

**Effort:** one admission + one command.

### 3b. Inert fingerprints (103)

| Group | Count | Needs |
|---|---:|---|
| Line-ending only | 4 | A normalization policy |
| No recoverable source | 99 | External artifacts or independent re-review |

**Steps:**
1. Write and adopt a narrowly scoped normalization policy for the 4 (raw-byte identity default;
   normalization only under explicit scope; exact equivalence verified; both hashes retained).
2. For the 99: supply external artifacts, or commission independent re-review.

**Effort:** one policy for the 4; the 99 are blocked on evidence that is not in this repository.

### 3c. Graph route

Routing proof exists; reviewed-authority registration does not.

**Steps:** reviewer accepts the route; register the authority.

**Effort:** one review.

---

## Phase 4 — Publication and certification

Only after Phases 1–2 reach zero unresolved:

1. Re-census; verify unresolved = 0.
2. `publish_registry` through the governed path.
3. Run the full gate validation.
4. Run the certification order: freeze → reconciliation → profile → validate → package →
   install → certify.

**Do not** bypass `publish_registry` or hand-edit published output.

---

## Sequencing

```
D1 (reviewer identity)
 │
 ├──> 1a delegation (6)      ─┐
 ├──> 1b reviewed pins (69)   ├──> Phase 4 publication
 ├──> 1c grants (2)          ─┘
 │
 └──> 2a foundational (2) ──> custody (49) ──> Phase 4

3a index admission   ──> independent
3b inert fingerprints ──> independent
3c graph route        ──> independent
```

**Critical path:** D1 → 1b (69 pins) → 2b (49 custody) → publication.

---

## Effort estimate

| Phase | Work | Blocked by |
|---|---|---|
| D1 | One decision | Owner |
| 1a | 1 review + 1 edit | D1 |
| 1b | 15 diffs + 54 fresh reviews | D1 |
| 1c | 1 review + 2 governed calls | D1 |
| 2a | 1 review + 1 decision | Owner |
| 2b | 49 classifications + ADR | Owner |
| 3a | 1 admission + 1 command | Owner |
| 3b | 1 policy + external artifacts | Owner / external |
| 3c | 1 review | D1 |

**The engineering is done.** Every remaining item is a review, a decision, or an artifact that
is not in this repository.

---

## What would make this plan wrong

Three assumptions worth testing before committing:

1. **That D1 option B is acceptable.** If the owner requires a cryptographic review contract
   (option A), Phase 1 becomes a design project.
2. **That the 54 unreachable pins may be superseded by fresh review.** If the contract forbids
   it, those 54 need external artifacts and the plan stalls at 74 unresolved.
3. **That the 49 custody producers can be classified without new architecture.** If most are
   durable state with no owner, Phase 2b becomes an ADR project, not a classification exercise.

**Test each before starting the phase it gates.** Each is a question the owner can answer in a
sentence, and each changes the shape of the work substantially.

---

## The honest bottom line

**Zero unresolved is reachable, but not by engineering alone.** The path is:

1. One decision (D1) → clears 77.
2. One decision (2a custody) → clears 2.
3. One architectural decision (2b) → clears up to 49.
4. One admission → fixes the index.
5. External artifacts → fixes up to 99 fingerprints.

Steps 1–3 take unresolved to zero, which is what publication requires. Steps 4–5 are
independent and do not block the gate.

**The gate cannot become valid until D1 is answered.** That is the single sentence this plan
reduces to.
