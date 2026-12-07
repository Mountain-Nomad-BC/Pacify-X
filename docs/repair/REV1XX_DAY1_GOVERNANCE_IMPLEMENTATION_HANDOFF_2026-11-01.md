# Rev1.xx Day1 — governance implementation — 2026-11-01

Continues `REV1XX_DAY1_GOVERNANCE_DECISIONS_HANDOFF_2026-11-01.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing staged, committed, pushed, merged or reset |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036450` |
| Decisions recorded | **B1 `…036451` · B3 `…036452` · B6 `…036453`** |
| **B4** | **escalated — not executed** |
| B2 · B5 · B7 · B8 | **open, unchanged** |
| Reviews approved | **0** |
| Producers classified | **0** |
| Registries republished | **none** |
| Verdict | **partial / blocked** |

---

## 1. B4 escalation (unchanged)

The approved Option 2 *withdraws* review standing; it does not migrate a representation. The
instruction's requirement to preserve identities and keep an old-to-new mapping cannot be met under
it. Escalated before any review record was touched. `registry/incomplete_finding_reviews.json` is
unmodified.

---

## 2. B1 — review-evidence contract accepted and implemented

**Recorded** as annotation `…036451` — governance acceptance, kept distinct from review approval
(no review written by that event).

**Implemented**: `runtime/review_evidence.py` + `tests/test_review_evidence.py` (12 tests).

| Contract term | Enforced by |
|---|---|
| Mandatory body fingerprint | `validate` rejects missing or short `body_sha256` |
| Named authority | `authority.kind` + required non-empty `reference` |
| Automated cannot assert intent | `protocol_contract` + `kind: automated` raises |
| Supersession | `review_id` excludes `recorded`/`retired`; retirement preserves identity |
| Additive retirement | `retire` preserves every other field; double-retire rejected |
| Fail-closed staleness | `is_current` returns False for retired, missing or mismatched |
| Deterministic identity | canonical JSON over the decision body only |

**The nine pending reviews were not approved.** Each still needs its own evidence and a named
authority; that is their own admission, not this one.

---

## 3. B3 — legacy project record retained

**Recorded** as annotation `…036452`.

**Evidence** (`docs/repair/evidence/day1-b3-references.json`): **9 tracked references, zero from
Python source.**

| Reference | Kind |
|---|---|
| `evidence/release-runs/rel-0.6.2-…/product-manifest.json` | release evidence |
| `.engineering-bootstrap/adoption-plan.json` | historical reference |
| `.engineering-bootstrap/commissioning-receipt.json` | historical reference |
| `.engineering-bootstrap/commissioning-history/50b29713….json` | historical reference |
| `docs/architecture/data/source_exclusions.json` | architectural inventory |
| `docs/architecture/reference/graph_baseline_evidence-map.json` | architectural inventory |
| `docs/repair/evidence/resume8-reconciliation-inventory.json` | audit artifact |
| `docs/repair/evidence/resume8-reconciliation-inventory-bounded.json` | audit artifact |
| `docs/repair/evidence/merge-2026-10-28/…conflicted.txt` | audit artifact |

**No active runtime dependency**: `git grep` across `*.py` returns nothing, so no module reads it.
Both records untouched; duplicate detection unchanged.

**The structural finding is NOT resolved.** The retention clause governs preserved history; it does
not declare a byte-identical pair an accepted reviewed projection. Closing it would need an
explicit reviewed-pair classification, which requires B4's contract work.

---

## 4. B6 — output-root contract accepted, implementation built, pilot empty

**Recorded** as annotation `…036453`.

**Implemented**: `runtime/output_roots.py` + `tests/test_output_roots.py` (16 tests) and
`registry/producer_output_roots.json` created as an **empty, valid** registry, per the contract's
"empty is a valid starting state".

All ten revocation points are enforced:

| # | Point | Function |
|---|---|---|
| 1 | Who can grant | `register` requires owner + granting reference |
| 2 | Who can revoke, naming the grant | `revoke(producer, root)` — not root alone |
| 3 | Identity binding | `(producer, root, source_sha256)` matched exactly |
| 4 | Expiry ≠ revocation | `grant_expired` vs `grant_revoked` |
| 5 | Active writes | resolution is per-write, not at import |
| 6 | Queued/retrying | same per-write path |
| 7 | Transfer | revoke then a new grant record |
| 8 | No deletion authority | `validate_registry` rejects `deletion_authorized` |
| 9 | Replay cites revocation | `reason == "grant_revoked"`, record retained |
| 10 | Conflicts fail closed | two active grants for one producer is an error |

### The pilot is empty, and that is the correct outcome

Your instruction named six generators. Evaluated **individually** against the accepted predicate:

| Producer | Verdict | Blocking term |
|---|---|---|
| `scripts/quarantine_paths.py` | **eligible** | — |
| `scripts/rollout/compare_trees.py` | **eligible** | — |
| `scripts/certify_capability_queries.py` | **not eligible** | defaulted `--root` |
| `scripts/inventory/build_partition_campaign_report.py` | **not eligible** | defaulted `--output` |
| `scripts/pipeline_common.py` | **not eligible** | no containment guard before the write |
| `scripts/build_specialty_map.py` | **not eligible** | no containment guard before the write |

**Neither eligible producer was registered.** Registration needs an owner to name the root, its
retention class and the granting authority — and no such grant exists. Creating one myself would be
the "producer establishes its own authority" failure the contract exists to prevent.

**The contract says so explicitly**: acceptance is not classification, and each producer needs its
own authority.

---

## 5. Census — actual, and different from the baseline

| | Baseline | Now | Δ |
|---|---:|---:|---|
| Producers | 377 | **378** | **+1** |
| Resolved | 214 | 214 | 0 |
| Unresolved | 163 | **164** | **+1** |
| Records | 1709 | **1712** | **+3** |
| Custody findings | 298 | **299** | **+1** |
| Structural errors | 21 | 21 | 0 |

**This drift is mine.** `runtime/review_evidence.py`, `runtime/output_roots.py` and
`tests/test_review_evidence.py` are new Python files, and discovery inventories them. Two contain
file writes, so one more unresolved producer exists and one more custody finding is reported.

I am reporting it rather than tuning it away: the gate is correctly noticing new mutating code. No
suppression was applied.

---

## 6. Validation

| Suite | Result |
|---|---:|
| `test_review_evidence.py` | 12 passed |
| `test_output_roots.py` | 16 passed |
| custody, declared-output, structural-reconciliation, effect-surface, ledger, publication-guard, guarded-projection | passed |
| `test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded` | **1 failed — expected gate** |
| `test_structural_integrity.py` | **5 failed — pre-existing** |
| **Total** | **225 passed, 6 failed** |

All six failures are pre-existing and documented separately:

1. `test_every_executable_effect_surface_is_owned_and_bounded` — the custody gate (stale registry +
   unresolved producers).
2–6. `test_structural_integrity.py` — the stale `_digest_file` expectation (source no longer exists)
   and the four owner-blocked structural items.

**Newly introduced failures: none.** 28 new tests pass and no previously passing test regressed.

---

## 7. Files changed

| File | Change |
|---|---|
| `runtime/review_evidence.py` | **new** — versioned review-evidence schema |
| `runtime/output_roots.py` | **new** — grants, containment, ten revocation points |
| `registry/producer_output_roots.json` | **new** — empty valid registry |
| `tests/test_review_evidence.py` | **new** — 12 tests |
| `tests/test_output_roots.py` | **new** — 16 tests |
| `docs/repair/evidence/day1-*.json` | approvals, references, pilot evidence |

Untouched: `registry/incomplete_finding_reviews.json`, `registry/mutating_producers.json`,
`registry/effect_surface_ownership.json`, both project records, every producer classification.

---

## 8. Remaining blockers

| ID | Status | Exact requirement |
|---|---|---|
| **B2** | open | Provider path: deferred or refused by design |
| **B4** | **escalated** | Option 2 as written (withdraw standing) vs Option 1 mechanics (preserve identity) |
| **B5** | open | ADR-only vs ADR-plus-policy; whether circular populations *fail* the gate |
| **B6 pilot** | **empty** | An owner grant naming root, retention class and granting authority for a specific producer |
| **B7** | open | Four runtime-state ownership questions |
| **B8** | derived | 164; not a task |

---

## 9. What this phase did not do

No review approved, no producer classified, no grant invented, no rule added to the mutating-producer
registry, no gate weakened, nothing staged or committed. The +1 producer and +1 custody finding from
the new modules are reported, not suppressed.
