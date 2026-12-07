# Rev1.xx Day1 — contract corpus continuation, 2026-10-29

Supersedes the work-state portion of `REV1XX_DAY1_GOVERNANCE_REPAIR_HANDOFF_2026-10-29.md`. That file remains authoritative for the earlier governance repairs, the mesh-cancellation commit and the six-failure testing-governance baseline. This is a repair checkpoint, not release acceptance.

## Campaign and authority

Signed Day1 successor already active; do not replay activation. Project `prj_pacify_x_rev1xx_day1_20261029`, campaign `pacify-x-rev1xx-day1-20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105.

Gap `PX-OS-1067`. Session `day1-contract-corpus-ownership-20261029` — checkpoint `...000000036319`, admission `...000000036320`, closure `...000000036322` (outcome **cancelled**). Guards for read/write over the repository and `%USERPROFILE%/AppData/Local/Temp/Pacify-X-day1-owned`, plus execute for the repair scope, each passed. `docs/repair/evidence/day1-contract-corpus-final-checkpoint.json` has the IDs. **A fresh admission is required for any further work.**

Note for the next session: `.tmp/resume10/run_governance_external.py` reads the *old* admission file (`day1-governance-external-temp-admission.json`) on line 9. Repoint it at the current admission before reuse, or its guards will fail.

Git: HEAD `a4bddfde` on main, nothing staged. Working-tree changes from this session are exactly three: the schema deletion, its preserved inert copy, and the diagnosis JSON. Everything else dirty is inherited.

## What was actually decided

The contract corpus has **214 schemas** but `registry/contract_ownership.json` declares **197**, and the builder refused outright:

```
ValueError: contract has no ownership rule: contracts/workflow-model-group-node-config.schema.json
```

The 17 unowned paths split cleanly:

- **16 already had authored ownership rules** in `scripts/build_contract_ownership_registry.py` (`ROOT_OWNERS`, `SEMANTIC_DIR_OWNERS`, `OPERATIONS_DIR_*`). The published image simply predates those rules. This matches the prior handoff's "missing/stale" description.
- **1 was genuinely orphaned.** `contracts/workflow-model-group-node-config.schema.json` has a valid `$id` and coherent documentation, but zero runtime consumers, zero producers, zero `$ref` from other contracts and zero test references. Its documented semantics are already enforced natively by `runtime/workflow_group_config.py:validate_prepared_group_node_config`. `docs/repair/HANDOFF_RESUME16_2026-10-27.md` §2.2 had already recorded it as unreferenced and deliberately left unowned rather than inventing an owner.

Because "do not invent an owner" is the rule, the orphan was **deleted** — after its exact bytes (sha256 `a4376449…857a5`) were preserved at `evidence/day1-contract-corpus-orphan-schema.txt`. `build()` now completes and returns **213** records.

## What did not work, and was reverted

Reconciling the published image failed, for a real reason worth recording:

1. **There is no admitted publication path for this builder.** Every other guarded projection builder has a `main()` that calls `publish_guarded_registry_projection(root, ..., admission_event_id=...)`. `build_contract_ownership_registry.py` has only the bare `if __name__ == "__main__"` writer that writes the target directly, bypassing admission, lease, effect-intent and Σcustody. `tests/test_guarded_projection_callers.py` requires the guarded `main()` for it, so that test currently fails against the tree. I drafted the missing `main()` and then reverted it.
2. **Its rule tables have drifted from their own tests.** `test_contract_ownership_registry.py` asserts `remote-provider-profile` enforcement `signed_remote_profile_runtime_boundary` (table says `signed_remote_profile_configuration_boundary`) and asserts generation-vector producers/consumers that the table no longer lists. Repairing one assertion cascaded into unrelated contract records.
3. Because that cascade was growing, **all source and test edits were reverted with `git checkout`**, unverified. Nothing was committed and no gate was run against a half-applied tree. Only the orphan deletion and evidence remain.

That was the right place to stop: repairing two drifted tables would have produced a plausible-looking registry image for 213 contracts whose accuracy I could not establish, in a campaign that explicitly forbids speculative projection refreshes.

## Open decision for you

Removing a shipped, packaged, correctly-authored contract schema is more consequential than the repair implied. Choose one:

1. **Reinstate** the schema (`git checkout -- contracts/workflow-model-group-node-config.schema.json`) and record a deliberate ownership decision in the builder with a real runtime owner.
2. **Keep the removal**, and complete the admitted-publication path so corpus and registry agree at 213. That needs the `main()` above plus table reconciliation against actual runtime readers, then one governed `testing-governance` run.
3. **File it as a follow-up card** and leave the working tree as is for independent review.

Until one is chosen, the contract-corpus finding (`test_contract_corpus_is_exposed_as_an_auditable_boundary`) is still failing, and the 16 stale records still fail `test_contract_corpus…` until the image is republished.

## Basis for the next repair

- `scripts/build_contract_ownership_registry.py` needs a `main()` mirroring `scripts/build_registry_envelope_inventory.py:447-460`, including its `--root`/`--admission-event-id` contract and typed failure. Decide deliberately whether a missing admission should raise `GuardedProjectionError` (as `publish_guarded_registry_projection` does today) or `parser.error` (`SystemExit`, matching the other seven builders and `test_missing_admission_cannot_publish`).
- Reconciliation must be driven by **actual readers**, not by making tests pass. Verified readers found during diagnosis: `runtime/semantic_surfaces.py`, `semantic_taxonomy_census.py`, `semantic_prefreeze_census.py` for source-census bindings; `runtime/librarian_semantic_map.py` hashes *every* contract schema through `_contract_ids`, so it is a consumer of all surfaces but an owner of none; `runtime/context_generation.py` reads execution-generation-vector, context-generation-vector and projection-status.
- Do not regenerate `registry/contract_ownership.json` outside the admitted boundary, and do not regenerate any other projection while intake is open.

## Still open

The other five testing-governance failures from the governance handoff are untouched: the two `test_test_profiles.py` group-index failures, `test_startup…bounded` (stale world-state release locator), `test_materialized_release_source…` (12 packaged evidence files vs an empty `DECLARED_PACKAGED_EVIDENCE`), and `test_every_executable_effect_surface_is_owned_and_bounded` (secure-publish unlink outside the reclamation owner, plus custody classification drift).

Controller work remains open: worker refresh/currentness and persisted mesh restart/recovery fencing. The mesh adapter-wait defect is already repaired and committed in `a4bddfde`.

105-card review, production model-group commissioning, independent host recovery verification, provider settlement, missing historical evidence and inherited dirty-tree reconciliation all remain open. No push, package, install, full profile, broad validation or certification occurred.

## State

No owned process is running. No test gate was run in this session. Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
