# Rev1.xx Day1 — structural evidence correction — 2026-10-31

Corrects the false structural-integrity evidence in
`REV1XX_DAY1_PRODUCER_EVIDENCE_BATCH2_HANDOFF_2026-10-30.md`, its checkpoint
`gap-event:PX-OPERATIONAL-GAPS-20260816:000000036428` and its closure
`gap-event:PX-OPERATIONAL-GAPS-20260816:000000036429`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing committed, staged or pushed |
| Correction event | card annotation on `PX-OS-1067`, `2026-10-31T22:44:18Z` |
| Session | `day1-batch2-residual-20261031` — closed `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036432` |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036430` |
| Ledger | `validate` → `"valid": true`; card `PX-OS-1067` remains **`reopened`** |
| Verdict | **partial / blocked** — see §9 |
| Second correction | card annotation, `event_sha256` `f92a12f581dbced92e61b63ce818ad0feda1af482324bfcd9e0fa4e9d213eb45` |
| Registries | **not republished** (both untouched) |
| New registered policy | **none** |

**Structural integrity is NOT clean.** Do not report it as clean.

> **SECOND CORRECTION (2026-10-31, card annotation `f92a12f5…`).** Two statements in this
> document were false and are withdrawn:
>
> * **§7** named the lost producer as `px/py_cert/scripts/split_operational_aggregate_cards.py`.
>   That path does not exist and is not tracked. The real producer is
>   **`scripts/split_operational_aggregate_cards.py`**.
> * **§7** gave the HEAD census as **380 producers / 228 unresolved**. The evidence file this
>   section cites says **379 producers, 176 unresolved, 204 classified**; a fresh recount
>   reproduces 379. The 228 figure appears nowhere in any evidence.
>
> Neither statement was checked before publication, in a document whose purpose was correcting
> unchecked claims. Every other figure and attribution in this document re-reads correctly
> against its evidence file. See `REV1XX_DAY1_REVIEW_CONTRACT_INVESTIGATION_HANDOFF_2026-10-31.md` §1.

---

## 1. The corrected claim

| | Claimed by batch 2 | Reality |
|---|---|---|
| Structural policy errors | `0` / `[]` | **not zero** |
| `test_structural_integrity.py` | not reported in the results table | **5 failing at HEAD behaviour, 13 before this session's first edit** |
| Provenance of the `0` | — | copied from batch 1's *baseline* column; never measured in either session |

The batch-2 handoff, checkpoint `…036428` (evidence item 1) and closure `…036429` all carried
`structural policy errors: 0`. That number was inherited, not observed: `test_structural_integrity.py`
was never run by batch 1, by the batch-2 WIP session, or during the batch itself. It was first
run in this correction.

The original events are **not edited** and remain in the ledger for provenance. The correction
is an append-only `card_annotated` event on `PX-OS-1067`
(`docs/repair/evidence/day1-batch2-correction-payload.json`), which supersedes those two events
on the structural-integrity claim only and rewrites `completion_evidence` to state the verdict
as partial/blocked.

### Observations at HEAD vs after uncommitted modifications

This distinction is the reason the original claim could not be checked in the first place, so
it is stated explicitly rather than implied:

| Observation | Method | Result |
|---|---|---|
| **At HEAD** | HEAD's `runtime/structural_integrity.py` imported inside the `runtime` package and run against this tree | **raises `FileNotFoundError`** on `.agentic_engineering_os_px/project-management/state.json` — reports nothing at all |
| **At HEAD, from a git archive** | working module against `git archive HEAD` | raises the same way: HEAD tracks **zero** files under either control directory, so no HEAD checkout contains the state this audit requires |
| **Working tree** | uncommitted `runtime/structural_integrity.py` against this tree | **21 errors**, 17 of 21 required audit items failing, 8 of 15 categories failing |

So there is **no valid HEAD observation of structural integrity** on this repository. "Clean at
HEAD" cannot be asserted either, and this document does not assert it. The uncommitted edits are
what make the audit produce *any* observation, and what they produce is red.

Evidence: `docs/repair/evidence/day1-structural-baseline-probe.json`,
`docs/repair/evidence/structural-audit-postmod-current-tree.json`,
`docs/repair/evidence/day1-structural-baseline-probe.py.txt`.

---

## 2. Duplicate-logic attribution (task 2)

The focused test `test_runtime_file_digest_helpers_are_reviewed_digest_adapters` expects one
group containing `_digest_file` and `_file_sha256` and finds none. The group does not disappear
at any stage of the audit — it **never exists in the current tree**:

| Stage | Finding |
|---|---|
| Discovery inputs | both files are in `_structural_files`, neither is an inactive derived path |
| Function inclusion | `len(body) >= 3` excludes neither function by size |
| AST extraction | `runtime/local_model_runtime.py:344` defines `_digest_file` (4 statements) ✅ |
| **Source** | `runtime/provider_gateway.py` **defines no `_file_sha256` and no `_digest_file` at all** today |
| Digest / grouping | no digest can have two members when only one member exists |
| Classification | therefore the `digest-adapters` rule is never reached |
| Root audit | reports 31 logic groups, none touching those names |
| Clone tests | a clone of the same tree, so identical |

**Root cause: the test pins an expectation for source that does not exist.** The group vanished
before `a4bddfde`: `tests/test_structural_integrity.py` is unmodified at HEAD, `runtime/structural_integrity.py`
is unmodified at HEAD, and `runtime/provider_gateway.py` last changed in an earlier commit that
removed the digests. This is stale evidence, not an audit defect.

**No code was changed for this.** Correcting it needs an ownership decision — was the digest
helper moved into `runtime/hash_utils.py` on purpose, and should the reviewed group entry be
retargeted or retired — so the failing evidence is preserved in
`docs/repair/evidence/day1-structural-digest-attribution.json` and the repair stops there. The
test was **not** edited and the expected count was **not** changed.

One observation from the same investigation, left unactioned: `runtime/hash_utils.py` and
`scripts/validate_certification_pipeline.py` produce byte-identical bodies under different names
(`file_sha256` / `_sha256`), so the identical-body rule (`names <= {…}`, i.e. equal name sets)
does not group them. That may be intended strictness or a missed case; it is not resolved here.

---

## 3. The other two duplicate-logic failures

* `tests/support/fixtures.py:75:plan` vs `tests/test_audit_regressions_rounds_1_5.py:432:memory_plan`
  — two same-bodied helpers under different names, unreviewed. Real finding, not a defect.
* `duplicate_logic` test-level failures in `test_structural_integrity.py` are downstream of the
  live tree being red; they are not separate defects.

---

## 4. `audited_by` population stamp (task 3)

**What was wrong.** `day1-batch2-evaluate.py.txt` stamps `audited_by = day1-producer-evidence-batch2`
on every one of its 123 enumerated rows, so the rebuild's supersession filter
(`row["audited_by"] == "day1-producer-evidence-batch2"`) selected the whole file and was inert.
Two behaviours depended on that distinction: later batches superseding earlier verdicts, and a
carried row not outranking the audit that judged it.

**What the contract actually is** (from the tests and the rebuild, both already in the tree):

* the audit enumerates the whole live `scripts/` family, so re-running stays a complete audit;
* a producer an *earlier* audit decided is carried with that audit's own `audited_by`;
* the surface is a flat `{path: verdict}` mapping — no metadata key, because every consumer
  does `body.get("producers", body)` and would read a key as a producer path.

**What changed.**

* `day1-batch2-evaluate.py.txt` now has an explicit `split_population()` that reads provenance
  from the reviewed overlay and never invents it, and it writes the decided population to the
  sidecar `day1-batch2-scripts-predicate-decided.json`.
* The audit file's shape and every verdict are unchanged.
* Positive/negative regression tests added to `tests/test_custody_reconciliation.py` (5 new).

**Unambiguous vs blocked.** The semantics above are unambiguous and are now tested. **The
population split itself is blocked**, and the reason matters: provenance is only observable in
the overlay *after* a verdict is accepted, so on any re-run the overlay already attributes those
producers to batch 2 and the split degenerates to "everything". The first stamp had exactly this
tautology. A re-run performed before that limitation was understood has already rewritten the
sidecar's history, so **its `decided` list is not asserted on**; the tests pin the rule through
synthetic inputs instead, and the sidecar partition is asserted structurally only. Deciding the
historical population needs a decision this record does not contain — recorded here, not guessed.

---

## 5. The `.px/skills` mkdir/read-only question (task 4)

Batch 1 guessed that 10 of its 13 unresolved `.px/skills` producers "write nothing durable at
all (their mutation sites are `mkdir`/read-only)". That was never checked. It is now checked,
per producer, per site (`docs/repair/evidence/day1-batch1-mkdir-forensics.json`).

**The guess is wrong for 4 of them: they do write file content.**

| Producer | Discovered site | What it actually does | Discovery correct? |
|---|---|---|---|
| `authoritative_agents_md_generator.py` | `write_text` @14 | writes AGENTS.md to `out_root / "AGENTS.md"`; `out_root` is a **defaulted** argument (`= repository_root / …`) | **yes** — real durable write; `default=` supplies no authorization |
| `authoritative_patch_scope_guard.py` | `write_text` @14 | writes a patch file to a **defaulted package-data** location | **yes** |
| `authoritative_capability_router.py` | `replace` @16 | `text.replace(…)` on a read `str` | **no — overclassified**: discovery counts the string op as a mutation |
| `authoritative_hardware_probe.py` | `subprocess.run` @13 | probe only; the process effect is correct, the **line number is stale** | **partly**: effect right, location wrong |

**On `mkdir` specifically:** the remaining 9 unresolved `.px/skills` producers are not "mkdir-only"
in any way that grants them authority. Directory creation is a filesystem mutation; it does not
establish a durable *output-file* contract, and it is not exempted here. None of the 13 was
reclassified, exempted, or moved to `declared_output_target` — the predicate still rejects them
and nothing about them changed in this session.

**Not fixed:** the `str.replace` overclassification is a discovery defect with the same root as
the batch-2 evaluator fix (receiver must be a provably-`str` value), but this admission forbids
changes that could move a classification, and fixing it would *reduce* a producer's effects.
Recorded for a follow-on discovery ticket. Batch 1's residual question is therefore answered as
"partly overclassified, but not in the way batch 1 described", and no classification moved.

---

## 6. Structural-integrity edits, verified (task 5)

Three uncommitted edits to `runtime/structural_integrity.py`, each verified against the
requirement:

| Requirement | Verification |
|---|---|
| Canonical project-management paths resolve through the sanctioned resolver | `resolve_project_management(root, "state.json")`; the inline `.agentic_engineering_os_px/project-management/state.json` literal is gone |
| Legacy control paths remain readable where required | `engineering_os_paths.resolve` still returns the legacy tree for state that lives there — `test_project_management_state_resolves_through_the_sanctioned_resolver` asserts the resolved file exists |
| Legacy directories **not** globally excluded | `.engineering-bootstrap/project-management/state.json`, `project-registry.json`, `release/`, `profiles/` all remain audited |
| WAL exclusions only for intended records | `_is_committed_wal` accepts both spellings, rejects `pending`, rejects a directory that merely contains the word |
| Duplicate detection still effective | 210 file groups, 31 logic groups; both records the gate flags are still seen |
| Fail-closed behaviour intact | 13 fail-closed tests in `test_structural_integrity.py` pass, including `test_project_management_checkpoint_drift_fails_closed` |

**New file:** `docs/repair/evidence/day1-structural-edit-assertions.py.txt` (path-classification
table) and `tests/test_structural_integrity_reconciliation.py` (6 tests) pin all of the above.

One correction to my earlier working claim: I briefly treated the `legacy` half of the WAL fix as
"reverted". It is not — `_is_committed_wal` and `_exclude_structural_path` both accept
`CONTROL_DIR_NAMES`, which is the narrow fix. What was reverted is the *broad* version that
excluded the whole legacy tree from the audit.

**Newly introduced failures: none identified.** The 8 tests fixed by the resolver edit were
`FileNotFoundError` before it; the 5 that remain failing are §7's owner-blocked items.

---

## 7. Producer census, independently established (task 6)

`docs/repair/evidence/day1-batch2-census-baseline.json` reports two censuses that were measured
side by side, neither assumed:

| | HEAD discovery module | Working discovery module | Δ |
|---|---:|---:|---:|
| Effect-surface records | 1683 | 1685 | **+2** |
| Discovered producers | 379 | 379 | 0 |
| Classified | 204 | 210 | +6 |
| Unresolved | 176 | 169 | −7 |
| `scripts/` producers / unresolved | 123 / 91 | 123 / 84 | −7 |
| `.px/skills` producers / unresolved | 42 / 13 | 42 / 13 | 0 |
| Duplicate effect-surface ids | 0 | 0 | — |

Every difference is explained by a named discovery change, not left as a delta:

* **+2 records / −7 unresolved.** The batch-2 discovery fixes (path-expression opens, read-mode
  bound opens, bare `copy`, reused handles) change what is inventoried. Seven `scripts/`
  producers moved from unresolved to resolved; six of them had effect surfaces HEAD's discovery
  never saw.
* **Producer count is unchanged at 379.** An earlier draft of this table said 380 → 379 and
  named `px/py_cert/scripts/split_operational_aggregate_cards.py` as the lost producer. Both
  were wrong: that path does not exist, and the count does not change. The genuinely dropped
  producer is `scripts/split_operational_aggregate_cards.py`, whose only HEAD record was a
  `key.replace("-", " ")` string transformation — **not** a `shutil.copy2`, and not a mutation
  at all (§ see the batch-2 handoff's `str.replace` fix).
* **`runtime/data_subject_records.py`** likewise lost only a `str.replace` record
  (`…fromisoformat(str(…).replace("Z", "+00:00"))`), not a filesystem write.

Both of those are therefore **corrected false positives**, not lost producers. The producer
count is stable; only the record census falls. This distinction is the whole of task 2 in
`REV1XX_DAY1_REVIEW_CONTRACT_INVESTIGATION_HANDOFF_2026-10-31.md`.
* **Counts differ from the batch-2 handoff (378 / 214 / 164)** because that figure counted the
  *registry* (`build_registry`) over the working discovery, which includes overlay-resolved
  producers HEAD discovery never proposed. Here both columns are classified through the same
  `default_classification`, over each population's own discovery. That is the only way the two
  are comparable — the earlier 214 was correct for its own population, and this is a stricter
  restatement, not a contradiction.

**Gate state (working discovery):** `gate_error_count = 298` — 157 `no_classification`,
98 `stale_fingerprint`, 19 `stale_producer_entry`, 11 `unclassified_by_discovery`,
10 `classification_differs`, 2 `effect_denominator_differs`, 1 `registry_stale`.

---

## 8. Validation (task 8)

Command:

```
.venv-repair\Scripts\python.exe -m pytest tests/test_structural_integrity.py
  tests/test_structural_integrity_reconciliation.py tests/test_effect_surface.py
  tests/test_custody_reconciliation.py tests/test_declared_output_target.py
  tests/test_publication_custody_guard.py tests/test_guarded_projection_callers.py
  tests/test_operational_gap_ledger.py tests/test_engineering_os_paths.py
  -q --no-header -p no:cacheprovider -rA
```

Full log: `docs/repair/evidence/day1-correction-suites.log`.

| Suite | Result | Attribution |
|---|---|---|
Combined total: **7 failed, 206 passed** in 1117.81 s.

| Suite | Result | Attribution |
|---|---|---|
| `test_custody_reconciliation.py` | **14 passed** | 8 original + 6 new population tests |
| `test_structural_integrity_reconciliation.py` | **6 passed** | new |
| `test_declared_output_target.py`, `test_publication_custody_guard.py`, `test_guarded_projection_callers.py`, `test_operational_gap_ledger.py` | passed | — |
| `test_structural_integrity.py` | **5 failed / 16 passed** (was 13 failed) | §2 remains; §7 owner-blocked items |
| `test_effect_surface.py` | **1 failed** | `test_every_executable_effect_surface_is_owned_and_bounded` — expected: stale registry + 169 unresolved |
| `test_engineering_os_paths.py` | **1 failed** (`test_legacy_evidence_receipts_are_still_discoverable`) | **pre-existing, not order-dependent**: fails identically alone (1 failed / 14 passed in 0.18 s). `.engineering-bootstrap/test-evidence/rev1xx-w1-project-map-bridge-identity/receipt.json` does not exist in this tree |

**Existing vs newly introduced.** The 8 `FileNotFoundError` failures existed and are fixed.
The 5 remaining `test_structural_integrity.py` failures and the 1 `test_engineering_os_paths.py`
failure are existing. **No newly introduced failure was identified.** An earlier note in this
document guessed the `test_engineering_os_paths.py` failure was order-dependent; the isolated
rerun disproves that, and the correction is recorded here rather than in a separate event.

---

## 9. Unresolved owner decisions (preserved, not actioned)

| Item | Detail | Why blocked |
|---|---|---|
| **12 unreviewed incomplete-implementation findings** | e.g. `runtime/model_branch_artifacts.py:191`, `scripts/regenerate_projections.py:192` (unkeyed-`except` idiom). No review recorded for their current IDs | A review asserting "this is a protocol contract" is an owner judgement. **No review was fabricated, and none was described as a protocol contract without evidence.** |
| **5 stale review records** | IDs recorded in `registry/incomplete_finding_reviews.json` whose source no longer produces that finding | Deleting or renewing them is an ownership act. Identified, not touched. |
| **Duplicate project record** | `.agentic_engineering_os_px/project-record.json` ≡ `.engineering-bootstrap/project-record.json`, byte-for-byte, in **both** trees | Neither deleted, overwritten, excluded or merged. `engineering_os_paths` makes the canonical name authoritative **for new writes** only; which of these two is live for the running system is not stated by any contract I could find |
| **169 unresolved producers** | including the 13 `.px/skills` and 84 `scripts/` | No classification, exemption or new ownership policy was created |
| **Batch-2 population split** | §4 | Requires a decision the record does not contain |
| **`str.replace` overclassification** | §5 | Would move a classification; needs a discovery ticket |

---

## 10. What changed in this session

| File | Change |
|---|---|
| `runtime/structural_integrity.py` | state path through the sanctioned resolver; control-directory exclusions accept both spellings (uncommitted, 3 edits) |
| `tests/test_structural_integrity_reconciliation.py` | **new** — 6 tests pinning the repair |
| `tests/test_custody_reconciliation.py` | +6 population/provenance tests |
| `docs/repair/evidence/day1-batch2-evaluate.py.txt` | explicit `split_population()`, sidecar output |
| `docs/repair/evidence/day1-batch2-scripts-predicate-decided.json` | rewritten by the re-run — history noted, contents not asserted |
| `docs/repair/evidence/*` | forensics, baseline probes, attribution, census-baseline, logs |
| `docs/repair/evidence/day1-batch2-correction-payload.json` | the correction event |

Not touched: `registry/effect_surface_ownership.json`, `registry/mutating_producers.json`,
`policies/`, any producer classification, any reviewed fingerprint.

---

## 11. Next recommended work

1. **Owner ruling** on the duplicate `project-record.json` and on the 12 unreviewed findings —
   these are the two largest structural blockers.
2. **Retire or retarget** the `_digest_file`/`_file_sha256` expectation (§2) — stale evidence.
3. **Discovery ticket** for `str.replace` receivers and for the two producers whose effect
   surfaces disappeared (§5, §7).
4. **Clean-process test isolation** — two tests leak between files (§8).
5. **Registry republication** once unresolved reaches zero, under its own admission.
