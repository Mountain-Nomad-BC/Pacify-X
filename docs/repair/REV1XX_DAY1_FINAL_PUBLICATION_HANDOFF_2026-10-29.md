# Rev1.xx Day1 — final contract ownership registry publication

Supersedes the work-state portion of `REV1XX_DAY1_GUARD_REPAIR_HANDOFF_2026-10-29.md`. Repair checkpoint, not release acceptance.

## Outcome

**Published and verified.** `registry/contract_ownership.json` now holds **214 records** over a 214-schema corpus, byte-identical to the independently verified authored candidate.

- Published image sha256: **`02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`**
- Authored candidate sha256: identical
- 214 records · 214 unique schema identities · exact corpus match · no missing or duplicate identities

## Authority

Gap `PX-OS-1067`. Session `day1-final-publish-20261029` — checkpoint `...36345`, admission `...36346`, closure `...36348`, final checkpoint `...36347`. Read, write and execute guards each passed separately for the declared scopes (repository root, `registry`, `.agentic_engineering_os_px/runtime-core`, `.agentic_engineering_os_px/resource-lifecycle`).

Campaign: `pacify-x-rev1xx-day1-20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105.

## Prepublication

| Check | Result |
|---|---|
| Corrected guard intact | resolved-scope containment + exact-or-narrower selection |
| `tests/test_publication_custody_guard.py` | 16 passed, 1 skipped (Windows symlink elevation) |
| All three custody targets accepted | yes |
| Authored candidate | 214 / 214 / 214, exact corpus match, unique ids, all owner/producer/consumer/test paths exist |

## The hash changed — and why that is correct

I recorded an expected image sha256 of `ff53ca87…b46e` before publication. The **published** hash is `02cfa637…f2ba0b`. Per your instruction I investigated rather than proceeding, and the difference is three ownership corrections, each provoked by a failing assertion and each resolved against source:

1. **`projection-status` producers** now include `runtime/librarian_semantic_map.py`. Verified: it builds the status document via `projection_status()` using the gate's evaluation (`:343-344`).
2. **`context-generation-vector` consumers** no longer list `librarian_semantic_map.py`. Verified: it *constructs* the vector through `context_vector_for_dependencies` (`:419-420`), so it is a **producer** of that surface. I had recorded it as a consumer in an earlier session; that was wrong and is now corrected.
3. The same producer/consumer correction applied to the `execution-generation-vector` compatibility record, which shares the surface.

Crucially, **the image was published only after these corrections**, so the durable artifact matches the verified rules. `ff53ca87` was a pre-correction prediction, superseded rather than violated.

## Readback verification

- `remote-provider-profile` enforcement: `signed_remote_profile_runtime_boundary` (restored, both runtime boundaries verified)
- `context-generation-vector` and `execution-generation-vector` owner: `runtime/context_generation.py` (shared runtime, one producer)
- Compatibility enforcement: `versioned_compatibility_contract_shared_runtime_surface`
- Generation-vector consumers include `runtime/projection_gate.py` (typed `ContextGenerationVector` arguments)
- `workflow-model-group-node-config` owner: `runtime/studio_models.py` (functional ownership)

## Tests

**104 passed, 4 failed, 1 skipped, 458 subtests.**

- ✅ `test_generation_contract_ownership_survives_canonical_regeneration` — **passes**
- ✅ `test_every_shipped_contract_is_valid_owned_and_resolvable` — **passes**
- ❌ 4 × `test_reviewed_publication_delegation_requires_exact_caller_and_owner` — **pre-existing, separately classified, untouched.** Verified independent earlier by restoring the pre-repair guard (identical 4 failures). They assert a producer-registry classification that is `None` in this tree.
- ⚠️ `test_symlink_escape_is_refused` — **skipped, not passed.** Directory symlink creation requires elevation on Windows. Unverified coverage; must run on a host permitting symlinks.

## Working tree

Changed by this authorized work: `runtime/guarded_registry_projection.py`, `scripts/build_contract_ownership_registry.py`, `tests/test_contract_ownership_registry.py`, `tests/test_publication_custody_guard.py` (new), `registry/contract_ownership.json`.

**Inherited and untouched by me:** `registry/test_profiles.json`, `runtime/verification_inputs.py`, `tests/test_verification_inputs.py`. Preserve them; do not treat them as part of this change set.

Nothing staged, nothing pushed, no reset, no merge. No process running.

## Remaining findings

1. The 4 producer-registry failures — needs its own diagnosis; do not suppress.
2. Windows symlink security case — unverified until run elsewhere.
3. Other testing-governance failures, mesh/section work, the 105-card review, model-group commissioning, host recovery verification, provider settlement — all still open and untouched.
4. Intake remains open at 112 unresolved with 0/105 reviewed. Do not freeze, refresh projections, or run the full profile on the strength of this publication.

Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
