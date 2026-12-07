# PX-OS-1067 — Master handoff — 2026-11-01

**Where the work is, what was actually built, what is measured, and exactly what remains.**

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` |
| Committed / staged / pushed | **nothing / nothing / nothing** |
| Gap | `PX-OS-1067` |
| Last session | `day1-governance-implementation-20261101` — admission `…036450`, checkpoint `…036454`, closure `…036455` |
| Ledger | `validate` → `valid: True`, 0 open admissions |
| Gap card | `reopened` (correct — the gap is not closed) |

---

## 1. Executive summary

The repository has a custody gate that **cannot pass yet**, and after this campaign the reason is
understood precisely: **164 producers lack a governing ownership contract, and the two contracts
that would supply one are accepted but unpopulated.** That is not a bug; it is an unfinished
governance state.

What was achieved: ten discovery and evaluator defects were fixed (all fail-closed), three of the
four proposed contracts were accepted and two were implemented and tested, and several false claims
I had published were corrected in the ledger.

What was **not** achieved: no producer was classified in this last phase, no review was approved,
no output-root grant was issued. All of those need an authority that does not come from me.

---

## 2. Current measured state

Reproduced at the end of the last session, not carried forward from a document.

| Measure | Value |
|---|---:|
| Effect-surface records | **1712** |
| Discovered producers | **378** |
| Resolved | **214** |
| **Unresolved** | **164** |
| Custody gate findings | **299** |
| Structural audit errors | **21** (17 of 21 audit items failing) |
| Duplicate effect-surface ids | 0 |
| Tests | **225 passed, 6 failed** |
| Output-root grants registered | **0** |
| Reviews approved in this campaign | **0** |

### Unresolved breakdown

| Family | Count | Governing blocker |
|---|---:|---|
| `scripts/` | 84 | B6 — output-root contract, no grants issued |
| `runtime/` | 66 | B7 — runtime-state ownership contract does not exist |
| `.px/skills/` | 13 | partly discovery, partly B6 |
| other | 1 | B6 |

### The six failures, each separately documented

| Failure | Cause | Status |
|---|---|---|
| `test_effect_surface::test_every_executable_effect_surface_is_owned_and_bounded` | stale registry + 164 unresolved | **expected** — the gap itself |
| `test_structural_integrity` × 5 | stale `_digest_file` expectation + 4 owner-blocked items | pre-existing, documented |

No newly introduced failures. Nothing suppressed.

---

## 3. Work completed across the campaign

### 3.1 Discovery and evaluator repairs (all fail-closed)

`runtime/effect_surface.py`
- path-expression opens were never inventoried (`(root/"x").open("w")`)
- read-mode bound opens were over-reported as mutations
- bare `copy` counted `list.copy()` as a file copy
- reused handle variables lost their writes
- **latest:** a bound open with an explicit read mode on a *path-bound local*
  (`ledger = root / LEDGER; ledger.open("r")`) was reported as an unresolved receiver, counting a
  pure read as a mutation — fixed with single-assignment path provenance + 5 regression tests

`runtime/declared_output_target.py`
- `str.replace` treated as `os.replace`
- non-write sites silently skipped
- `_local_origin` stopped at the first matching assignment
- scope selectors treated as destinations
- evaluation order-dependence via module-level cache

`runtime/mutating_producer_registry.py`
- precedence consulted after the reconciled table, letting stale labels re-promote rejections

`runtime/structural_integrity.py` (uncommitted)
- project-management state path now resolves through the sanctioned
  `resolve_project_management` instead of an inline literal
- control-directory exclusions accept either spelling

### 3.2 Contracts accepted

| ADR | Status | Implemented |
|---|---|---|
| `ADR-REV1XX-REVIEW-EVIDENCE-001.md` | **accepted** (B1, `…036451`) | ✅ `runtime/review_evidence.py`, 12 tests |
| `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` | **accepted** (B6, `…036453`) | ✅ `runtime/output_roots.py`, 16 tests |
| `ADR-REV1XX-PREVERDICT-POPULATION-001.md` | proposed | ❌ blocked (B5) |
| `ADR-REV1XX-RUNTIME-STATE-OWNERSHIP-001.md` | proposed | ❌ blocked (B7) |

**Output-root revocation** — all ten points enforced: grant/revoke authority naming, identity
binding `(producer, root, source_sha256)`, expiry ≠ revocation, write-time re-check, queued-write
re-check, transfer as revoke-then-grant, no deletion authority, replay citing revocation, conflicts
failing closed.

**`registry/producer_output_roots.json`** — created, **empty and valid**. That is the contract's
correct starting state, not an omission.

### 3.3 Evidence corrections I recorded against my own work

Three append-only corrections, each because I published a claim I had not checked:

| # | Withdrawn | Verified |
|---|---|---|
| 1 | "structural policy errors: 0" | not clean — 21 errors |
| 2 | `px/py_cert/scripts/split_operational_aggregate_cards.py`; HEAD census 380/228 | `scripts/split_operational_aggregate_cards.py`; 379/176/204 |
| 3 | "nothing references the legacy project record" | **9 tracked references**, incl. a release manifest |

Earlier phases also corrected: "eight exception-class bodies" (actually 1), "nine pure ledger
delegations" (actually 5), "mixed-write producers would be invisible" (they are caught).

---

## 4. What remains — the eight blockers

| ID | Decision required | Recommended | Who | Unblocks |
|---|---|---|---|---|
| **B1** | ✅ done | accepted + implemented | — | schema exists |
| **B2** | Provider path: deferred or refused by design? | refused *(unless a roadmap exists)* | Product | 1 review |
| **B3** | ✅ done | retained on 9 references | — | — |
| **B4** | **escalated** — Option 2 withdraws standing vs the instruction's "preserve identity + mapping" | see §5 | Owner | 5 stale reviews |
| **B5** | Population ADR: ADR-only vs ADR-plus-policy; should circular populations *fail* the gate? | ADR-only | Owner | future batch evidence |
| **B6** | **one owner grant** naming root, retention class, granting authority | issue 1–2 grants | Owner | up to 84 producers |
| **B7** | Four runtime-state questions | answer first | Owner | 66 producers, a third contract |
| **B8** | — | derived: 164 | — | — |

---

## 5. B4 — the one genuinely unresolved conflict

The approved instruction says *preserve original review identities and maintain an auditable
old-to-new mapping*. But **Option 2, as the contract defines it, is not a migration**:

> **2. Re-review** — treat every legacy finding as unreviewed and require fresh decisions.

Option 2 **withdraws** the review's standing. There is no successor to map to; the correct end state
is that the five sites are unreviewed and the structural gate stays red.

Option 1 (Grandfather) is the one that preserves identity — and it is what the instruction's
*mechanics* describe.

| | Option 2 (approved label) | Instruction's mechanics |
|---|---|---|
| Five IDs | withdrawn | preserved |
| Site state | unreviewed | still reviewed |
| Gate | stays red | would clear |

All five records carry **no body fingerprint**, so neither option can be executed truthfully until
the B1 schema is applied to them. `registry/incomplete_finding_reviews.json` is **unmodified**.

---

## 6. B6 — why the pilot is empty

The instruction named six generators. Evaluated individually against the accepted predicate:

| Producer | Verdict | Blocking term |
|---|---|---|
| `scripts/quarantine_paths.py` | **eligible** | — |
| `scripts/rollout/compare_trees.py` | **eligible** | — |
| `scripts/certify_capability_queries.py` | not eligible | defaulted `--root` |
| `scripts/inventory/build_partition_campaign_report.py` | not eligible | defaulted `--output` |
| `scripts/pipeline_common.py` | not eligible | no containment before write |
| `scripts/build_specialty_map.py` | not eligible | no containment before write |

Two qualify. **Neither was registered**, because registration requires an owner to name the root,
its retention class and the granting authority. Supplying those myself is the exact
"producer establishes its own authority" failure the contract exists to prevent.

**To unblock:** one grant, e.g. *"registration owned by the release owner, root `reports/`,
retention `durable-projection`"*. That single sentence makes both eligible producers registrable.

---

## 7. Files changed (uncommitted)

**New (this campaign):**

```
runtime/review_evidence.py                    review-evidence schema
runtime/output_roots.py                       grants, containment, 10 revocation points
registry/producer_output_roots.json           empty, valid
tests/test_review_evidence.py                 12 tests
tests/test_output_roots.py                    16 tests
tests/test_structural_integrity_reconciliation.py
docs/adr/ADR-REV1XX-*.md                      four proposals (2 accepted)
docs/repair/REV1XX_DAY1_*.md                  phase handoffs
docs/repair/evidence/day1-*                   evidence, census, probes, logs
```

**Modified (uncommitted):** `runtime/effect_surface.py`, `runtime/declared_output_target.py`,
`runtime/mutating_producer_registry.py`, `runtime/mutating_producer_custody_reviewed.py`,
`runtime/structural_integrity.py`, `tests/test_effect_surface.py`,
`tests/test_custody_reconciliation.py`, `tests/test_declared_output_target.py`.

**Untouched, deliberately:** `registry/mutating_producers.json`,
`registry/effect_surface_ownership.json`, `registry/incomplete_finding_reviews.json`,
`policies/policy_index.json`, both `project-record.json` files, every producer classification.

---

## 8. Hard constraints still in force

- No producer classified without ownership evidence.
- No review approved on anyone's behalf.
- No output-root grant invented.
- No ADR accepted that was not explicitly approved.
- No registry republished (custody gate must stay honest).
- No project record deleted, merged or excluded.
- Nothing staged, committed, merged, pushed or reset.
- No certification.

---

## 9. The shortest path to a green gate

Two independent causes keep the gate red: **164 unresolved producers** and **a stale registry**.

Minimum sequence that changes the verdict:

1. **B6** — issue one grant (root + retention + authority). Registers the two eligible producers;
   validates the contract against real behaviour.
2. **B4** — resolve the Option 2 conflict, then migrate or withdraw the five stale reviews.
3. **B2** — one line settles the provider finding.
4. **B7** — answer the four questions; this is the largest remaining block (66 producers) and may
   need a fourth contract.
5. **Republish** both registries under their own admission, once unresolved reaches zero.

**B5 can remain open** without blocking any of the above.

---

## 10. Honest assessment

The campaign spent considerable effort on **evidence hygiene** — correcting published claims that
were unchecked. Seven such corrections exist. That is a real cost, and it says something about how
the earlier phases were reported: several figures were carried forward rather than measured.

The durable assets are the two implemented contracts, the discovery repairs with regression tests,
and the decision matrix that turns every remaining blocker into a question with a recommended answer.
Nothing in the repository was weakened to show progress.

**The gap is not closeable by more engineering alone.** It is blocked on ownership decisions that
belong to the owner — specifically one output-root grant, one runtime-state contract, and one ruling
on review migration.
