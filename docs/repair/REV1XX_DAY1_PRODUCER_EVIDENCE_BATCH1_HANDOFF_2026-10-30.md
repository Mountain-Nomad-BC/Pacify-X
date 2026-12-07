# Rev1.xx Day1 — producer evidence, batch 1 (`.px/skills`) — 2026-10-30

Continues `REV1XX_DAY1_EFFECT_IDENTITY_REPUBLICATION_HANDOFF_2026-10-30.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036424` |
| Session | `day1-producer-evidence-batch1-20261030` — **completed, closed** |
| Checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036425` |
| HEAD | `a4bddfde` |
| Staged / committed | nothing / nothing |

---

## 0. Result

| | Before | After |
|---|---:|---:|
| Resolved producers | 179 | **208** |
| Unresolved producers | 200 | **171** |
| Gate findings | 329 | **301** |
| Structural policy errors | 0 | 0 |

All 29 new resolutions are in one family, each justified by the existing
`declared_output_target/2` predicate. **Nothing was lost, nothing reclassified, and no
change fell outside `.px/skills`.**

The gate still fails — on a now-stale effect-surface registry (source changed), which this
admission does not authorise republishing.

---

## 1. Complete inventory of the 200

`docs/repair/evidence/day1-unresolved-inventory.json` — all 200 producers with effects,
findings, sites, enclosing owner and existing-contract membership.

**Producers ≠ findings.** 200 producers carry **276 findings**:

| Finding combination | Producers |
|---|---:|
| `no_classification` only | 115 |
| `no_classification` + `stale_fingerprint` | 76 |
| `unclassified_by_discovery` | 9 |
| **Total findings** | **276** |

## 2. Why this batch was selected

`.px/skills` is the largest genuinely coherent family: **42 producers**, **zero destructive
sites**, **zero network sites**, all single-purpose CLI writers that read a repository root
and write one report to a caller-named destination. That is one architectural
responsibility, not a filename grouping.

**Outcome: 29 qualified, 13 unresolved.**

The 13 unresolved are recorded with their exact reason, not classified to improve the count:

- 10 write nothing durable at all (their mutation sites are `mkdir`/read-only), so no
  output contract exists to claim,
- 3 have a destination whose origin is not traceable to a caller parameter; they stay
  unresolved and were added to `DECLARED_OUTPUT_PRECEDENCE` so the generated table cannot
  re-promote them.

## 3. Three evaluator defects found — all would have produced wrong answers

Publishing on the strength of the earlier evaluator would have been wrong in both
directions:

1. **CLI destinations were not traced.** `Path(args.out).write_text(...)` yielded the names
   `Path` and `args`; the destination name (`out`) was never consulted. Fixed by binding the
   `parse_args()` container and reading its attributes.
2. **A found CLI origin was overwritten** by a later `origin = None` reassignment — the
   value was computed and discarded.
3. **Bare `.copy()` was treated as a file write.** `list.copy()`/`dict.copy()` are far more
   common than file copies, and discovery records the leaf name, so a **list copy inside a
   sort algorithm** had been credited as a durable write. Removed from `WRITE_CALLS`;
   `shutil.copy` is still admitted.

A fourth, subtler distinction is now explicit and tested: **an option with `default=` is not
caller-directed.** Omitting `--out` then writes a path the program chose for itself, so it
supplies no authorization evidence. Before this rule it qualified by accident.

## 4. Files changed

| File | Change |
|---|---|
| `runtime/declared_output_target.py` | 3 correctness fixes + the `default=` authorization rule |
| `runtime/mutating_producer_custody_reviewed.py` | +29 reconciled entries (source-pinned), +13 precedence |
| `tests/test_declared_output_target.py` | new `default=` authorization test |
| `tests/test_custody_reconciliation.py` | now consults **every** batch evidence file, so an entry cannot exist without the audit that produced it |

## 5. Verification

| Check | Result |
|---|---|
| Gained / lost / changed | **29 / 0 / 0** |
| Gained set == verified qualified set | ✅ identical |
| Changes outside `.px/skills` | **none** |
| Destructive site granted output ownership | **none** (family has zero) |
| Stale label bypasses precedence | **no** — rejected producers return unresolved |
| Duplicate effect-surface identity introduced | **no** |
| Guard weakened | **no** |
| Tests | **38 passed, 1 failed** |
| Structural policy | `[]` |

The single failure is `test_every_executable_effect_surface_is_owned_and_bounded`, failing
on `effect-surface ownership registry is stale` plus the remaining producer findings.
Republishing requires its own admission.

## 6. Remaining architecture gaps

**171 producers remain undecided, and they are not one problem.** No batch was started for
them here because a batch is only defensible when every member shares a verifiable owner;
mixing families would have produced speculative classifications.

The next candidates, by shared responsibility rather than directory:

| Candidate family | Members | Why it needs its own investigation |
|---|---:|---|
| `scripts/` generators | ~31 | Mixed: some write to fixed output paths resolved internally — a genuine ownership question, not a predicate case |
| `runtime/` core modules | ~72 | Mostly self-owned durable state (`registry/`, `.agentic_engineering_os_px/`). Each must cite a lease/intent owner or lifecycle, which for most does not yet exist |
| `runtime/gremlin` + `scripts/rollout` | ~8 | Mixed process/filesystem; need per-file review |

**The `runtime/` group is the architectural gap, not a labelling gap.** Those modules are
the system's own state writers. Declaring them `declared_output_target` would be false, and
`exempt` requires an owner that does not exist. Closing them needs a decision about which
modules own durable runtime state and under which lease — that is a design decision, and it
was deliberately not made here.

## 7. Evidence

| File | Contents |
|---|---|
| `day1-unresolved-inventory.json` | all 200 producers, findings, sites, owner context |
| `day1-batch1-skills-predicate.json` | per-producer verdict, origins, reasons |
| `day1-producer-evidence-batch1.json` | batch record, census diff, tests, remaining gaps |

## 8. Next authorized work

Either **(a)** a batch over `scripts/` generators, where several may share an internal
output-root contract worth establishing as a named policy, or **(b)** the architectural
decision for `runtime/` self-owned state — which will need a new policy artifact, not a
classification batch.
