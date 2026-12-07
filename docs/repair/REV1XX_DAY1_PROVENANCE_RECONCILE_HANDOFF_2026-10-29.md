# Rev1.xx Day1 — provenance reconciliation, 2026-10-29

Supersedes the work-state portion of `REV1XX_DAY1_FUNCTIONAL_OWNER_HANDOFF_2026-10-29.md`. Predecessors remain authoritative for earlier campaign and custody history. Repair checkpoint, not release acceptance.

## Campaign and authority

Signed Day1 successor already active. Project `prj_pacify_x_rev1xx_day1_20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105.

Gap `PX-OS-1067`. Session `day1-provenance-reconcile-20261029` — checkpoint `...36331`, admission `...36332`, guards passed separately. **Fresh admission required for further work.**

Git: HEAD `a4bddfde`, nothing staged, nothing pushed, no reset or merge. One tracked file changed.

## Publication status: HELD — deliberately

**Not published.** `registry/contract_ownership.json` is unchanged at 197 records.

Why not: the reconciled rules now describe behavior truthfully, and validation cannot go green until publication closes the 197→214 gap — but publication would also freeze `execution-generation-vector`'s status, which Decision 4 keeps open. Per requirement 8 the blocker is documented rather than papered over. A green validator was explicitly *not* used as justification to publish.

The blocker is **not** the schema we expected. `execution-generation-vector` has no rule, so the builder emits no record for it — an absent record is honest; it creates no false ownership.

## Decision 2 — remote-provider-profile: **both boundaries, historical string kept**

Traced in `runtime/remote_provider_profiles.py:load_profiles`:

- `:49-50` — `StudioAuthorityStore.verify_receipt` authenticates the HMAC receipt (`runtime/studio_authority.py:284-309`), rejecting a foreign project or bad mac.
- `:51-57` — approved state, approver, evidence and non-expiry required.
- `:58-61` — `validate_instance(config, contracts/operations/remote-provider-profile.schema.json)`.

So enforcement happens at **both** boundaries, as you anticipated. Per your rule I preserved the historical classification where the runtime boundary is still implemented and nothing supports its removal.

| | value |
|---|---|
| Before | `signed_remote_profile_configuration_boundary` |
| After | `signed_remote_profile_runtime_boundary` |

Provenance: the historical value survived only in `docs/repair/evidence/merge-2026-10-28/contract_ownership.json.conflicted.txt` and its stage-3 blob — it was **dropped by the Oct 28 merge resolution**, not by a design change.

## Decision 3 — context-generation-vector: verified from call chains only

| Module | Verified behavior | Role |
|---|---|---|
| `context_generation.py` | Defines `ContextGenerationVector`, validates records | owner, producer, consumer |
| `dependency_invalidation.py` | `context_vector_for_dependencies(...)` constructs it | producer |
| `librarian_semantic_map.py` | Imports it (`:26`), builds one in `_map_context` (`:419-420`), serves it in `generation_vector()` (`:339-340`), evaluates currentness on it (`:342-344`) | producer and consumer |
| `projection_gate.py` | `evaluate_projection(..., recorded: ContextGenerationVector, current: ContextGenerationVector)` — rejects non-typed vectors (`:51`), compares project/scope (`:53`), derives `recorded_vector_sha256`/`current_vector_sha256` | consumer |

`librarian_semantic_map.py`'s generic hashing of contract files was **not** used as justification — only its typed construction and use.

**Correction I owe you:** mid-session I asserted that `projection_gate.py` never reads a generation vector and therefore should *not* be a consumer. That was wrong. Reading `evaluate_projection`'s signature and `projection-status.schema.json`'s `*_vector_sha256` fields disproved it, and I corrected the rule. Had I stopped at structural similarity, I would have shipped a registry that contradicted the type annotations.

## Decision 4 — execution-generation-vector: unresolved, escalated

Not retired, merged, aliased or reclassified. 32 contexts declare `px.context-generation-vector/2.0`; `runtime/context_generation.py` accepts the 2.0 const on the same surface it accepts 1.0, while a separate `contracts/models/execution-generation-vector.schema.json` also declares 2.0. Whether 2.0 is a deliberate alternative or an obsolete alias is an architectural call — escalate, don't manufacture.

## Before/after summary

| Record | Before | After |
|---|---|---|
| `remote-provider-profile` enforcement | `signed_remote_profile_configuration_boundary` | `signed_remote_profile_runtime_boundary` |
| `remote-provider-profile` consumers | inline conditional (3 modules) | `CONSUMERS` table, same three, each verified to call `load_profiles` |
| `context-generation-vector` producers | 2 | 3 (+ `librarian_semantic_map.py`) |
| `context-generation-vector` consumers | `contracts.py` only | 4 verified consumers |
| `projection-status` consumers | `contracts.py` only | `projection_gate.py` |
| `workflow-model-group-node-config` | functional owner (prior session) | unchanged |

The inline consumer conditional was replaced by an explicit `CONSUMERS` table because the old expression could only express two special cases and silently defaulted every other contract to `contracts.py`.

## Test results

| Run | Result |
|---|---|
| `test_contract_ownership_registry.py` | 4 / 5 |
| `test_guarded_projection_callers.py` | 16 / 16 |
| `test_projection_gate.py`, `test_context_generation.py` | all pass (35 passed together with the above) |
| `test_contract_runtime.py` | 1 failed — `test_every_shipped_contract_is_valid_owned_and_resolvable`: the 17 missing records, expected while publication is held |
| `test_remote_profile_catalog.py` | 2 failed — `FileNotFoundError: engineering bootstrap framework assets are not installed`, `KeyError: 'engineering_bootstrap'`; environmental |

The remaining `test_generation_contract_ownership_survives_canonical_regeneration` failure asserts the 2.0 generation-vector record equals the published image; that record is absent until publication, so the failure is the held-publication state, not a bad rule.

## Remaining blockers

1. **Decide Decision 4** — is `execution-generation-vector` a legitimate separate contract (needs a rule naming its true producer), a compatibility alias (needs an explicit alias disposition), or obsolete (retire at a reconciliation stage)? Until then it cannot be published truthfully.
2. **Then publish once**, through the guarded `main()`, with readback of record count, classifications and checksum (requirement 6/7 have not run yet).
3. **Environmental**: `engineering_bootstrap` framework assets are not installed in `.venv-repair`, so two remote-profile catalog tests cannot pass here. Not caused by these edits; do not treat as a source regression.
4. Unchanged and untouched, as instructed: the other testing-governance failures, mesh/section work, and inherited dirty state.

## Next action

Commit, when authorized, should carry only `scripts/build_contract_ownership_registry.py` plus this session's evidence — never the inherited tree or `.tmp`.

Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
