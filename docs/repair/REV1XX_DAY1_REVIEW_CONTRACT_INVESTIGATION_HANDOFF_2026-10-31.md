# Rev1.xx Day1 — review and contract investigation — 2026-10-31

Continues `REV1XX_DAY1_STRUCTURAL_EVIDENCE_CORRECTION_HANDOFF_2026-10-31.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing committed, staged, pushed, merged or reset |
| Second correction | card annotation `PX-OS-1067`, `event_sha256` `f92a12f581dbced92e61b63ce818ad0feda1af482324bfcd9e0fa4e9d213eb45` |
| Registries | **not republished** |
| Reviews written | **none** — no review contract was found that permits an evidence-only approval |
| New registered policy / ADR status | population ADR **proposed**, not registered |
| Verdict | **partial / blocked** |

**Structural integrity is NOT clean.** Two findings of this session were false and are withdrawn
below; no figure in this document is stated without the command that reproduced it.

---

## 1. Corrections applied (task 1)

A second append-only `card_annotated` event was recorded before any new work. The prior events are
unedited.

| | Withdrawn claim | Verified value | Source |
|---|---|---|---|
| **A** | lost producer = `px/py_cert/scripts/split_operational_aggregate_cards.py` | **`scripts/split_operational_aggregate_cards.py`**; the py_cert path does not exist and is untracked | `docs/repair/evidence/day1-census-recount.py.txt` |
| **B** | HEAD census = 380 producers / 228 unresolved | **379 producers / 176 unresolved / 204 classified** (working: 379 / 169 / 210); a fresh recount of HEAD discovery reproduces 379 | `docs/repair/evidence/day1-batch2-census-baseline.json` |

Affected records, all now carrying the correction inline:

* `REV1XX_DAY1_STRUCTURAL_EVIDENCE_CORRECTION_HANDOFF_2026-10-31.md` §7 (rewritten) and its header
  (banner added);
* the session close of `day1-batch2-residual-20261031` (evidence item 5) — superseded by the new
  annotation;
* my turn summary to the owner — withdrawn.

The 228 figure appears in no evidence file and never had a source. Both errors were published
without re-reading files I had generated minutes earlier.

---

## 2. The "discovery regression" was not one (task 2)

Task 2 of the previous instruction asked to recover two "missing producers". There are no missing
producers. The producer count is **379 before and after**; what fell was the *record* count, and
every removed record was a `str.replace` false positive.

| Producer | HEAD record | Removed because | Real side effect |
|---|---|---|---|
| `scripts/split_operational_aggregate_cards.py` | `key.replace` → `filesystem_mutation` @97 | `label = key.replace("-", " ")` on a `str` | none — string transform |
| `runtime/data_subject_records.py` | `replace` → `filesystem_mutation` @44 | `…fromisoformat(str(…).replace("Z","+00:00"))` | none — string transform |
| `runtime/registry.py` | `replace` @599 | `str(item["id"]).replace("-", " ")` | none — string transform |
| `runtime/cancellation_scope.py` | `replace` @149 | `str(value).replace("Z","+00:00")` | none — string transform |

The call-level census makes the direction unambiguous: `replace` labels fell by 67, `copy`-family
labels fell (`copy`, `digest.copy`, `source.copy`, `os.environ.copy`, `appl…copy`), and `open` **rose
by 6** — the batch-2 fixes added path-expression opens and read-mode handling, they did not remove
writes. Evidence: `docs/repair/evidence/day1-lost-producers-diff.py.txt`,
`docs/repair/evidence/day1-lost-lines.py.txt`.

**Known `Path.replace` mutations remain discoverable.** `Path.replace` is a distinct call
(`pathlib.Path.replace` / `os.replace`) and is untouched by the `str.replace` rule, which requires
a provably-`str` receiver *and* two `str` arguments. **Unknown receivers stay conservative**: the
rule admits only a literal, `str()`, `.decode()`, `.isoformat()`, a segment of
`Path.parts`/`.split()`, a `str`-annotated name, or a proven str method chain; anything else stays in
the census. Verified by the existing tests in `tests/test_declared_output_target.py`.

**No discovery rewrite is made or authorised.** There is no demonstrated defect.

---

## 3. The 12 unreviewed findings (task 3)

`docs/repair/evidence/day1-twelve-findings.json` — identities, paths, lines, rules and current
source fingerprints. The twelve are **not** twelve instances of one problem: ten are `pass`/`...`
placeholders and two are explicit `NotImplementedError` / `raise`.

| # | Finding | Site | Rule | Investigation outcome |
|---|---|---|---:|---|
| 1 | `b161c45343f815d36873` | `runtime/group_provider_adapters.py:115` | unimplemented-error | **Requires owner decision** |
| 2 | `d40a09c95220767fea6d` | `runtime/model_branch_artifacts.py:194` | python-pass | **Implemented and independently verified** |
| 3 | `2b3d766cefb34752e3e8` | `runtime/semantic_powershell_source.py:35` | python-pass | **Requires owner decision** |
| 4 | `8ea874042bbc02dc69fc` | `runtime/usage_memory.py:63` | python-pass | **Requires owner decision** |
| 5 | `ace93f58cde8c0e54528` | `runtime/yaml_subject_files.py:251` | python-pass | **Requires owner decision** |
| 6 | `07f2d74000804befb73c` | `scripts/inventory_repair_reconciliation.py:73` | python-pass | **Requires owner decision** |
| 7 | `da8b8bf9a18530b3654c` | `scripts/regenerate_projections.py:241` | python-pass | **Implemented and independently verified** |
| 8 | `5836c6790b28317fd72f` | `tests/test_file_lock_thread_custody.py:43` | python-pass | **Requires owner decision** |
| 9 | `32c47d5ee6c78ff9128d` | `tests/test_gemini_protocol.py:69` | python-pass | **Requires owner decision** |
| 10 | `24643f758539402a5df4` | `tests/test_gremlin_composition.py:145` | python-pass | **Requires owner decision** |
| 11 | `8397df4df4a313d916c2` | `tests/test_tie_fusion.py:139` | unimplemented-error | **Requires owner decision** |
| 12 | `5eeb652f9aafbc7816f8` | `tests/test_workflow_worker.py:141` | python-pass | **Requires owner decision** |

Only two can be called *implemented* on evidence rather than judgement, and both are the same
shape: an `except BaseException: pass` whose sole statement is a `BaseException.add_note(...)`
call that cannot fail:

* `runtime/model_branch_artifacts.py:189`
  **this block is the entire body of `_note_failure`**; the `try/except` exists so that a failure
  while *recording* a failure cannot mask the original exception. Removing the `pass` would make
  the guard execute arbitrary code on the failure path.
* `scripts/regenerate_projections.py:238`
  `try: add_note(...) except BaseException: pass` inside the custody-closure path, same idiom.

Both are **independently verified implemented**; neither is a review approval (§ boundaries).

**Why the other ten are *requires owner decision*, not "incomplete":**

Six of the ten are `pass`/`...` inside **exception class bodies** or **Protocol/ABC method bodies**
(`semantic_powershell_source.py:35` is a class body, `test_*` sites are test stubs, `yaml_subject_files.py:251`,
`usage_memory.py:63`, `inventory_repair_reconciliation.py:73`). Whether an empty exception class or
an abstract stub counts as "unimplemented" is a **reviewer judgement**, not a fact derivable from
the AST. The existing registry already carries `classification: protocol_contract` and
`expected_control_flow` for exactly these shapes — so the evidence says these are *likely* the same
category, but choosing the category is the review act itself.

**No review was written.** I looked for a contract permitting an evidence-only approval and found
none: `registry/incomplete_finding_reviews.json` records a `classification` per finding, and the
classifications in use (`protocol_contract`, `safe_degradation`, `expected_control_flow`) are
reviewer assertions about intent. Asserting `protocol_contract` for a class body I read is exactly
the "do not mark protocol contracts as implemented without evidence" failure mode — and for
`group_provider_adapters.py:115` and `test_tie_fusion.py:139` the rule is `unimplemented-error`,
which no classification can wave through.

---

## 4. The 5 stale reviews (task 4)

Stale = the review's ID is in `records` but the current scan produces no finding with that ID.

| Review ID | Recorded path / line / rule | Classification | Current state | Disposition |
|---|---|---|---|---|
| `8d51001e7fb188a71f61` | `px/py_cert/scripts/run_release_stage_owner.py:481` `python-ellipsis-body` | `protocol_contract` | file exists and is tracked; **line 481 no longer holds an ellipsis body** | **Blocked — do not renew** |
| `e356fa8e9a2aeb263e98` | same file `:482` `python-ellipsis-body` | `protocol_contract` | same | **Blocked — do not renew** |
| `6ab059c47ec859a87ce6` | same file `:1211` `python-pass` | `safe_degradation` | source moved; body changed | **Blocked — do not renew** |
| `6f12652da28305cf3d12` | `runtime/model_protocol_translate.py:546` `python-pass` | `expected_control_flow` | source changed at that site | **Blocked — do not renew** |
| `ec4f7e301e5cc6ad0fdf` | `px/py_cert/scripts/validate_certification_pipeline.py:79` `python-pass` | `expected_control_flow` | source changed at that site | **Blocked — do not renew** |

The common cause is not deletion but **drift**: all five files still exist and are tracked
(`docs/repair/evidence/day1-stale-table.py.txt`), and in each case the reviewed body no longer sits
at (or no longer exists at) the recorded line. The finding IDs are content-derived, so a changed
body yields a new ID and orphans the old review.

**Nothing was deleted, renewed, transferred or auto-accepted.** The correct disposition for each is
*retire with a recorded reason*, but retiring a review is an ownership act on review history. The
evidence required to do it safely (which body the ID was derived from) is not recoverable from the
registry: it stores no body fingerprint. That is a **missing contract**, listed in §7.

---

## 5. Duplicate project records (task 5)

Both records exist and are byte-identical:
`.agentic_engineering_os_px/project-record.json` ≡ `.engineering-bootstrap/project-record.json`.

**Read path.** `runtime/engineering_os_paths.resolve()` prefers the canonical directory and falls
back to legacy, and for a *file* returns whichever spelling actually holds it — preferring canonical
when both do (`if canonical.exists(): return canonical`). The owner decision of 2026-10-04 recorded
in that module is explicit: canonical is the control directory "for this repository and for every
project PX manages going forward"; legacy is "accepted for **reading** only … nothing new is written
to it".

**Write path.** `control_path()` is documented as "the only sanctioned write target" and always
returns the canonical directory; `legacy_write_allowed: False` is declared in `policy_snapshot()`.

**So the contracts do establish a canonical writer and a legacy reader.** What they do **not**
establish is the status of *this* legacy file. Three questions remain unanswerable from source:

1. whether `.engineering-bootstrap/project-record.json` is a **retained historical copy** (legacy
   read-only, so it may stay forever and the duplicate is expected), or a **stale mirror** that
   continues to be written by some caller that spells the path inline;
2. which caller wrote it last, and against which admission;
3. whether any consumer resolves it by absolute path rather than through `resolve()`.

I found no inline writer (all `resolve_project_management` consumers go through the resolver), but
absence of a caller in the files I inspected is not proof — and deleting either file on that basis
would be exactly the guess this phase forbids.

**Both files untouched. Duplicate detection untouched.** The smallest safe action is not mine to
take; the decision it needs is: *is a byte-identical legacy control record an accepted retained
artifact, or a duplicate that the audit should keep flagging until migration removes it?*
`ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001` does not cover this; it is a control-directory migration
question. Recorded as open decision D2.

---

## 6. Pre-verdict population contract — ADR only (task 6)

`docs/adr/ADR-REV1XX-PREVERDICT-POPULATION-001.md` — **proposed, not registered, not implemented.**

Short form of why the current sidecar cannot be repaired in place: `day1-batch2-evaluate.py.txt`
computes its population *from the overlay*, and the overlay only names a producer's audit **after**
that audit's verdict has been accepted. So on any re-run the population is a function of the
verdicts it is supposed to constrain. That is circular, and it is why the first stamp was a
tautology and the second attempt degenerated the same way.

The ADR specifies the missing boundary: a population snapshot written **before** evaluation, keyed
by `(discovery version, source fingerprints, producer identities, exclusion reasons, evaluator
identity)`, with a deterministic canonical serialisation and a population fingerprint, immutable
once written, fail-closed when absent or conflicting, and repeated on re-run only when the inputs
are identical.

**No mechanism was implemented.** Nothing in `classification` semantics changed.

---

## 7. Validation (task 7)

| Check | Result |
|---|---|
| `tests/test_custody_reconciliation.py` + `test_declared_output_target.py` + `test_publication_custody_guard.py` | 44 passed (unchanged this session — no code was changed) |
| `tests/test_structural_integrity_reconciliation.py` | 6 passed |
| `tests/test_structural_integrity.py` | 5 failed / 16 passed — unchanged, pre-existing |
| `tests/test_effect_surface.py` | 1 failed — expected gate failure |
| **Source files changed this session** | **none** — this phase is investigation only |
| Producer census | HEAD 379 / 176 unresolved; working 379 / 169 unresolved |
| Duplicate effect-surface ids | 0 |
| Structural audit | 21 errors, 17/21 items failing — unchanged |
| Registry state | stale, not republished |

**No newly introduced failures** — no implementation was changed, so none could be introduced.
Full logs: `docs/repair/evidence/day1-correction-suites.log`.

---

## 8. Remaining decisions (blocked, not guessed)

| ID | Decision | Why it cannot be settled from evidence |
|---|---|---|
| **D1** | Classification for 10 of the 12 findings | Choosing `protocol_contract` vs `incomplete` *is* the review act |
| **D2** | Legacy `project-record.json`: retained artifact or duplicate to migrate | Two contracts name canonical-writer/legacy-reader but neither states this file's status |
| **D3** | Retiring 5 stale reviews | Retiring review history is an ownership act; the registry stores no body fingerprint to prove which body the ID came from |
| **D4** | Registering the population ADR | Architecture implementation is not authorised in this phase |
| **D5** | The 169 unresolved producers | Outside this admission by instruction |

A **missing contract** underlies D3 and should be a follow-on ticket: `incomplete_finding_reviews.json`
records no fingerprint of the body a review was made against, so staleness can be *detected* (the ID
disappears) but the original reviewed source is not reconstructible.

---

## 9. Next recommended work

1. Owner decisions D1 and D2 — they unblock the largest share of the structural gate.
2. Review-record fingerprint contract (D3) — a review should pin the body it judged.
3. Register and implement the population ADR once authorised.
4. Registry republication last, once unresolved reaches zero.
