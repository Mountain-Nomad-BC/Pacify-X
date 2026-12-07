# Rev1.xx Day1 — record identity fixed, effect-surface registry republished — 2026-10-30

Continues `REV1XX_DAY1_EFFECT_SURFACE_REPUBLICATION_HANDOFF_2026-10-30.md`.
Gap `PX-OS-1067`.

| | |
|---|---|
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036420` |
| Session | `day1-effect-identity-20261030` — **completed, closed** |
| Checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036421` |
| HEAD | `a4bddfde` |
| Staged / committed | nothing / nothing |

---

## 0. Result

The previous phase **refused** publication because the candidate carried 17 duplicate
record ids. This phase fixed the cause and published.

| | Before | After |
|---|---:|---:|
| Registry records | 1,708 | **1,709** |
| Unique ids | 1,690 | **1,709** |
| Duplicate ids | **18** | **0** |
| Registry stale? | yes | **no** |
| Non-producer gate errors | 1 (+ dup-detection) | **0** |
| Producer-classification errors | 329 | 329 (unchanged) |
| Census (discovered/resolved/unresolved) | 379 / 179 / 200 | **379 / 179 / 200** |

The registry is now correct and reproducible. The remaining 329 errors are *not* registry
defects — they are 200 producers that still lack a source-backed custody classification.

---

## 1. The defect

Identity was `sha256("path:line:col:call")`. A chained call:

```python
value.replace('a', 'b').replace('c', 'd')   # runtime/contracts.py:94
```

produces **two distinct `ast.Call` nodes with the same `lineno` and `col_offset`**, so both
hashed to one id. Two ownership records shared a single identity.

It was **pre-existing**: the published image had 1,708 records and 1,690 unique ids. The
previous phase's candidate simply reproduced it faithfully — which is why publication was
refused rather than attempted.

## 2. The fix

`runtime/effect_surface.py`:

- The locator keeps its meaning and gains a **deterministic per-file occurrence ordinal**.
  First occurrence keeps the bare locator; later ones append `#n` before hashing.
- Ordinal order is `ast.walk` (breadth-first) order — stable for identical bytes on a
  supported interpreter — so **existing ids for non-colliding sites are unchanged**. The
  registry diff is therefore confined to the collided sites, not a wholesale re-id.
- `validate_effect_surfaces` now reports duplicate ids in **both** current discovery and the
  published image, so this class can never pass silently again.

That guard is what caught the legacy corruption immediately after it was written: the gate
reported the published registry's 17 collisions before republication cleared them.

## 3. Files changed

| File | Change |
|---|---|
| `runtime/effect_surface.py` | occurrence ordinal + duplicate-id validation |
| `registry/effect_surface_ownership.json` | republished (1,709 records, unique ids) |
| `tests/test_effect_surface.py` | 3 new regressions |

## 4. Tests

```
python -m pytest -q -p no:cacheprovider \
  tests/test_declared_output_target.py \
  tests/test_custody_reconciliation.py \
  tests/test_effect_surface.py
→ 37 passed, 1 failed
```

New: `test_chained_calls_on_one_line_receive_distinct_identities`,
`test_effect_identity_is_deterministic_across_runs`,
`test_duplicate_published_ids_are_reported`.

The single failure is `test_every_executable_effect_surface_is_owned_and_bounded`, failing
on **producer-classification findings only**. Verified separately: zero non-producer
errors, zero stale-registry errors, zero duplicate-id errors, zero policy-reference errors.

## 5. Post-publication verification

| Check | Result |
|---|---|
| Registry matches live discovery | ✅ exact |
| Deterministic across two runs | ✅ |
| Structural policy index | ✅ `[]` |
| Producer census unchanged | ✅ 379 / 179 / 200 |
| No classification changed | ✅ |
| No guard weakened, no forced acceptance | ✅ |

## 6. Still open

1. **200 producers** have no source-backed custody classification. This is evidence work —
   each needs an owner, a lifecycle, or a proven exemption — not registry work.
2. **The producer registry remains refused** while those 200 are unresolved. That is the
   correct fail-closed behaviour, not a defect.
3. Gate reports **329 producer errors**. Do not read this as a regression: it is the same
   population as before, now no longer masked by a stale and identity-corrupted registry.

## 7. Next authorized work

Producer-custody evidence: the 191 "no classification" and 98 "stale fingerprint" cases are
the mass. Each needs a citation from existing architecture (`resource_lifecycle`, a
registered reclamation owner, a validated self root, or the `declared_output_target`
predicate). Anything that cannot be cited stays unresolved.
