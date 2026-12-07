# Rev1.xx Day1 — producer evidence, batch 2 (`scripts/`) — 2026-10-30

Continues `REV1XX_DAY1_PRODUCER_EVIDENCE_BATCH1_HANDOFF_2026-10-30.md`. Gap `PX-OS-1067`.
Replaces the work-in-progress handoff `REV1XX_DAY1_PRODUCER_EVIDENCE_BATCH2_WIP_HANDOFF_2026-10-31.md`
(kept on disk as the session's own history; it says "NOT COMPLETE", which is no longer true).

| | |
|---|---|
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036427` |
| Session | `day1-producer-evidence-batch2-20261030` — **completed, closed** |
| Checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036428` |
| Session close | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036429` |
| Ledger | `validate` → `"valid": true` |
| HEAD | `a4bddfde` |
| Staged / committed / pushed | nothing / nothing / nothing |
| Republished | nothing (`registry/effect_surface_ownership.json`, `registry/mutating_producers.json` untouched) |
| New registered policy | none (the ADR is documentation only) |

---

## 0. Result

| | Baseline (measured) | Batch 1 close | **Batch 2 close** |
|---|---:|---:|---:|
| Effect-surface records | 1710 | 1712 | 1712 |
| Discovered producers | 379 | 378 | 378 |
| Classified | 208 | 208 | **214** |
| Unresolved | 171 | 171 | **164** |
| Unresolved under `scripts/` | 92 | 92 | **85** |
| Gate errors | 301 | 301 | **298** |
| Structural policy errors | 0 | 0 | 0 |

All 6 net new resolutions are the audited `scripts/` producers this batch qualified; the
`scripts/` unresolved count fell by exactly 7 because `run_release_candidate_dry.py` is both
newly qualified and newly discovered by the corrected discovery (net −1 producer, −7
unresolved). Batch 1's 29 `.px/skills` resolutions all still resolve (§4).

**The batch's defensible claim is 34, not 6.** 28 of the 34 qualified `scripts/` producers were
already labelled `declared_output_target` in the generated table; that label was a guess from
batch 0, reviewed nowhere. Batch 2 is the first time they were evaluated by the predicate. The
census records the provenance of every overlay entry
(`declared_output_target_by_audit`): 13 from batch 0, 29 from batch 1, 34 from batch 2.

### Test state

| Suite | Result |
|---|---|
| `test_custody_reconciliation.py` + `test_declared_output_target.py` + `test_publication_custody_guard.py` | **44 passed** (was 1 failed) |
| `test_effect_surface.py`, `test_guarded_projection_callers.py` | all passed except the expected gate failure below |
| `test_structural_integrity.py` | **13 failed — environmental, not regression** (§5) |
| `test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded` | **1 failed — expected** (stale registry + 164 unresolved) |

Every remaining failure is explained below and none is caused by this batch. `test_structural_integrity.py`
was never run in batch 1 or in this session before today; see §5 before treating it as a
regression.

---

## 1. §5 of the WIP handoff, resolved

**The alarm was a merge bug in the reconstruction test — and so was the assertion that hid it.**

`test_custody_reconciliation._reconciliation()` merged the three audit files in order with
`merged.update(...)`. `day1-batch2-scripts-predicate.json` is a flat `{path: verdict}`, so **every**
`scripts/` producer was present in it — including producers that batch 0 had already judged,
carrying batch 0's verdict verbatim. When the merge reached batch 2 those rows overwrote batch 0.

Batch 0 writes `verdict: "qualified"` only in cases it examined in depth; its default for the
rest is `unresolved` with `reasons: []` and no `origins`. So the merge reported:

| Producer | Batch 0 verdict | Batch 2 verdict | Merged (WRONG) |
|---|---|---|---|
| `scripts/build_specialty_map.py` | `qualified` | `qualified` | **`unresolved`** |
| `scripts/certify_capability_queries.py` | `qualified` | `qualified` | **`unresolved`** |
| `scripts/quarantine_paths.py` | `qualified` | `qualified` | **`unresolved`** |
| `.px/skills/data-sort-dry-run-picker/scripts/sort_picker.py` | not audited | not in file | **`unresolved`** (from batch 1) |

The overlay was right; the test disagreed with it. The rebuild had already fixed exactly this
for its own input — it filters batch-2 rows on `audited_by` — but the test did not.

I did **not** relax the assertion. The last line of the WIP handoff's version,

```python
assert frozenset(DECLARED_OUTPUT_TARGET_RECONCILED) <= DECLARED_OUTPUT_PRECEDENCE
```

was a freshly invented assertion with **no audit behind it**, and it is false by construction: a
qualified producer must *not* be withheld, or it would be refused by its own entry (the rebuild
comments say so explicitly). It was deleted. The two-sided invariant Batch 1 intended is now
stated and tested:

```python
assert rejected <= DECLARED_OUTPUT_PRECEDENCE                              # every rejection is withheld
assert set(DECLARED_OUTPUT_PRECEDENCE) <= set(reconciliation)             # every withheld producer has an audit
assert frozenset(DECLARED_OUTPUT_TARGET_RECONCILED) <= set(reconciliation)  # every resolved producer has an audit
```

`_reconciliation()` is unchanged in substance — the overlay is equal to the current predicate,
so a later audit's row *should* win. What was wrong was batch 2 masquerading as an audit of
producers it never judged.

### Why batch 2's file contains producers batch 2 did not judge

`day1-batch2-evaluate.py.txt` evaluates `[p for p in discover_mutating_producers(root) if p.startswith("scripts/")]`
— all 123 live `scripts/` producers — and `day1-batch2-rebuild.py.txt` then *drops* the rows
whose `audited_by` is not this batch before rebuilding. But the evaluator stamps
`audited_by = day1-producer-evidence-batch2` on **every** row it writes, so that filter is a
tautology. The rebuild's supersession logic is therefore inert, and the audit file overstates
the batch's population.

**This did not change any outcome** — all 123 rows agree with the overlay (§4) — but it means
the evidence file, on its own, cannot state what this batch decided. That is now recorded
separately in `day1-batch2-scripts-predicate-decided.json`, written by
`day1-batch2-stamp.py.txt` from the overlay's `DECLARED_OUTPUT_AUDIT_SOURCE`. The residual
defect (an `audited_by` that means "written by this run") is recorded in §6, not papered over.

---

## 2. The `scripts/` population

`docs/repair/evidence/day1-batch2-scripts-predicate.json` — 123 live producers;
`day1-batch2-scripts-predicate-decided.json` — the 123 this batch decided (34 qualified,
89 unresolved).

| Bucket | Count | Meaning |
|---|---:|---|
| **Qualified — caller-directed output** | **34** | Every mutation resolves to a required argparse output option, a public function parameter, or a guarded caller root |
| Newly qualified (were unresolved at batch start) | 6 | `build_specialty_map`, `certify_capability_queries`, `quarantine_paths`, `rollout/compare_trees`, `pipeline_common`, `inventory/build_partition_campaign_report` |
| Previously labelled, first real evaluation | 28 | Generated `declared_output_target` labels inherited from batch 0's guess; all 28 pass the predicate on source |
| Self-owned persistent state | — | `WORK = parents[1] / ".agentic_engineering_os_px"`, `ROOT / "registry"`; no containment, no lifecycle owner (ADR §1.1) |
| Destructive / reclamation | 8 | `archive_project_map_history`, `benchmark_local_models`, `benchmark_model_routes`, `build_release_successor_configs`, `certify_local_model_profiles`, `run_installed_operational_owner`, `run_release_stage_owner`, `verify_release_publication` — none qualified; four are already governed by `operational-evidence-retention.json`, four are not |
| Delegation invisible to discovery | ≥9 | Publish only through `append_events`/`append_chained_event`; **not discovered as producers at all** (ADR §1.2) |
| Missing architectural contract | — | ADR written, **not registered, not implemented** |

**No destructive producer holds an output classification.** Verified against the audit:
`[p for p, row in audit if row["destructive_sites"] and row["verdict"] == "qualified"] == []`
— for batch 2 and for batch 0.

---

## 3. Defects found and fixed

All changes fail closed. Each is a false verdict the previous code produced, in one direction
or the other.

### `runtime/effect_surface.py` — discovery (4)

1. **Path-expression opens were never inventoried.** `(root / "x").open("w")` and
   `a.joinpath("y").open("w")` were dropped from the census, so a producer could write files
   invisibly. `_call_name()` strips a non-name receiver, so the call was named exactly `open`,
   indexed as the builtin, and the *target expression* was read as the mode.
2. **Read-mode bound opens were over-reported.** `path.open("rb")` inside a hashing helper was
   recorded as a mutation and matched to the first real write in the same file. An explicit
   `r`/`rb`/`rt` on a bound open is now a read.
3. **Bare `copy` removed from `MUTATION_NAMES`.** `list.copy()`/`dict.copy()` were counted as
   file copies. `copy2`, `copytree`, `shutil.copy` remain.
4. **Reused handle variables lost their writes.** A stream bound once per `with` block lost its
   record on the second block; a handle write is now a write unless *every* binding is proven
   read-only.

### `runtime/declared_output_target.py` — evaluator (5 + 2 rules)

5. **`str.replace` was treated as `os.replace`.** `datetime.now(...).isoformat().replace("+00:00","Z")`
   became a "literal destination" that refuted four producers. The receiver must now be a
   provable `str` and both arguments str, so a record-shaped `record.replace(field, value)`
   still counts as a mutation.
6. **Non-write sites were silently skipped.** `destination is None` used to `continue`
   unconditionally; now a `.write()` on a receiver that is neither a handle opened in this
   producer nor a proven str method refutes it (`write_receiver_not_proven`).
7. **`_local_origin` stopped at the first matching assignment.** `m = p.name` followed by
   `m = "AGENTS.md"` qualified. Every assignment must now reach the same allowed origin.
8. **Scope selectors were treated as destinations.** `root / "templates" / "x.py"` qualified
   because `root` was a parameter — the caller chose a container, the program named the file.
   A container parameter joined by **two or more** literal segments is now refused, as are
   defaulted `--root`-style options.
9. **Evaluation was order-dependent.** A module-level `_STR_ANNOTATED_NAMES` cache leaked
   between producers. It is now an explicit parameter; order-independence verified.

### `runtime/mutating_producer_registry.py` (1)

10. **Precedence was consulted after the reconciled table**, so a drifted stale entry in the
    generated table resolved *ahead of* a rejection. Precedence now decides first; a producer
    with a separately reviewed delegated-publication path is exempted, because that lease is
    established by its call path, not by a stale label.

### `tests/test_custody_reconciliation.py`

The invariant in §1 — the third assertion replaced, and the merge behaviour documented on the
test that depends on it.

### The predicate now refuses more than it did

Several producers batch 0 had qualified are now correctly unresolved — `run_release_stage_owner.py`
(owner-shaped, ADR §1.4), `sanitize_tree.py`, `cleanup_python_caches.py` (destructive targets
that do not resolve to a caller parameter). Each was checked individually against its source;
none is a regression. Note that `run_release_stage_owner.py` therefore **contradicts** its stale
`REVIEWED_PRODUCER_CUSTODY` entry (`owned_ephemeral_reclamation` with an outdated digest) —
that entry is inert today only because the digest no longer matches, which is the fall-closed
path working, not a resolution.

---

## 4. Verification

| Check | Result |
|---|---|
| Batch 0 resolved producers still resolve | ✅ 13 / 13 |
| Batch 1 resolved producers still resolve | ✅ 29 / 29 |
| Batch 2 resolved producers resolve | ✅ 34 / 34 |
| Gained / lost / changed by batch 2 | 6 / 0 / 0 (net producer count −1 with the discovery fix) |
| Changes outside the audited family | none |
| Destructive site granted output classification | **none** |
| Duplicate effect-surface ids | **none** (1712 ids, 0 duplicates) |
| Stale label bypasses precedence | **no** — rejected producers return `None` |
| Structural policy errors | `[]` |
| Overlay ↔ audit equality | 123 / 123 rows agree |

`docs/repair/evidence/day1-batch2-census.json` — the exact census, the gate findings by cause,
and the per-audit provenance of every overlay entry.

### Gate findings by cause (298)

| Cause | Count |
|---|---:|
| `no_classification` | 157 |
| `stale_fingerprint` | 98 |
| `stale_producer_entry` | 19 |
| `unclassified_by_discovery` | 11 |
| `classification_differs` | 10 |
| `effect_denominator_differs` | 2 |
| `registry_stale` | 1 |

### Registry staleness

`registry/effect_surface_ownership.json` and `registry/mutating_producers.json` are **not**
regenerated. Batch 1 left 2 new effect-surface records pending; this batch's discovery fixes
change the inventory again, so a republication image built now would differ from batch 1's
pending image as well. Republication needs its own admission.

---

## 5. The `test_structural_integrity.py` failures — not caused by this batch

13 failures in that file, all from three causes outside this batch's diff:

1. **`FileNotFoundError: .agentic_engineering_os_px/project-management/state.json`** (7 tests).
   `runtime/structural_integrity.py:1205` reads that path unconditionally. It does not exist,
   and is not tracked in git (`.agentic_engineering_os_px/` has 0 tracked files). The live
   project-management state is at `.engineering-bootstrap/project-management/state.json`.
   `runtime/structural_integrity.py` is **unmodified in this tree**. This affects the
   live-root test and every test that clones the root.
2. **`_exclude_structural_path(".engineering-bootstrap/doctor/wal/committed/…")` is `False`** —
   same unmodified module, a different expected constant.
3. The duplicate-logic assertions (`portable_hash_helpers…`, `digest-adapters`,
   `release_owner_digest…`) are downstream of the same audit call.

This file was **not** part of batch 1's run either (batch 1 reported "38 passed, 1 failed" over
the same three files). It is recorded here as a separate pre-existing failure class. It is
**not** fixed in this batch: `runtime/structural_integrity.py` and that test file are outside
the admission's scope, and repairing a structural audit is not a labelling change.

Evidence: `docs/repair/evidence/day1-batch2-broader-suites.log`.

---

## 6. Files changed (all uncommitted)

| File | Change |
|---|---|
| `runtime/effect_surface.py` | 4 discovery fixes |
| `runtime/declared_output_target.py` | 5 evaluator fixes + scope/nesting rules (new file, untracked) |
| `runtime/mutating_producer_registry.py` | precedence ordering + delegated-path exemption |
| `runtime/mutating_producer_custody_reviewed.py` | rebuilt overlay: 76 reconciled, 160 precedence, `DECLARED_OUTPUT_AUDIT_SOURCE` |
| `tests/test_custody_reconciliation.py` | batch-2 audit registered; invariant restated (untracked — the file is new since HEAD) |
| `tests/test_declared_output_target.py` | new scope-selector and `default=` authorization tests (untracked) |
| `tests/test_publication_custody_guard.py` | direct security tests of the publication guard (untracked; pre-existing in this tree, not written by this batch) |
| `docs/repair/evidence/day1-batch2-*` | census, inventory, predicate audit, decided record, rebuild/stamp/supersession scripts, suite log |
| `docs/adr/ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` | the missing architectural decision (§7), documentation only |

`runtime/mutating_producer_custody_reviewed.py` was damaged earlier in the session and rebuilt
by `day1-batch2-rebuild.py.txt` from `git show HEAD` plus the three audits; it reproduces batch 1
exactly (29 reconciled / 13 precedence). Batch 1's overlay was never committed, so HEAD has no
reconciled table at all.

### Residual defect, recorded not fixed

`day1-batch2-evaluate.py.txt` stamps `audited_by` on every enumerated row, which makes the
rebuild's `audited_by` filter inert (§1). Fixing it means teaching the evaluator the
population boundary — a change with no effect on any verdict today but one that changes what
the evidence file *means*. It is left for whoever owns the next batch, with the decided
population preserved in `day1-batch2-scripts-predicate-decided.json`.

---

## 7. The missing architectural contract

`docs/adr/ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` — **proposed, documentation only**. Not in
`policies/policy_index.json`, not implemented, not evaluated. It covers: owner and authorized
root, who grants authority to whom, enforced containment, retention and the prohibition on
deletion, cross-invocation state, enforcement location, positive *and* negative tests, and its
interaction with the six non-overridable policies it may not widen. It also records the two
gaps this batch found but could not close:

- **discovery cannot see ledger delegation** (≥9 `scripts/` producers publish exclusively
  through `runtime.operational_gap_ledger.append_events` and are not producers at all);
- **owner-shaped producers** (`run_release_stage_owner.py`) need owner custody, not output
  custody.

The Batch 1 residual (13 `.px/skills` producers, 10 `mkdir`/read-only) is still unanswered and
**not changed** here; it needs a discovery-contract ticket.

---

## 8. Evidence

| File | Contents |
|---|---|
| `day1-batch2-census.json` | exact census, gate causes, classification reasons, per-audit overlay provenance |
| `day1-batch2-scripts-inventory.json` | all `scripts/` producers: effects, sites, destructive/process/network counts, existing entries |
| `day1-batch2-scripts-predicate.json` | per-producer verdict, origins, unresolved targets, destructive sites, authorization boundary |
| `day1-batch2-scripts-predicate-decided.json` | the producers this batch decided (34 qualified / 89 unresolved) |
| `day1-batch2-broader-suites.log` | the broader suite run, all failures attributed |
| `day1-batch2-census.py.txt`, `-inventory.py.txt`, `-evaluate.py.txt`, `-rebuild.py.txt`, `-stamp.py.txt` | the scripts that produce the above |
| `day1-batch2-supersession.py.txt`, `-auditsource.py.txt` | the diagnostics that attributed §1 |

Seventeen scratch probes from the WIP session were removed; they are reproducible from the
five producer scripts above and the two diagnostics.

---

## 9. Next authorized work

1. The ADR's §7 sequencing, if the owner grants it: discovery coverage first, then the root
   registry, then the predicate.
2. Repair `runtime/structural_integrity.py`'s project-management state path — a separate
   admission; it currently makes 13 tests fail for reasons unrelated to custody.
3. Fix the evaluator's population stamp (§6).
4. Republication of both registries, under its own admission, once unresolved is zero.
