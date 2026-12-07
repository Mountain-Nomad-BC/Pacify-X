# Rev1.xx Day1 — effect-surface registry reconciled; producer review quantified — 2026-10-30

Continues `REV1XX_DAY1_MESH_RECOVERY_HANDOFF_2026-10-30.md` and `HELP_AND_RESOLUTIONS.md`
(§7 there is the updated answers section). Read §0 first.

---

## 0. What changed and what did not

**Fixed a defect none of the prior handoffs named:** `registry/effect_surface_ownership.json`
was a stale *generated projection* — **1,408 published records against 1,812 discovered**. It
produced one error (`effect-surface ownership registry is stale`) that contaminated the whole
effect-surface report, so the custody backlog could not be measured.

Republished through its guarded publisher (`build_effect_surface_ownership.py`, publish-only —
it records discovery and cannot launder a review):

```
--admission-event-id gap-event:PX-OPERATIONAL-GAPS-20260816:000000036385
```

**Result: the remaining 215 effect-surface errors are now exclusively producer-custody.** Zero
stale-registry errors. That is the first honest denominator this campaign has had for that gate.

**Not fixed, deliberately:** producer fingerprints were not touched. `mutating_producers.json`
was not republished — publication refuses it while producers lack current source-backed
classification, exactly as `HELP_AND_RESOLUTIONS.md` §7.1 previously *misstated* and now corrects.

---

## 1. The remaining blocker, precisely

| | |
|---|---|
| Discovered producers | 397 |
| Published / publishable | 386 |
| **No current source-backed classification** | **110** |
| **Discovered but never published** | **11** |

The 11 unpublished (start here — small, and the likeliest place for a real defect):
`runtime/gremlin/authorization.py`, `runtime/memory_broker.py`,
`runtime/project_revision_succession.py`, `runtime/resource_lifecycle.py`,
`runtime/secure_publish.py`, `runtime/world_state.py`, and `scripts/rollout/*`.

The 110 unclassified need authored review in batches. Per-file evidence helper:
`.tmp/day1-startup-custody-20261029/batch_evidence.py <paths…>` — prints the prior reason, the
mutation call sites with line numbers, and markers for lease/intent/guarded-publication/temp-file.
It is evidence for a reviewer; it decides nothing.

---

## 2. Corrections made to `HELP_AND_RESOLUTIONS.md`

That document contained four errors; all are now corrected in its §7.1:

1. "25 reachable historical matches" were **already recorded** in `day1-custody-provenance.json`.
2. The detector **does** exclude some provably literal `str.replace` hits.
3. **"Running the builder would make the gate green" is false** — the builder leaves unresolved
   producers unclassified and publication refuses them. The prohibition stands, but for the right
   reason: it would launder 114 reviews, not because it would succeed quietly.
4. Route A (provenance) is **closed** for 20 of the 25 recovered files: they differ structurally,
   not cosmetically (5 are line-ending-only). No reachable byte image's review covers what is in
   the tree for those 20.

---

## 3. Governed result

`testing-governance`, receipt
`7273526bc015bb48db5e97bcb4f76f2928be873cb3f9d01defe47d03f865fd72`, **171.578 s**.

- `passed=false`, `execution_valid=false`
- **chunk-02 executed live** and still fails on the one effect-surface node
- chunks 01 and 03–07 were **reused** input-bound receipts — *not* claimed as fresh execution
- One failing node remains: `test_every_executable_effect_surface_is_owned_and_bounded`, now
  **215 errors, 100% producer-custody**

This is not a pass and not certification.

---

## 4. Verified on disk from the preceding continuation (not taken on trust)

- `extension/src/agentHarness/legacyTaskMigration.js` — repaired: no longer calls the removed
  `_persist()`, and no longer inserts unvalidated rows; goes through durable storage with restart
  quarantine.
- `runtime/secure_publish.py` — a cleanup refusal no longer masks the original writer error, and
  the retained image is identified. **Full failure-image custody remains open**; this fixes error
  semantics only.
- `tests/test_publication_custody_guard.py` — `test_symlink_escape_is_refused` now **actually
  runs** (was skipped for the whole campaign) and a junction-escape case passes. The
  "unverified Windows containment" gap is closed.
- `day1-custody-provenance.json`, `day1-help-recovered-review-diffs.json` — 25 recovered, 5
  line-ending, 20 structural.

---

## 5. State

| | |
|---|---|
| HEAD | `a4bddfde` |
| Staged / committed | nothing / nothing |
| Open admissions | none — session `day1-stale-surface-registry-20261030` closed |
| Last checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036388` (a forward correction: `…036386` recorded the evidence hash before I normalised that file's line endings; `…036388` records the correct hash and states explicitly that no result changed) |
| My only registry change | `registry/effect_surface_ownership.json` → 1,812 records |
| `registry/contract_ownership.json` | modified **before** this session (inherited 214-record publication); sha256 still `02cfa637…f2ba0b` |
| `registry/mutating_producers.json` | **unchanged** |
| Intake | open, 112 findings, 0/105 closures |
| Processes | none |

My source changes this session: `registry/effect_surface_ownership.json` (generated, guarded
publication), `docs/repair/HELP_AND_RESOLUTIONS.md`, and two new evidence files. I did not edit
any `.py` or `.js` product source.

---

## 6. What is left

1. **Review the 11 unpublished producers** (R1). Small and highest-yield.
2. **Review the 110 unclassified in batches** (R2), evidence per file.
3. Full failure-image custody for `secure_publish` failure paths.
4. `registerAgentConsole.js` project-scoped persistence adoption / `legacyTaskMigration.js`
   integration on every installed path.
5. Independent provider/host recovery commissioning; operator resume/reconcile workflow.
6. 105-card review, provider settlement, missing historical evidence. **Intake closure needs
   explicit user authorization.**

Guardrails unchanged: no `git add -A`, no reset/clean/merge/push, no staging `.tmp/` or mutable
`.agentic_engineering_os_px/` state, no speculative hash/revision refresh, and never treat a
`reused` chunk as a pass.
