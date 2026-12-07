# Rev1.xx Day1 — `declared_output_target` reviewed-table reconciliation — 2026-10-30

Continues `REV1XX_DAY1_DECLARED_OUTPUT_POLICY_HANDOFF_2026-10-30.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036412` |
| Session | `day1-reviewed-table-reconcile-20261030` — **completed, closed** |
| Checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036413` |
| HEAD | `a4bddfde` |
| Staged / committed | nothing / nothing |

---

## 0. What changed, and the number that matters

The reconciliation **did not increase resolved producers. It reduced them**, and that is
the correct outcome.

| | Before | After |
|---|---:|---:|
| Discovered producers | 379 | 379 |
| Resolved | **275** | **179** |
| Unresolved | **104** | **200** |
| Gate producer errors | 222 | 329 |

**109 producers were demoted.** Each carried a `declared_output_target` label from the
generated table that the predicate rejects. They had counted as resolved only because the
stale label had been accepted without review. Keeping them would have been exactly the
grandfathering the task forbids.

**13 newly resolved**; all **37** predicate-qualified producers now resolve (24 of them
already had, via those stale labels).

---

## 1. Corrected arithmetic (the 239 was wrong)

The brief's 239 = 88 + 151. Those populations **overlap in 16 producers**.

| | |
|---|---:|
| Population A (reconciliation ambiguities) | 88 |
| Population B (generated `declared_output_target` labels) | 151 |
| **Union** | **223** |
| Overlap | 16 |

Per-population verdicts reproduce exactly: A = 13 qualified / 75 unresolved;
B = 25 qualified / 126 unresolved. Union = **37 qualified / 186 unresolved**.

---

## 2. Files changed

| File | Change |
|---|---|
| `runtime/mutating_producer_custody_reviewed.py` | appended `DECLARED_OUTPUT_TARGET_RECONCILED` (37 verified entries, each pinning source sha256 + cited target origin) and `DECLARED_OUTPUT_PRECEDENCE` (the 223 audited producers) |
| `runtime/mutating_producer_registry.py` | reconciled entries take precedence over the generated table; an audited-but-rejected producer **returns unresolved** rather than falling through to a stale label |
| `runtime/declared_output_target.py` | `_call_matches` now binds a site by call **span**, not start line |
| `tests/test_custody_reconciliation.py` | new — 8 invariants |
| `tests/test_declared_output_target.py` | multi-line and create-only cases corrected (2 added, 1 fixed) |

The generated base table is byte-identical; additions are a clearly attributed block.

---

## 3. Why rejection is enforced, not advisory

`DECLARED_OUTPUT_PRECEDENCE` lists every audited producer. If a producer is audited and has
no entry in `DECLARED_OUTPUT_TARGET_RECONCILED`, `default_classification` **returns None**
instead of consulting the generated table. A stale label cannot re-promote it.

## 4. Tests

```
python -m pytest -q -p no:cacheprovider \
  tests/test_declared_output_target.py tests/test_custody_reconciliation.py
→ 22 passed
```

Covered: caller `Path` qualifies; governed temp region qualifies; self-owned state, literal
destination, unknown helper, unguarded `self.root` do not; **any uncovered mutation refutes
the whole producer**; destructive sites are never covered; a rejected producer is not
re-promoted by the generated table; every reconciled entry pins current bytes; unrelated
classifications untouched.

`tests/test_effect_surface.py` still fails on its one node — see §5.

## 5. Remaining blockers

1. **329 gate errors** = 200 unresolved producers + `effect-surface ownership registry is
   stale`. Republication is **outside this admission** and needs its own.
2. **109 demoted producers** now need real evidence or an architectural decision. They are
   *unproven*, not merely unlabelled — that is the honest state.
3. Discovery limitation, documented not worked around: discovery attributes a mutation site
   to its outermost mutation-shaped call text, so nested value-producing calls appear under
   the enclosing site. The evaluator treats only destination calls as evidence.

## 6. Corrections I made to my own work

- My first ordering put reconciled entries **after** the generated table, so 24 rejected
  producers still resolved via stale labels. Caught by the census diff (`gained: 13` when I
  expected 37), fixed by precedence.
- My multi-line test asserted `open(path,'w')` proves a durable output. It does not — a
  file creation is not a write contract. Test corrected and the semantic pinned by a new
  negative test.
- `_call_matches` matched only a call's start line, which mis-bound multi-line sites.

## 7. Structural policy

`_policy_errors → []`. No guard, policy, ownership boundary or certification requirement
was weakened. No registry published, no fingerprint renewed.

## 8. Next authorized work

Republish `registry/effect_surface_ownership.json` under its own admission, then assess the
200 unresolved producers against evidence that does not yet exist.
