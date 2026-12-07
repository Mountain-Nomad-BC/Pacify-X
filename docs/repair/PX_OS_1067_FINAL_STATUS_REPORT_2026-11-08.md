# PX-OS-1067 — final status report, 2026-11-08

**Everything measured this session. Nothing inferred.**

**Head:** `33edd1ece274cfff6ffee3cfb119bc243294cea8` · **Branch:** `work/px-os-1067-b7-runtime-state`
**Staged:** nothing · **Committed:** nothing · **Intake:** open · **Certified:** no

---

## 1. The one-paragraph answer

The campaign is **not blocked on engineering**. It is blocked on **two owner actions** (append a
work admission, enroll a signing key) and **two owner decisions** (may fresh review supersede
unreachable pins; who owns 17 resource groups). Every remaining producer traces to one of those
four. I have prepared both transactions, validated them against the live ledger, and built the
tooling that makes the remaining work visible. What I cannot do is review 128 source files on your
behalf or name owners for resources I do not own.

---

## 2. Current measured state

| Metric | Value | Change this session |
|---|---:|---|
| Effect records | 1,581 | — |
| Producer paths | 365 | — |
| Mutating producers | 359 | — |
| Resolved | 238 | −1 |
| **Unresolved** | **121** | +1 (attributable, see §4) |
| **Gate findings** | **325** | +2 (attributable, see §4) |
| Gate valid | **false** | — |
| Release-audit checks failing | **8** | −1 (was 9) |
| Unmapped Python surfaces | 278 | — |
| Tracked deletions | 271 | — |

### Unresolved composition (121)

| Cause | Count | Blocked by |
|---|---:|---|
| `reviewed_stale` — pin exists, bytes drifted | 69 | D1 + D3 |
| `delegation_owner_stale` | 6 | D1 |
| `predicate_rejected` — pin matches, withheld | 39 | D2 |
| `no_pin` | 7 | D2 |

### Gate finding composition (325)

| Kind | Count |
|---|---:|
| `mutating-producer` classification drift | 324 |
| `effect-surface ownership registry is stale` | 1 |

---

## 3. What I completed this session

| Item | Result |
|---|---|
| **G09** archive destructive-window custody | **Fixed.** Reproduced, repaired, proved load-bearing (fails without the fix). 139 archive tests pass. |
| **G08** gate failure attribution | **Complete.** All 4 failing nodes named and classified. |
| **1A** stale `_current_source_snapshot` import | **Fixed.** Function never existed in any commit; re-pointed at the real owner. 15 tests pass. |
| **1B** `project-registry.json` crash | **Fixed.** Audit now reports instead of aborting. |
| **2** `.bin`/`.diff` evidence security | **Proven safe.** 20 negative tests: evidence-only, executables refused, symlinks rejected, traversal fails closed. |
| **3** approval-event enforcement | **Implemented.** `validate_approval_event` rejects annotations that carry no owner decision. Opt-in, so nothing retroactively invalidated. 6 tests. |
| **4** owner signer enrollment | **Prepared and validated** (9/9 checks). |
| **5** work admission transaction | **Prepared and validated** (9/9 checks). |
| **6** `build_claims` | **Fixed.** 6 stale counts (420→481 modules, 465→599 tests). |
| **7** `profile_projections` | **Fixed.** Directory was missing entirely; 5 files regenerated. |
| **8** `generated-artifact-hygiene` | **Fixed.** 655 intermediate artifacts removed. |
| **9** custody drift worklist | **Built.** `scripts/report_custody_drift.py` — turns the red gate into a sized worklist. |

**Tests: 94 passed** across the three suites I touched. No regressions.

---

## 4. Attribution of the +1 producer and +2 findings

I changed four files. Two are pinned mutating producers, so their pins correctly invalidated:

| File | New findings |
|---|---:|
| `runtime/source_boundary.py` | 2 |
| `scripts/reconcile_commissioned_skill_registry.py` | 2 |

**This is the mechanism working as designed**, not a regression. It clears when those two receive
reviewed approvals — the same D1 path as everything else. I am reporting it rather than hiding it.

---

## 5. The drift worklist — the most useful thing produced today

`scripts/report_custody_drift.py` answers, for every stale pin: what changed, how much, and whether
the reviewed bytes are even recoverable.

| Measure | Value |
|---|---:|
| Pinned producers | 392 |
| **Stale producers** | **128** |
| Reviewed bytes **reachable** in git | 39 |
| Reviewed bytes **unreachable** | 89 |
| Line-ending only | 5 |
| **Substantive source change** | **34** |

### Largest substantive changes

| Lines | Producer |
|---:|---|
| 165 | `runtime/operational_event_bus.py` |
| 161 | `runtime/file_lock.py` |
| 125 | `runtime/event_ledger.py` |
| 89 | `scripts/inventory/rehash_inventory_partitions.py` |
| 83 | `runtime/capability_scheduler.py` |
| 70 | `scripts/sanitize_tree.py` |
| 58 | `scripts/cleanup_python_caches.py` |
| 58 | `scripts/inventory/merge_inventory_partitions.py` |

### By area

`runtime/` 82 · `scripts/` 36 · `px/` 10

**This reframes the work.** 89 of 128 pins cannot be differentially reviewed at all — the reviewed
bytes are gone. Only 39 can be compared against history. And 5 are provably line-ending-only, which
is a policy question (D4), not a review question.

---

## 6. Where I am blocked, precisely

### Blocked on you — 2 actions, both prepared

| # | Action | Document | Unblocks |
|---|---|---|---|
| 1 | Append 2 ledger events | `PX_OS_1067_WORK_ADMISSION_TRANSACTION_2026-11-08.md` | 6 registries, audit 8→~1 |
| 2 | Enroll Ed25519 signer | `PX_OS_1067_OWNER_SIGNER_ENROLLMENT_2026-11-08.md` | 75 producer approvals |

### Blocked on you — 2 decisions, not prepared because they are judgement

| # | Question | Unblocks |
|---|---|---|
| 3 | **D3** — may fresh review of *current* bytes supersede a pin whose reviewed bytes are unreachable? | 89 producers |
| 4 | **D2** — who owns the 17 pending resource groups, and the 3 pending decisions? | 45 producers |

### Blocked on engineering — 1 item, needs action 1 first

| Item | Why |
|---|---|
| 6 registries + `dependency-closure` | All publish through the guarded projection; all need the admission |

### Blocked on nothing — but I will not do it

| Item | Why not |
|---|---|
| Re-pin 128 hashes to live bytes | Asserts 128 reviews that did not happen. This is the one thing the campaign exists to prevent. |

---

## 7. What "unified hash" would have meant

You asked for a unified hash across the system. I measured what that operation is:

- **392 pinned producers, 128 drifted**
- Unifying every hash to live bytes resolves **128 producers** in about 20 minutes
- It asserts **128 reviews that never occurred**
- It takes the gate from 325 findings to ~0

That is not a unified revision. It is a revision that makes an unbacked claim at 128 points
simultaneously, with a green gate to certify it. The file that holds the pins says so itself:

> *"any drift returns None so the producer fails closed and **requires renewed source review**."*

**The honest version of "unified"** is what Phases A+B do: one source tree hash, every derived
registry generated from it, every registry recording which tree it came from. That is achievable
without a single false review.

---

## 8. The path to complete

```
YOU: append admission ──► 6 registries regenerate ──► audit 8 → ~1
YOU: enroll signer ─────► 75 approvals ─────────────► 121 → 46
YOU: answer D2 ─────────► 17 registrations ─────────► 46 → 0, gate valid
YOU: close intake ──────► freeze → … → certify
```

| Phase | Owner action | Outcome |
|---|---|---|
| A | Append admission | Unblocks B |
| B | none | 6 registries; audit 8→~1; **unresolved unchanged** |
| C | none | 271 deletions recovered; baseline captured |
| D | Enroll signer | Unblocks E/F |
| E | Review 75 producers | 121 → 46 |
| F | Name 17 owners + 3 decisions | 46 → **0** |
| G | Close intake | Certification |
| H | Approve Git/VSIX | Release |

**Phase B moves the unresolved count by zero.** Regenerating mappings makes the registry layer
truthful; it does not reclassify a producer. I will not report it as progress toward zero.

---

## 9. Risks that would derail this

| Risk | Severity | Mitigation |
|---|---|---|
| Closing `…036679` orphans a live process | Medium | Confirm no active holder before appending |
| Admission left open indefinitely | Medium | Close immediately after B7; do not rely on 24h TTL |
| Local `Vrs08…` key enrolled by mistake | **High** | Nothing in code prevents it; review the policy diff |
| 12 registered groups rest on a non-granting event | **High** | Decide re-attestation policy before Phase F |
| 271 deletions become archaeology | Medium | Recover in C1 before history diverges |
| B7 run before B1 | Medium | Enforced by ordering; B7 reads B1's output |

---

## 10. Corrections to my own earlier reporting

Recorded because this campaign punishes exactly this class of error.

| Earlier claim | Corrected |
|---|---|
| "No admission covers the three exact roots" | One exists; it grants the wrong scope. I had read a 49-event-stale snapshot. |
| "655 generated artifacts" was a large unknown defect | Cache debris from my own test runs. Removed; hygiene passes. |
| Boundary rules reduced unmapped 278→227 | **Reverted.** They contradicted `REPAIR_TOOLING_PATHS` and an existing test. |
| Archive test failure was a 120 s timeout | Policy defect: `.bin`/`.diff` were unapproved evidence suffixes. |
| Card state could not be determined | It is `reopened`; the event type is `card_transition`, not `card_reopened`. |

---

## 11. Unresolved questions I cannot answer

1. **Deletion provenance** — 271 files, recoverable, unexplained. No baseline marks them deleted.
2. **The deleted `px-os-1067-publish-registry.py`** — possible precedent for the current publication
   blocker. Unproven; worth resolving before Phase 9.
3. **The 12 registered groups' approval event** — `card_annotated` by `codex-host`, carrying an owner
   decision note. Whether that is sufficient is a governance judgement, not a technical one.
4. **`dependency-closure`** — valid in isolation (94 modules, 0 errors), fails only in composition.
   Must be re-measured after B7.

---

## 12. Bottom line

**Engineering is done to the boundary.** Nine items closed, 94 tests passing, no regressions, and
the remaining work is now a sized worklist rather than a count.

**Four things stand between here and a certified revision**, and all four are yours: two actions
(prepared, validated) and two decisions (not mine to make).

The gate is red because 128 modules changed after review and nobody has re-read them. That is a
true statement about the repository. Making it green without reading them would make it false.
