# Rev1.xx Day1 — functional ownership registered, 2026-10-29

Supersedes the work-state portion of `REV1XX_DAY1_OWNERSHIP_RECONCILE_HANDOFF_2026-10-29.md`. Predecessors remain authoritative for earlier campaign and custody history. Repair checkpoint, not release acceptance.

## Campaign and authority

Signed Day1 successor already active. Project `prj_pacify_x_rev1xx_day1_20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105.

Gap `PX-OS-1067`. Session `day1-functional-owner-20261029` — checkpoint `...36327`, admission `...36328`, guards passed separately for read/write (both admitted roots) and execute. **Fresh admission required for further work.**

Git: HEAD `a4bddfde`, nothing staged, nothing pushed, no reset or merge. One tracked file changed this session.

## What was registered (requirement 1, 2, 3)

`contracts/workflow-model-group-node-config.schema.json` now has exactly one record, authored in `ROOT_OWNERS`:

```
owner:        runtime/studio_models.py
producers:    [runtime/studio_models.py]
enforcement:  functional_owner_related_semantic_enforcement
tests:        [tests/test_workflow_group_config.py]
```

Why it is defensible rather than convenient:

- `runtime/studio_models.py:931` and `:964` test `config.get("execution_mode") == "prepared-model-group"` — **exactly** the schema's own `properties.execution_mode.const`. It is the module that constructs the node and routes prepared-group configs to the native parser at `:958`.
- `git grep -c "workflow-model-group-node-config"` over `runtime/`, `scripts/`, `tests/` and `extension/src/` returns **zero**. The record therefore claims functional ownership only, and the code comment says so explicitly.
- `runtime/workflow_group_config.py` performs the deeper validation but is **not** recorded as owner or producer. It is named in the rule's comment as the related semantic enforcement component, so the schema still has one owner and one producer.

**Requirement 4 — registry semantics.** The `enforcement` field is a free-form string with no closed vocabulary in `runtime/contracts.py`, and the existing corpus already uses several distinct kinds. A functional-owner label changes no validation path: `validate_contract_corpus` still requires an existing owner file, a version, a packaged flag and an enforcement string. No admission, lease, intent or publication control was touched or weakened; `publish_guarded_registry_projection` remains the only publication path.

**Requirement 6 — no duplicates.** Built result: 214 records; exactly one for this schema; no other record shares its producer; `studio_models.py` owns no other contract.

## Test results (requirements 5, 7)

Run through the owned external runner with `PX_GOVERNANCE_ADMISSION` pinned to this session:

| File | Result |
|---|---|
| `tests/test_guarded_projection_callers.py` | **16 / 16 passed** — admitted-publication repair intact |
| `tests/test_workflow_group_config.py` | **17 / 17 passed** |
| `tests/test_contract_ownership_registry.py` | 3 / 5 passed |
| `tests/test_contract_runtime.py` (read-only corpus check) | 32 passed, 1 failed |

The two `test_contract_ownership_registry.py` failures and the `test_contract_runtime.py` failure are **not** caused by the new record. `validate_contract_corpus` returns exactly 18 errors — 17 missing ownership records plus the count mismatch — all because **the published image is still 197 records over a 214-schema corpus**. Publishing is deliberately deferred to the authorized reconciliation stage; it was not performed.

## New finding — a deleted enforcement classification

While deciding these failures I checked history, and it matters:

- Commit **`9e4f7d2b`** (the "Integrate Rev1xx source" commit) contains a **210-record** image whose `remote-provider-profile` record carries enforcement `signed_remote_profile_runtime_boundary`, and whose `context-generation-vector` record carries producers including `runtime/librarian_semantic_map.py` and consumers including `runtime/projection_gate.py`.
- The current authored tables derive `signed_remote_profile_configuration_boundary` and **drop `librarian_semantic_map.py` from both lists**.
- HEAD's published image is 197 records and never contained the 210-record version.

So the 16 stale records are not mere staleness — at least two real regressions were introduced after `9e4f7d2b`. That reframes the remaining work from "copy the authored rules" to "reconcile which provenance is authoritative". I did not fix either, because choosing a side is an ownership decision outside this session's authorization.

## Unresolved

1. **Publish 214 records** at the authorized revision/generated-projection reconciliation stage, through the now-guarded `main()`, with intake closed. Until then the corpus validator stays red by design.
2. **`remote-provider-profile` enforcement** — decide whether `signed_remote_profile_runtime_boundary` (published at `9e4f7d2b`) or `signed_remote_profile_configuration_boundary` (current table) is authoritative, and why it changed.
3. **`context-generation-vector` producers/consumers** — establish whether `librarian_semantic_map.py` genuinely reads and produces that surface (it hashes every contract as a metadata input, so "consumer" is plausible) before listing it again.
4. **`execution-generation-vector.schema.json`** remains the contradictory duplicate: structurally identical to `context-generation-vector`, differing only in its version const, while `runtime/context_generation.py` already accepts both consts on one surface. Needs a retire-or-alternative decision.
5. The other five testing-governance failures and all mesh/section work remain untouched, as instructed.

## State

No owned process is running. No registry image was published, no projection refreshed, no section gate, full profile, validation, package, install or certification run. `registry/contract_ownership.json` is unchanged.

Commit, when authorized, should carry only `scripts/build_contract_ownership_registry.py` (the admitted `main()` plus this rule) and this session's evidence — never the inherited dirty tree or `.tmp`.

Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
