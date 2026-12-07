# Rev1.xx Day1 — producer evidence, batch 2 (`scripts/`) — WORK IN PROGRESS handoff

**Status: NOT COMPLETE.** The batch is not closed. Two tests fail, the admission is still
open, and the ledger has recorded no checkpoint. This document is a resumption point, not a
completion record. It supersedes nothing; when the batch is finished it should be replaced by
`REV1XX_DAY1_PRODUCER_EVIDENCE_BATCH2_HANDOFF_2026-10-30.md` (the name the instruction asked
for), which does not yet exist.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| Gap | `PX-OS-1067` |
| HEAD | `a4bddfde` (**nothing committed**) |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036427` — **OPEN** |
| Checkpoint | **none recorded** |
| Session close | **not recorded** |
| Interpreter | `.venv-repair\Scripts\python.exe` (the bare `python` launcher is broken on this host) |

---

## 1. Where things stand

| | Baseline (verified) | Now |
|---|---:|---:|
| Effect-surface records | 1710 | 1712 |
| Discovered producers | 379 | **378** |
| Classified | 208 | **214** |
| Unresolved | 171 | **164** |
| Unresolved under `scripts/` | **92** (not ~31) | **85** |
| Gate errors | 301 | **298** |
| Structural policy errors | 0 | 0 |

The baseline was reproduced exactly before any change, so the "before" column is measured,
not assumed. **The Batch 1 handoff's "~31 `scripts/` producers" was wrong by 3×: the real
population is 92.**

Gate findings by cause now: 157 `no_classification`, 98 `stale_fingerprint`,
19 `stale_producer_entry`, 11 `unclassified_by_discovery`, 10 `classification_differs`,
2 `effect_denominator_differs`, 1 `registry_stale`.

**Test suite: 37 passed, 2 failed.**

```
FAILED tests/test_custody_reconciliation.py::test_audited_population_covers_both_reconciled_and_rejected
FAILED tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded
```

The second failure is the expected one (stale registry + remaining unresolved producers) and
is the same failure Batch 1 left behind. The first is real and described in §5.

---

## 2. The `scripts/` population, classified

`docs/repair/evidence/day1-batch2-scripts-predicate.json` — all **123** `scripts/` producers,
evaluated against `declared_output_target/2`.

| Bucket | Count | Meaning |
|---|---:|---|
| **Qualified — A. caller-directed outputs** | **34** | Destination is an argparse output option *without* a default, or a public function parameter; every mutation accounted for |
| B. Internally resolved, governed outputs | 0 | No existing owner/containment/retention contract was found that covers these |
| C. Self-owned persistent state | many | `WORK = parents[1] / ".agentic_engineering_os_px"`, `ROOT / "registry"`, … — no lease/lifecycle owner exists to cite |
| D. Destructive / reclamation | several | `cleanup_python_caches`, `sanitize_tree`, `scrub_external_references`, … — left unresolved, never given output ownership |
| E. Discovery / evaluator ambiguities | 35 producers | See §3; fixed where demonstrable, remaining ones left unresolved |
| F. Missing architectural contracts | — | See §6; ADR **not yet written** |

Of the 34 qualified, **5 were already labelled `declared_output_target`** in the generated
table (so they were failing only on fingerprints); **29 are genuinely newly resolved**.

---

## 3. Defects found and fixed (all fail-closed direction preserved)

### `runtime/effect_surface.py`
1. **Path-expression opens were never inventoried.** `(root / "x").open("w")` and
   `a.joinpath("y").open("w")` were dropped from the census entirely, so a producer could
   write files invisibly. Root cause: `_call_name()` strips a non-name receiver, so the call
   was named exactly `open`, indexed as the builtin, and the *target expression* was read as
   the mode.
2. **Read-mode bound opens were over-reported.** `path.open("rb")` inside a hashing helper
   was recorded as a mutation and then matched to the first real write in the same file.
   Now an explicit `r`/`rb`/`rt` on a bound open is a read.
3. **Bare `copy` removed from `MUTATION_NAMES`.** `list.copy()`/`dict.copy()` were counted as
   file copies.
4. **Reused handle variables lost their writes.** A stream bound once per `with` block lost
   its record on the second block; now a handle write is a write unless *every* binding is
   proven read-only.

### `runtime/declared_output_target.py`
5. **`str.replace` was treated as `os.replace`.** `datetime.now(...).isoformat().replace("+00:00","Z")`
   became a "literal destination" that refuted four producers. Now the receiver must be a
   provable `str` (literal, `str()`, `.decode()`, `.isoformat()`, a `str`-annotated name, a
   segment of `Path.parts`/`.split()`), and both arguments must be str — so a record-shaped
   `record.replace(field, value)` still counts as a mutation.
6. **Non-write sites were silently skipped.** `destination is None` used to `continue`
   unconditionally. Now a `.write()` on a receiver that is neither a handle opened in this
   producer nor a proven str method refutes the producer (`write_receiver_not_proven`).
7. **`_local_origin` stopped at the first matching assignment.** `m = p.name` followed by
   `m = "AGENTS.md"` qualified. Now every assignment must reach the same allowed origin.
8. **Scope selectors were treated as destinations.** `root / "templates" / "x.py"` qualified as
   "caller-directed" because `root` was a parameter. The caller chose a container; the
   program named the file. Destinations with a container parameter joined by **two or more**
   literal segments are now refused, as are defaulted `--root`-style options.
9. **Evaluation was order-dependent.** A module-level `_STR_ANNOTATED_NAMES` cache leaked
   between producers, so one producer's verdict depended on whether another had been
   evaluated first. Now passed as an explicit parameter; verified order-independent.

### `runtime/mutating_producer_registry.py`
10. **Precedence was consulted after the reconciled table**, so a drifted stale entry in the
    reviewed table resolved *ahead of* a rejection. Precedence now decides first. A producer
    with a separately reviewed delegated-publication path is exempted, because that lease is
    established by its call path, not by a stale label.

---

## 4. Files changed (all uncommitted)

| File | Change |
|---|---|
| `runtime/effect_surface.py` | 4 discovery fixes |
| `runtime/declared_output_target.py` | 5 evaluator fixes + scope/nesting rules |
| `runtime/mutating_producer_registry.py` | precedence ordering + delegated-path exemption |
| `runtime/mutating_producer_custody_reviewed.py` | **rebuilt** overlay: 76 reconciled, 160 precedence, `DECLARED_OUTPUT_AUDIT_SOURCE` |
| `tests/test_custody_reconciliation.py` | batch-2 audit registered; two assertions updated |
| `docs/repair/evidence/*` | census, inventory, predicate audit, probes, rebuild scripts |

**`runtime/mutating_producer_custody_reviewed.py` was damaged and rebuilt.** A text-search
slice cut at a boundary that matched inside the block it was selecting, leaving duplicate
entries (notably two conflicting `scripts/pipeline_common.py` entries) and a lost header. It
is now generated by `docs/repair/evidence/day1-batch2-rebuild.py.txt` from `git show HEAD` plus
the three audit files, and reproduces Batch 1 exactly (29 reconciled / 13 precedence).

**Batch 1's overlay was never committed** — HEAD's copy has no reconciled table at all. It was
recovered from `day1-batch1-skills-predicate.json` and its current fingerprints.

---

## 5. The one substantive open failure

`test_audited_population_covers_both_reconciled_and_rejected`:

```
Extra items in the left set:
  'scripts/build_specialty_map.py'
  '.px/skills/data-sort-dry-run-picker/scripts/sort_picker.py'
  'scripts/quarantine_paths.py'
```

These three are in `DECLARED_OUTPUT_PRECEDENCE` but are **not** rejected by the merged audit
set — meaning precedence names them while no audit says they failed. Either they were added by
the earlier (discarded) batch-2 run and the rebuild kept them, or they were rejected by a
batch whose audit file does not cover them. **Decide which, then either add the audit record
or remove the precedence entry.** Do not simply relax the assertion.

Note the test assertion itself was rewritten twice during this session and is currently:

```python
assert rejected <= DECLARED_OUTPUT_PRECEDENCE
assert set(DECLARED_OUTPUT_PRECEDENCE) <= set(reconciliation)
```

Confirm this still expresses the invariant Batch 1 intended before closing.

---

## 6. Missing architectural contracts (no ADR written yet)

The instruction required a separate decision record for a new named output-root policy. **It
documents, but is not written.** Material to put in it:

- **Six or more `scripts/` files delegate writes to the canonical ledger owner**
  (`append_events`, `append_chained_event`) and are **therefore not counted as producers at
  all** — invisible to the custody gate. Confirmed: `apply_typed_control_gap_links.py`,
  `reconcile_operational_card_bindings.py`, `reconcile_operational_card_quality.py`,
  `register_card_control_resolution_review.py`, `reconcile_studio_operation_projections.py`,
  `split_operational_aggregate_cards.py`. This is a **coverage gap in discovery**, arguably
  more serious than the labelling gap.
- **Self-owned `scripts/` state**: `scripts/close_out_gap_dispositions.py`
  (`WORK = parents[1] / ".agentic_engineering_os_px" / "work"`) and similar have no
  containment guard and no lifecycle owner.
- **Delegated-write helpers**: `scripts/pipeline_common.py`'s `write_jsonl` and
  `scripts/build_partition_campaign_report.py`'s `build_report` write to a parameter, but the
  *caller's* provenance is what matters and the evaluator cannot see across files.
- **`scripts/run_release_stage_owner.py`** is a release **owner** that currently reaches a
  `declared_output_target`-shaped classification. It may deserve an owner-specific contract
  rather than an output one.
- The Batch 1 residual question (13 `.px/skills` producers) — 10 `mkdir`/read-only cases look
  like discovery overclassification, not missing ownership. **Unanswered.** That needs a
  follow-on discovery-contract ticket if confirmed; do not change those cases in batch 2.

---

## 7. Remaining work, in order

1. **Resolve §5** — the three precedence-without-audit producers.
2. **Re-run the census** and confirm: previously resolved producers still resolve (Batch 1's
   29 must all still be there), no unrelated producer changed, no destructive site holds an
   output classification, no duplicate effect-surface ids, structural policy still `[]`.
3. **Run the broader suites** — only the three named files were run. At minimum
   `tests/test_structural_integrity.py`, plus anything touching `effect_surface` and
   `mutating_producer`.
4. **Write the ADR** for §6 (owner, authorized root, who grants authority, containment,
   retention, cross-invocation state, enforcement location, positive *and* negative tests,
   interaction with non-overridable policies). **Do not register or implement it.**
5. **Write `REV1XX_DAY1_PRODUCER_EVIDENCE_BATCH2_HANDOFF_2026-10-30.md`** with the per-producer
   evidence, exact before/after census, gate findings by cause, and the registry-staleness
   note (source changed again: 2 new effect-surface records, so republication will differ from
   Batch 1's pending image).
6. **Record a checkpoint** in the ledger (`gap-event:...` checkpoint command).
7. **Close the session** `day1-producer-evidence-batch2-20261030` via the canonical ledger
   workflow (`scripts/operational_gap_ledger.py close-session`), before the admission at
   `2026-11-01T06:06:22Z` expires.
8. **Clean up the probe scripts** in `docs/repair/evidence/*.py.txt` — decide which are
   evidence worth keeping (`day1-batch2-census.py.txt`, `-evaluate.py.txt`, `-rebuild.py.txt`
   are) and which are scratch (`-bisect`, `-population`, `-branchprobe`, `-openprobe`,
   `-mismatch`, `-reconcheck`, `-compare`, `-delta`).

**Do NOT**: republish `registry/effect_surface_ownership.json` or
`registry/mutating_producers.json`, commit, stage, push, or create a new registered policy.

---

## 8. Things worth knowing before you resume

- **The working tree has a large amount of unrelated pre-existing churn.** `git status` is
  noisy; ignore everything outside the files listed in §4.
- **Two mistakes cost a lot of time in this session; both are avoidable:**
  1. Rebuilt the reviewed table by text-searching for a header that also appeared *inside* the
     block being extracted. It silently emitted two overlapping blocks. Use the rebuild script,
     not ad-hoc slicing.
  2. Diagnosed a "missing producers" alarm that was actually a Windows bug in my own probe —
     `Path.relative_to()` yields backslashes, so `p not in disk` was true for every path.
     Compare **posix-relative** keys.
- **`evaluate()` is now sensitive to evaluation order if you reintroduce module-level state.**
  Do not cache per-producer facts on the module.
- **The predicate intentionally refuses more than it used to.** Several producers that Batch 0
  had qualified are now correctly unresolved. That is the point of the hardening, not a
  regression — but confirm each one before you accept it, and say so in the handoff.
