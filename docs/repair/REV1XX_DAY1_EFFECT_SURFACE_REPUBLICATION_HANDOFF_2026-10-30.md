# Rev1.xx Day1 — effect-surface republication: **refused, correctly** — 2026-10-30

Continues `REV1XX_DAY1_REVIEWED_TABLE_RECONCILE_HANDOFF_2026-10-30.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036416` |
| Session | `day1-effect-surface-republication-20261030` — **completed, closed** |
| Checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036417` |
| HEAD | `a4bddfde` (unchanged) |
| Staged / committed | nothing / nothing |
| Registry published | **NO** |
| Files changed | **none** (diagnosis and candidate only) |

---

## 0. Outcome first

**Publication was withheld.** Not because a guard blocked it — because candidate
validation found a **pre-existing identity defect** that publishing would have copied
forward. Under §5/§6 this is the correct governed outcome.

The publisher would *not* have stopped it. That matters: had I published on the strength
of the guard, the registry would now carry 17 corrupted identities and the gate would
have gone green while the data was wrong.

---

## 1. Baseline reproduced exactly

| Metric | Handoff | Live | Match |
|---|---:|---:|:--:|
| Discovered producers | 379 | 379 | ✅ |
| Resolved | 179 | 179 | ✅ |
| Unresolved | 200 | 200 | ✅ |
| Reconciled entries | 37 | 37 | ✅ |
| Audited union | 223 | 223 | ✅ |
| Gate producer errors | 329 | 329 | ✅ |
| Structural policy errors | 0 | 0 | ✅ |
| Fingerprint mismatches (37 entries) | 0 | 0 | ✅ |

All 37 reconciled entries still pin their exact source bytes.

---

## 2. Why the registry is stale — one cause, not four

A **discovery census delta**, exactly two records:

| Change | Record |
|---|---|
| **Added** | `runtime/secure_publish.py:199` `open` (from the recoverable-reclamation work) |
| **Shifted** | `runtime/mutating_producer_registry.py` `publish_guarded_registry_projection` **line 360 → 382** — my own precedence wiring added 22 lines above it |

The second is self-inflicted and purely positional: same code, new line number, and line
is identity-bearing. No classification, ownership, schema or fingerprint cause contributes.

---

## 3. The 329 errors are 329 producers across six causes

| Category | Count |
|---|---:|
| A — no source-backed classification | 191 |
| B — stale source fingerprint | 98 |
| C — classification differs from published | 10 |
| D — effect denominator differs from discovery | 1 |
| F — unclassified by discovery | 11 |
| H — stale producer entry | 18 |

No producer appears twice. Treating 329 as "329 distinct problems of one kind" would have
been wrong; treating it as fewer than 329 producers would also have been wrong.

---

## 4. Candidate generated, deterministic, and defective

Generated twice from identical inputs: **byte-identical** (`deterministic: true`).
1,709 records (published: 1,708) — one added, one shifted, zero semantic changes.

**17 duplicate record ids.** Proven cause:

```
runtime/contracts.py:94   two distinct chained calls
                          both reported as line=94, col_offset=15
id = sha256("path:line:col:call")  →  identical id for different sites
```

`a.replace(x).replace(y)` — both `.replace` calls share line **and** column.

**This is pre-existing, not introduced:** the published image has 1,708 records and only
**1,690 unique ids** — the same 17 collisions. The candidate reproduces them faithfully.

There is **no duplicate-id guard** in discovery, in candidate validation, or in the
publisher. `test_effect_surface.py` contains no uniqueness assertion.

---

## 5. Publication decision and its justification

Refused, and recorded as such:

- Publishing would write 1,709 records carrying the same 17 collisions as if they were
  distinct ownership records — corrupting an ownership registry to make a gate quiet.
- The shifted stem entry would also be recorded as a *new* identity rather than an update.
- Fixing it means changing record identity derivation — **discovery architecture**, which
  §8 withholds from this admission.

The canonical **producer** publisher separately refuses outright while any producer is
unclassified (`publish_registry` raises). The **effect-surface** publisher records
discovery verbatim and performs no duplicate check. Both facts are recorded.

---

## 6. Verification

- Baseline: reproduced, §1
- Determinism: two identical builds, matching sha256
- Candidate diff: 1 added, 1 shifted, 0 semantic changes, 17 duplicate ids
- No producer falsely promoted; 200 remain unresolved
- No guard weakened, no forced acceptance, no manual fingerprint renewal
- Structural policy: `_policy_errors → []`
- Registry: **unchanged on disk**

Post-publication tests were not run because no publication occurred; they would prove
nothing about an unpublished candidate.

---

## 7. Follow-ons (each needs its own admission)

1. **Unique record identity** — include an occurrence ordinal or the call span in the id so
   chained calls cannot collide. Discovery architecture change.
2. **Duplicate-id guard** in candidate validation *and* in the publisher, so this class of
   defect can never again pass silently.
3. **Republish** the effect-surface registry once identity is fixed — only then is a
   candidate diff meaningful.
4. **200 unresolved producers** remain unproven; outside every admission taken so far.

---

## 8. Evidence

| File | Contents |
|---|---|
| `day1-republication-baseline.json` | reproduced census, fingerprints, structural result |
| `day1-republication-diagnosis.json` | record-level delta and the 329-error breakdown |
| `day1-republication-error-taxonomy.json` | the six categories with their producers |
| `day1-republication-candidate.json` | determinism, diff, duplicate ids, policy/timeout checks |
| `day1-effect-surface-republication-verification.json` | decision, justification, follow-ons |
| `.tmp/day1-startup-custody-20261029/candidate/candidate-{1,2}.json` | the preserved candidate |
