# Rev1.xx Day1 — ownership reconciliation continuation, 2026-10-29

Supersedes the work-state portion of `REV1XX_DAY1_CONTRACT_CORPUS_HANDOFF_2026-10-29.md`. Predecessors remain authoritative for earlier campaign, custody and governance-repair history. This is a repair checkpoint, not release acceptance.

## Campaign and authority

Signed Day1 successor already active; do not replay activation. Project `prj_pacify_x_rev1xx_day1_20261029`, campaign `pacify-x-rev1xx-day1-20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105.

Gap `PX-OS-1067`. Session `day1-ownership-reconcile-20261029` — checkpoint `...000000036323`, admission `...000000036324`. Read/write guards over both admitted roots and the execute guard each passed separately. Closure is recorded in `evidence/day1-ownership-reconcile-2026-10-29.json`. **Fresh admission required for further work.**

Git: HEAD `a4bddfde` on main, nothing staged. Changes from this session are one tracked file (`scripts/build_contract_ownership_registry.py`) plus untracked evidence; the schema restoration produced no diff.

## Requirement-by-requirement outcome

| # | Requirement | Outcome |
|---|---|---|
| 1 | Fresh checkpoint and admission, no reuse of the closed session | **Done** — `...36323` / `...36324`, superseding closure chain intact |
| 2 | Restore the schema from HEAD | **Done** — no diff; sha256 `a4376449…857a5`, 4627 bytes, matches the preserved inert copy |
| 3 | Investigate ownership via consumers, builders, history, packaging, generation paths | **Done** — see `day1-ownership-classification-2026-10-29.json` |
| 4 | Record verified owner, else document the discrepancy | **Escalated** — neither available answer is evidence-backed; nothing invented |
| 5 | Independently repair the missing admitted-publication `main()` | **Done and proven** — red and green receipts below |
| 6 | Classify the 16 stale records, do not rewrite them | **Done** — 15 verified, 1 contradictory, 1 unruled; published image untouched at 197 |
| 7 | Repoint `.tmp/resume10/run_governance_external.py` | **Done, better than repointing** — resolves the live open admission each run |
| 8 | Focused regression + applicable governance validation, no scope creep | **Done for the repaired defect**; contract-ownership tests blocked by item 4 |
| 9 | Preserve inherited changes; no reset, merge or push | **Held** — no reset, no merge, no push, no inherited file touched |
| 10 | Update handoff with evidence, results, open items, next actions | **This document** |

## The publication defect (requirement 5)

`scripts/build_contract_ownership_registry.py` had no `main()`: its `__main__` block wrote `registry/contract_ownership.json` directly — no admission, no scope lease, no effect intent, no resource custody, no readback — while `tests/test_guarded_projection_callers.py` requires every guarded builder to publish through `publish_guarded_registry_projection` with an explicit admission.

- **Red:** loading the HEAD source under a distinct module name shows `has main: False`, `imports guarded publisher: False` (`.tmp/resume10/owned/contract-ownership/head-red-proof.py`).
- **Measured, not assumed:** all eight guarded builders were imported and inspected; this was the only one without a `main()`.
- **Repair:** added `main(argv)` mirroring the other seven — `--admission-event-id` is `required=True`, `--root` defaults to the repository root, publication only through the guarded boundary. The direct-write path is gone. No admission, lease, intent or custody safeguard was relaxed or bypassed.
- **Green:** `tests/test_guarded_projection_callers.py` — **16 passed**, evidence `resume10-day1-ownership-guarded-callers-green.json/.log`.

## Ownership investigation (requirements 3 and 6)

`registry/contract_ownership.json` holds 197 records for a 214-schema corpus. All 17 stale paths were classified one by one; rules were derived by running the builder's own `build()` over a single path, so no rule was invented.

- **15 — verified owner.** Authored owner module exists and itself references the surface. Reconciliation would copy the authored rule; the image is simply stale.
- **1 — contradictory: `contracts/models/execution-generation-vector.schema.json`.** It is structurally identical to `contracts/context-generation-vector.schema.json` — same six properties, same required list, same container shapes — differing only in its version const, `px.context-generation-vector/2.0` versus `1.0`. `runtime/context_generation.py` already accepts both consts on one surface (`SCHEMA_VERSION` is 1.0 at line 11, it emits 2.0 when every component is present at line 60, and it validates either const at line 96). Nothing in `runtime/`, `scripts/` or `tests/` names this schema's own id. Recording both files as separately owned contracts would give one producer two ownership records.
- **1 — unruled: `contracts/workflow-model-group-node-config.schema.json`.** No rule in the builder. No runtime consumer, producer, `$ref` or test names it. Its documented semantics are enforced by `runtime/workflow_group_config.py`, but **that module never references the schema**.

## Escalation — the decision I did not take

Adding a record for the restored schema requires asserting ownership that the code does not implement. The honest options:

- **A. `runtime/studio_models.py`** — it builds the node config and is the only inline caller of the native parser; honest about the schema's version const, but it does not read the schema *document*, so this is functional rather than literal ownership.
- **B. `runtime/workflow_group_config.py`** — right in intent and named by the schema's own description, but the module never names the schema, so the record would claim a relationship the code does not have.
- **C. Leave unruled** — `build()` keeps refusing, so `tests/test_contract_ownership_registry.py` keeps failing (5 tests).

**While this path has no rule, `build()` raises for every contract**, which is the sole reason those five tests are red. Nothing about the publication repair is implicated.

Pick A, B or C. If you consider A a supported assumption rather than an invention — the schema's `schema_version` const and its caller relationship are both verified — say so and I will record it and rerun the focused set.

## Test results

| Run | Result | Evidence |
|---|---|---|
| `tests/test_guarded_projection_callers.py` | **16 passed** | `resume10-day1-ownership-guarded-callers-green.json/.log` |
| `tests/test_contract_ownership_registry.py` | 5 failed, all `ValueError: contract has no ownership rule: contracts/workflow-model-group-node-config.schema.json` | `resume10-day1-ownership-focused-green.json/.log` (name is the run id, not an outcome claim) |
| Red proof (HEAD builder) | `has main: False`, no guarded publisher | `.tmp/resume10/owned/contract-ownership/head-red-proof.py` |

## Runner change (requirement 7)

`.tmp/resume10/run_governance_external.py` no longer reads the stale `day1-governance-external-temp-admission.json`. It now:

- selects the current open `PX-OS-1067` admission from the live ledger (or `PX_GOVERNANCE_ADMISSION=<event-id>` when several are open);
- guards every declared effect through `guard_work_admission`, so it still fails closed;
- asserts the external temp root lies inside the **write** scope (the old code assumed it was scope index `1`);
- prints the resolved admission and session so the receipt shows which authority a run used.

Verified live: it selected `...36324` and executed the 16-test run.

## Unresolved / next actions

1. **Decide A, B or C** for `workflow-model-group-node-config.schema.json`. This is the only blocker to a green `tests/test_contract_ownership_registry.py`.
2. **`execution-generation-vector.schema.json`** needs a duplicate-alternative decision at reconciliation: retire it, or declare it the 2.0 alternative and adjust the 1.0 contract. Do not copy the authored rule in the meantime.
3. **Publish 214 records** only at the authorized revision/generated-projection reconciliation stage, through the now-guarded `main()`, with intake closed. Do not publish during repair.
4. Commit, when authorized, must include only `scripts/build_contract_ownership_registry.py` and its evidence — not the inherited dirty tree, not `.tmp`.
5. The other five testing-governance failures and all mesh/section work are untouched, as instructed.

## State

No owned process is running. No section gate, full profile, validation, package, install or certification was run. Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
