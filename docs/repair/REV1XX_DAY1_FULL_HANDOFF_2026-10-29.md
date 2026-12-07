# Rev1.xx Day1 — full state handoff, 2026-10-29

The comprehensive handoff for whoever picks this up next. Supersedes all prior work-state handoffs in this directory; predecessors remain authoritative for the campaign's origins and custody history:

- `REV1XX_DAY1_HANDOFF.md` — successor creation, source custody, controller/capture repairs
- `REV1XX_DAY1_RESUME_HANDOFF_2026-10-29.md` — gateway timeout diagnosis
- `REV1XX_DAY1_GOVERNANCE_REPAIR_HANDOFF_2026-10-29.md` — governance source repairs, mesh cancellation
- `REV1XX_DAY1_CONTRACT_CORPUS_HANDOFF_2026-10-29.md` — the orphan contract
- `REV1XX_DAY1_OWNERSHIP_RECONCILE_HANDOFF_2026-10-29.md` — the publication-blocker guard discovery
- `REV1XX_DAY1_FUNCTIONAL_OWNER_HANDOFF_2026-10-29.md` — functional ownership
- `REV1XX_DAY1_PROVENANCE_RECONCILE_HANDOFF_2026-10-29.md` — behavior-verified provenance
- `REV1XX_DAY1_GUARD_REPAIR_HANDOFF_2026-10-29.md` — custody guard repair
- `REV1XX_DAY1_FINAL_PUBLICATION_HANDOFF_2026-10-29.md` — the publication itself

**This is a repair checkpoint, not release acceptance.**

---

## 1. Where things stand right now

| | |
|---|---|
| Campaign | `pacify-x-rev1xx-day1-20261029` |
| Project | `prj_pacify_x_rev1xx_day1_20261029` |
| Phase | **repair**, intake **open** |
| Unresolved findings | **112** |
| Reviewed closures | **0 / 105** |
| Gap | `PX-OS-1067` |
| Open work sessions | **none** — everything closed |
| Branch / HEAD | `main` @ `a4bddfde` |
| Ahead of `origin/main` | 6 commits (last known origin `36e1dd30`) |
| Staged | **nothing** |
| Running processes | **none** |
| Published registry | **214 records** (`registry/contract_ownership.json`) |

**The headline:** the contract ownership registry is published and verified. That was the last blocking defect in the repair track that this line of work was chasing. Everything downstream (revision reconciliation, full profile, validation, package, install, certification) is still gated on intake closure and remains untouched.

---

## 2. What was done (chronological)

### 2.1 Gateway timeout — diagnosed and fixed

`agent-gateway-integration` had been recorded as a 180 s timeout with "root cause unproved."

**Cause:** `extension/tests/mcp-client-protocol-audit.test.js` drove the AbortSignal test with a bare execution context `{execution_id}`. The invoker rejects that *before* calling the bridge (`execution-context-deadline-expired`), and the test awaited an `entered` promise only the never-invoked bridge could resolve — an unobserved rejection plus a permanent hang. The earlier "62 passed" came from a subset that excluded this file.

**Fix:** real `createExecutionContext`; controlled bridge settles as `PX_MODEL_CLIENT_CANCELLED` per the documented contract; 1 s guard so it can never hang silently; `mcpModelFabricBridge.js` no longer lets a throwing cancellation hook escape its executor.

**Result:** 52/52, 1.25 s, execution_valid=true (was: timeout, exit 1).

### 2.2 Other governed sections

`agent-tool-authority` 67/67 pass. `ui-event-integrity`, `agent-task-lifecycle`, `billing-settlement`, `billing-accounting` all pass via the mesh-cancellation commit.

### 2.3 Mesh cancellation bounded (committed `a4bddfde`)

Mesh `cancelRun` now waits for worker interrupts concurrently with a bounded timer (10–10000 ms, default 1000), emits `worker.interrupt.unsettled` on timeout/unsupported/rejection, and keeps active ownership with the real execution owner. Four new regressions. **Returning true acknowledges the request, not verified provider closure.**

### 2.4 Contract corpus — from 197 to 214 records

The build refused on `contracts/workflow-model-group-node-config.schema.json`, which no module referenced. After a detour where I deleted it (and reverted on your instruction), it was **restored byte-exact** and given **functional ownership**:

- **Owner:** `runtime/studio_models.py` — verified it enforces the schema's own `execution_mode == "prepared-model-group"` const at `:931`/`:964`.
- **Explicitly not claimed:** no module imports or references the schema (`git grep` = 0 across runtime/scripts/tests/extension).
- **`runtime/workflow_group_config.py`** is the related semantic enforcement component, not a second owner.

### 2.5 Provenance verified against source, not history

- **`remote-provider-profile`:** both boundaries are real. `load_profiles` authenticates the HMAC receipt (`:49-50`) *and* validates against the contract (`:58-61`). Historical `signed_remote_profile_runtime_boundary` restored; the Oct 28 merge had silently dropped it (it survived only in `merge-2026-10-28/contract_ownership.json.conflicted.txt`).
- **`context-generation-vector`:** `librarian_semantic_map.py` **constructs** the vector (`_map_context :419-420`) → **producer**. `projection_gate.py` takes typed `ContextGenerationVector` args and derives `*_vector_sha256` → **consumer**. `projection-status` is produced by both `projection_gate` and `librarian` (via `projection_status()`).
- **`execution-generation-vector`:** not a version-only alias. It is a **semantic superset** — 14 components vs 9, adding the five execution-lineage revisions. `runtime/context_generation.py` implements both on one code path (`:11-21`, `:60`, `:85`, `:94-96`). Each version validates only against its own contract. Recorded as a **versioned compatibility contract on the shared runtime**, one owner, one producer.
- **`librarian_semantic_map.py`** was briefly recorded as a *consumer* of the generation vector; that was wrong and corrected to producer.

### 2.6 Publication custody guard — real defect, repaired

`guarded_registry_projection.py:_admit_projection_write` required **relative literals** (`registry`, …) and compared them with string prefixes against admission scopes that the ledger normalizes to **absolute** paths. No absolute path can start with `"registry"`, so declaring the repository root — required by the admission contract — made publication **impossible**. Two attempts, zero writes.

**Repair** (confined to `_admit_projection_write` + `_canonical_scopes`):
- absolute *and* relative scopes resolve against the canonical root
- anything resolving outside the repo refused (covers `..` traversal and symlink escape)
- component-aware containment (`registry-evil` never satisfies `registry`)
- all three custody targets individually mandatory
- **exact-or-narrower selection**: an ancestor, including root, never authorizes a narrower target
- `guard_work_admission` still runs with the exact stored scope **before** containment. Nothing relaxed.

**Proven by a distinguishing negative control:** restoring the pre-repair guard makes **4 of 17 tests fail**, including *valid absolute custody declarations* — the exact production case.

### 2.7 Publication

Published **once** after all corrections, then republished only because the readback suite exposed three ownership corrections (see §3). Image is **byte-identical** to the authored candidate.

**Published sha256: `02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`**

---

## 3. The one thing to understand about that hash

I predicted `ff53ca87…b46e` before publication. The final hash is `02cfa637…f2ba0b`. The difference is three corrections, each caught by a failing assertion and each resolved **against source**:

1. `projection-status` producers now include `librarian_semantic_map.py`
2. `context-generation-vector` no longer lists `librarian_semantic_map.py` as a **consumer** (it's a producer)
3. same correction on the `execution-generation-vector` compatibility record

The image was published only **after** these fixes. `ff53ca87` was a pre-correction prediction — superseded, not violated. Had the hash been treated as the target rather than the rules as truth, the registry would have shipped contradicting source.

---

## 4. Test state

| Suite | Result |
|---|---|
| `test_publication_custody_guard.py` | **16 passed, 1 skipped** |
| `test_guarded_projection_callers.py` | 16 / 16 |
| `test_contract_ownership_registry.py` | **9 / 9** |
| `test_contract_runtime.py` | passes (including `test_every_shipped_contract_is_valid_owned_and_resolvable`) |
| `test_context_generation.py`, `test_projection_gate.py` | pass |
| **Combined run** | **104 passed, 4 failed, 1 skipped, 458 subtests** |

The two formerly failing publication-dependent tests now pass **without altering their assertions**.

### Failed / skipped — classified, not hidden

- **4 × `test_reviewed_publication_delegation_requires_exact_caller_and_owner`** — **pre-existing**. Verified independent by restoring the pre-repair guard (identical 4 failures). They assert a producer-registry classification that is `None` in this tree. **Not repaired, not suppressed.**
- **`test_symlink_escape_is_refused` — skipped, not passed.** Directory symlinks need elevation on Windows. **Unverified coverage.**

---

## 5. Working tree — what is mine vs inherited

**I will not let this be misread.** Nothing is staged.

**Changed by my work this session-line:**
```
runtime/guarded_registry_projection.py          (custody guard repair)
scripts/build_contract_ownership_registry.py    (admitted main(), ownership rules, CONSUMERS table)
tests/test_contract_ownership_registry.py       (compatibility + version tests)
tests/test_publication_custody_guard.py         (NEW)
registry/contract_ownership.json                (214 records, published)
extension/src/mcpModelFabricBridge.js           (cancellation hook containment)
extension/tests/mcp-client-protocol-audit.test.js (hang fix)
docs/repair/evidence/day1-*.json / .txt         (evidence)
docs/repair/REV1XX_DAY1_*.md                     (handoffs)
```

**Inherited — untouched by me, preserve as-is:**
```
registry/test_profiles.json
runtime/verification_inputs.py
tests/test_verification_inputs.py
extension/src/agentHarness/*.js  (controller, console, register)
extension/tests/agent-console-*, gateway-catalog-binding, agent-service-model-selection
.gitattributes, .gitignore, docs/repair/{REPAIR_STATUS,SESSION_STATE,TRACKING_LOG}
≈157 untracked files under docs/repair/evidence/
large inherited `.audit-handoff` / custody relocations (many show as ` D`)
```

**Do not**: `git add -A`, reset, clean, merge, push, delete backup refs, or stage `.tmp/`, signing keys, or mutable `.agentic_engineering_os_px/` state. Many apparent deletions are **byte-preserving relocations** — check the mappings first.

---

## 6. What is left

### Immediate (blocking the certification sequence)

1. **`testing-governance` is still failing.** Last whole-section result: **6 failed** (from the governance handoff). Of those, the contract-corpus failure is **now resolved** by the publication, so rerun to get a true current count. Remaining known: two `test_test_profiles.py` group-index failures, `test_startup…bounded` (stale world-state release locator), `test_materialized_release_source…` (12 packaged evidence files vs empty `DECLARED_PACKAGED_EVIDENCE`), `test_every_executable_effect_surface_is_owned_and_bounded` (secure-publish unlink outside reclamation owner; custody classification drift).
2. **The 4 producer-registry failures** (`test_mutating_producer_registry_hardening.py`) — own diagnosis, own session.
3. **`px_world_state.json` projection is stale** — stores the old release locator. Refreshing it is a revision/generated-projection reconciliation step, **blocked while intake is open**.
4. **Windows symlink security case** — run on a host that permits symlinks.

### Controller / mesh
- Worker refresh/currentness and **persisted mesh restart/recovery fencing** — open. Mesh adapter-wait is done; the rest is untouched.
- A mock recovery check alone is insufficient for restart detection.

### Campaign-wide (untouched)
- 105-card review — **0 closed**.
- Production model-group commissioning, independent host recovery verification, provider settlement, missing historical evidence.
- Intake closure requires **explicit user authorization**.

### Downstream — do not start early
Revision reconciliation → all section receipts current → **one** full profile → **one** validation → **one** package → **one** install → installed-system operational test → **one** certification.

Canonical PX-OS-1067 next action, unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.

---

## 7. How to resume

1. Read `AGENTS.md`, this handoff, `docs/repair/evidence/day1-final-registry-publication-2026-10-29.json`, live `git status`, and `python -m runtime.cli processing-order --project . check --stage repair`.
2. **Mint a fresh checkpoint and admission** — nothing is open. Guard read/write/execute separately.
3. For a governed section: `.venv-repair/Scripts/python.exe .tmp/resume10/run_governance_external.py <name> --section -m runtime.cli test-section run <section>`. It now resolves the **live** open admission (or `PX_GOVERNANCE_ADMISSION`), so no stale snapshot.
4. For the registry: `.venv-repair/Scripts/python.exe scripts/build_contract_ownership_registry.py --admission-event-id <id>` — requires the three custody scopes.
5. Interpreters: `.venv-repair/Scripts/python.exe` (3.11.9) is a **dev** env, not the pinned release env. `engineering_bootstrap` assets are **not installed** here, so two remote-profile catalog tests fail environmentally — do not read that as a source regression.
6. Native sections must run **sequentially**; do not launch one while another is live. `testing-governance` takes ~6 minutes — start it hidden and poll the evidence file.

---

## 8. Evidence index

| File | Contents |
|---|---|
| `evidence/day1-final-registry-publication-2026-10-29.json` | **the publication**: hashes, readback, test outcomes, hash-change explanation |
| `evidence/day1-guard-repair-2026-10-29.json` | guard root cause, source diff, security tests, negative control |
| `evidence/day1-provenance-reconcile-2026-10-29.json` | provider-profile and generation-vector provenance decisions |
| `evidence/day1-v2-compat-authored-registry.json` | authored candidate verification (pre-publication) |
| `evidence/day1-ownership-classification-2026-10-29.json` | all 17 stale records classified |
| `evidence/day1-functional-owner-2026-10-29.json` | studio_models functional ownership |
| `evidence/day1-contract-corpus-ownership-red.json` | orphan contract diagnosis |
| `evidence/day1-v2-compat-publication-blocked-2026-10-29.json` | first blocked publication attempts |

Older evidence under `resume10-*` and `project-day1-*` names is retained; failed runs are intentionally kept and must not be presented as passes.

---

## 9. Resume update — mesh worker refresh repaired

The continuation from this full handoff repaired one additional source defect: `HarnessController.sendMeshTurn` skipped `refreshWorkers`, although single-turn dispatch already awaited it. It now awaits the same refresh hook **before creating a task/run or routing any branch**. A refresh rejection propagates without dispatch; an asynchronous refresh must acknowledge before dispatch; a worker disabled by refresh is excluded from the subsequent route.

Three new regressions in `extension/tests/agent-service-model-selection.test.js` failed against the prior source and pass with the one-line controller fix. The complete task-state/routing neighbor run passed **35 tests**. These are controlled adapters, not production model or installed-host acceptance. This fixes admission refresh at mesh entry; it does not establish continuous revalidation during a running mesh or solve persisted restart/recovery fencing.

Fresh native admission: checkpoint `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036349`, admission `...000000036350`, session `day1-mesh-refresh-20261029`, individually guarded read/write/execute for the repository and the existing registered external owned-temp root. Evidence: `evidence/day1-mesh-refresh-admission.json`. The native processing-order check explicitly allowed `repair` and retained **112 unresolved findings**, open intake and blocked downstream stages.

| Evidence basename under `evidence/` | Result |
|---|---|
| `resume10-day1-mesh-refresh-red` | All 3 new regressions failed before repair; causal failure, retained |
| `resume10-day1-mesh-refresh-green` | 35 passed |
| `resume10-day1-mesh-refresh-repair-phase` | Native repair stage allowed; downstream stages remain blocked |
| `resume10-day1-mesh-refresh-ui-event-integrity` | Governed section: 31 passed |
| `resume10-day1-mesh-refresh-agent-task-lifecycle` | Governed section: 43 passed |
| `resume10-day1-mesh-refresh-billing-settlement` | Governed section: 22 passed |
| `resume10-day1-mesh-refresh-agent-tool-authority` | Governed section: 67 passed |
| `resume10-day1-mesh-refresh-billing-accounting` | Governed section: 36 passed |

All five governed receipts report passed=true and execution_valid=true. All eight final owned runs report closed process trees and inactive process resources. Source was held fixed throughout the gates. Retention-required outer workspaces remain registered; do not delete them casually. Logs are retained byte-exact locally and verified against their proof hashes; if committing later, protect raw log bytes against Git line-ending conversion.

**Git remains `main @ a4bddfde`, with nothing staged.** This continuation did not commit the much larger inherited controller/test implementation to carry a one-line repair. Its own changes are the refresh line, the three new tests and this update/evidence. `evidence/day1-mesh-refresh-local-change.patch.txt` isolates this continuation's source delta against the inherited working-tree baseline, not against HEAD. `evidence/day1-mesh-refresh-verification.json` records current source hashes, proof hashes and section outcomes. The final native checkpoint and completed session closure are in `evidence/day1-mesh-refresh-final-checkpoint.json`; mint a fresh admission before more work.

The published registry still has SHA256 `02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`. No generated projection, reviewed producer fingerprint, ownership record or campaign state was refreshed. The four producer-registry failures remain pending their own source/authority review; do not mechanically replace reviewed fingerprints. No full testing-governance rerun, full profile, broad validation, package, installation, push or certification occurred in this continuation. Its next high-value work remains the current testing-governance count, producer-source review and genuine persisted mesh recovery fencing described above.


---

## 10. Latest continuation — custody boundary and producer approvals repaired

This section supersedes the older four-producer-failure status and the historical
"exact-or-narrower" custody description above. Campaign intake remains open,
112 findings remain unresolved, and independently reviewed closures remain 0/105.

**Fixed a real custody authorization defect.** `_admit_projection_write` previously
accepted a grant for a child of any required custody directory as a grant for the
whole directory. The old test with a "narrower" title omitted registry admission,
so it failed before exercising its claimed case. The test is now honestly named;
three additional genuine-ledger cases independently narrow registry, runtime-core
and resource-lifecycle while correctly admitting the other two roots. All three
failed before repair. Publication now requires each exact custody root explicitly;
neither an ancestor-only nor child-only grant substitutes. Absolute/relative root
declarations, exact admission identity, containment and native guards remain intact.

**Resolved the four producer-delegation failures through individual source review.**
The three small callers each have one delegated mutation; the contract-builder diff
replaces its old direct write with required admission and guarded publication.
The owner review traces admission, lease/quarantine checks, effect intent, owned
staging, byte readback, uncertain settlement and cleanup failures. Only these four
authored records were renewed: effect ownership, contract ownership, agency graph
and semantic index. Six other records and the comparison algorithm are unchanged.
Both caller- and owner-byte drift still fail closed. This is an authored source
approval repair, not a generated registry reconciliation or release approval.
Detailed old/new fingerprints, call locations, scope and limitations are in
`evidence/day1-producer-delegation-source-review.json`.

The agency and semantic CLI variants now have direct positive-routing and missing-
admission regressions in `test_guarded_projection_callers.py`. The three custody /
caller / producer suites and their owner/caller source dependencies are explicitly
registered in the existing testing-governance section. No member was removed and
no timeout increased. Focused result: **59 passed, 1 skipped**. The skipped Windows
symlink case remains unverified; it is not a pass or commissioned host evidence.

**Final governed testing-governance result: 1070 passed, 5 failed, 2 skipped.** Exit 1, no timeout,
duration 408.829 s. The section is still failed and
execution_valid=false. Native receipt reuse, if any, is listed in the verification
JSON; this does not claim every passing chunk was newly executed each time.

The five remaining failing tests are:

1. The two test-group index / receipt-status tests: generated index/parser identity
   remains stale; reconcile only at the authorized post-intake stage.
2. Startup boundedness: persisted world-state release detail locator remains stale.
3. Materialized-source completeness: package manifest declares 12 evidence files,
   while the test's historical-retirement constant expects zero. Resolve actual
   reference/package policy rather than treating retained receipts as fresh proof.
4. Effect-surface ownership: secure-publish's ungated prepared-file deletion,
   generated ownership drift and broader missing/stale producer custody remain.
   Six publisher delegation records were not renewed by this four-caller review.

**An introduced artifact error was corrected byte-exactly.** The previous
continuation stored a source diff as `.patch` in the evidence directory, which is
not an approved evidence suffix and caused two additional materialization failures.
The initial expanded gate truthfully recorded 11 failures. Two equal snapshots of
all 1293 evidence-tree entries, an immediate pre-move comparison and an after-move
comparison verified the rename to `day1-mesh-refresh-local-change.patch.txt` with
unchanged bytes and unchanged remaining evidence. Nothing was deleted. Receipt:
`evidence/day1-mesh-refresh-patch-retention.json`. The stable pre-renewal gate then
had nine failures (the five above and the four now-fixed producer failures).

Evidence basenames under `evidence/` (each run has `.json` proof and `.log` output):

- `resume10-day1-producer-custody-child-red`: three causal failures before repair.
- `resume10-day1-producer-custody-focused`: 51 passed, the four old approval
  failures, one skip; retained as the negative baseline.
- `resume10-day1-producer-custody-testing-governance`: initial 11-failure result.
- `resume10-day1-producer-custody-patch-retention`: byte-preserving evidence rename.
- `resume10-day1-producer-custody-testing-governance-stable`: nine-failure result.
- `resume10-day1-producer-delegation-renewal`: reviewed authored approvals applied.
- `resume10-day1-producer-delegation-green`: 59 passed, one skipped.
- `resume10-day1-producer-delegation-testing-governance`: an invalid invocation put
  the helper's `--section` flag in CLI arguments; rejected with exit 2 before tests.
  This is retained as a failed launch, not a gate result.
- `resume10-day1-producer-delegation-testing-governance-final`: the final whole-section result above.
- `day1-producer-custody-verification.json`: source and raw-proof hashes, precise
  failures, receipt reuse, reviewed and unrenewed caller lists.

Admission was checkpoint `...000000036353`, admission `...000000036354`, session
`day1-producer-custody-20261029`; source-review checkpoint `...000000036355` preceded
the authored approval change. Native read/write/execute guards passed separately.
Final checkpoint and completed session closure are retained in
`evidence/day1-producer-custody-final-checkpoint.json`. Obtain fresh admission for
subsequent work. All nine owned runs above closed their process trees and marked
resources inactive; retention-required outer workspaces remain registered.

Git remains `a4bddfde` with nothing staged. No commit, broad staging, reset,
cleanup, merge or push occurred. The inherited custody relocations and source
implementation remain intact. No generated registry was republished: the 214-record
contract registry still has SHA256 `02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`. No full profile, broad
validation, package, installation, installed-system test or certification occurred.
Persisted mesh restart/recovery fencing, packaging-policy resolution, safe atomic
failure-image custody and the wider campaign review remain open. The runtime
policy/guard edits and explicit test/profile additions are ready for source review;
do not sweep unrelated inherited changes into a commit.


---

## 11. Latest continuation — packaged-reference fixture corrected

The package-reference mismatch is resolved. `pyproject.toml` already declares ten
reference JSON receipts plus the archive-custody manifest and JSONL inventory.
`OWNER-FRESH-VALIDATION-001` gives historical evidence a reference/rollback-only
role and prohibits inherited certification claims; it does not delete those
manifest declarations. The old empty test constant incorrectly conflated the two.

`tests/test_release_artifacts.py` now has an explicit twelve-path golden set,
independent of the materializer's discovery code. The existing completeness test
checks the count and compares every copied reference's bytes with its source.
It additionally checks the copied validation policy still requires fresh execution
evidence, assigns historical data only the reference/rollback role, and prohibits
inheriting certification. Manifest, validation policy and materializer are unchanged;
no package inputs were added or removed and no historical receipt became fresh proof.

Focused source materialization: **3 passed, 54 deselected**. Evidence:
`resume10-day1-package-reference-materialization.json/.log`. The prior final
producer gate retains the causal `12 == 0` failure against the old expectation.

**Latest governed testing-governance: 1071 passed, 4
failed, 2 skipped**, plus the existing passing subtests.
Duration 246.234 s; exit 1, no timeout, section remains failed
and execution_valid=false. Evidence:
`resume10-day1-package-reference-testing-governance.json/.log`. Native reuse of
previously passing, input-bound chunks is recorded; this is not a claim that every
passing chunk was newly executed. The twelve-file failure no longer occurs.

The four remaining failing tests are the two generated group-index/status checks,
the stale startup world-state release locator, and executable effect-surface
ownership. The latter still includes actual secure-publish failure-image cleanup
and broader custody work; four failing tests do not mean only four project issues.
Generated reconciliation remains deferred while intake is open. The 112 findings,
0/105 independent closures, provider/host commissioning and full persisted mesh
restart/recovery review remain open.

Recovery source inspection confirmed `TaskStore._load` currently sets its recovery
flag only for worker-selected runs; mesh runs lack an equivalent persisted marker.
`sendMeshTurn` also needs task-wide active-owner and recovered-run fencing. A proper
repair must bind dispatch kind before durable acknowledgment, handle legacy
unmarked snapshots conservatively, prevent cross-mode rebinding, and prove cold
process restart with the real DurableTaskState owner. A mock flag assertion alone
does not close that requirement. No recovery code was changed in this continuation.

Native session `day1-package-reference-20261029`: checkpoint `...000000036358`,
admission `...000000036359`, individually guarded read/write/execute on the existing
repository/external-owned-temp scopes. Admission and verification are in
`evidence/day1-package-reference-admission.json` and
`evidence/day1-package-reference-verification.json`. Final checkpoint/session closure
is in `evidence/day1-package-reference-final-checkpoint.json`; mint fresh admission
before subsequent work. Both final owned runs closed their trees and marked
resources inactive. Retention-required outer workspaces remain registered.

Nothing is staged or newly committed; main remains `a4bddfde`. This continuation
changes only the release-artifact test and its evidence/handoff, preserving the
larger inherited dirty tree. The contract registry still has SHA256 `02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`.
No generated registry refresh, package, installation, broad validation, full profile,
push or certification occurred. Latest source review and repair state is in
sections 9–11; earlier failure counts are historical snapshots.


---

## 12. Latest continuation — startup conformance, owned-prepared custody, and the real reason the index could not be rebuilt

This continuation started from §11 with four remaining testing-governance failures and did
not assume any earlier conclusion. Each was reproduced first and classified against live
source. Three were repaired; one is an authored-review blocker and is **not** repaired.

### 12.1 What was actually wrong (measured, not inherited)

1. **The test-group index could not be rebuilt at all.** This is the root of the two
   `test_test_profiles.py` failures. The index's recorded `dependency_parser` is
   `python 3.14.5 / eef89784…` while the live interpreter is `3.11.9 / 850f2260…`, so
   `resolve_groups` refused it. But the *guard* was the smaller defect: the guarded reindex
   (`scripts/build_test_group_index.py`) died with `source AST node budget exhausted`.
   Measured directly: the live capture is **2,112,900 AST nodes over 1,346 files**, while
   `MAX_AST_NODES` was **2,100,000**. The capture stopped at *file 1,586 of 2,581* — it died
   part-way through `tests/`, so no index could ever be produced with the reviewed bound.
   Earlier headline section counts that "passed" did so by reusing input-bound receipts;
   they were never live for this denominator.
2. **`startup` failed for any project that holds a world-state image.** `runtime.cli startup
   --project <project>` returned exit 1 with `invalid world state: detail locators must be
   canonical metadata paths`. `load_world_state_for_startup` already treats a *missing*
   projection as `UNVERIFIED`, but raised on a project-held image whose release locator is
   canonical somewhere else — which is the normal case, because a project holds no Pacify-X
   release campaign. Discovered by running the command, not by reading the failure report.
3. **`runtime/secure_publish.py:166` was a refused destructive surface.** Its `finally`
   unlinks the random `.<name>.<uuid>.prepared` image it created; the effect owner reported
   `hard-delete surface is prohibited` because the module was absent from
   `RECOVERABLE_RECLAMATION_OWNERS`, unlike every other atomic-write owner.

### 12.2 Repairs (three source edits, each proven red→green)

| Source | Repair | Red evidence |
|---|---|---|
| `runtime/world_state.py` | `WorldStateRejected` (a `ValueError` subclass) marks only the "cannot be attributed to this owner" rejections (schema, detail locators). Startup discards those exactly like a missing image: `UNVERIFIED`, reason `world_state_unusable`, `world_state=None`. `stale_source` and `hash` are deliberately **not** subclassed and still fail closed with no fallback. | `test_startup_discards_a_project_held_image_that_cannot_hydrate` failed before the change |
| `runtime/effect_surface.py` | Registered `runtime/secure_publish.py` under `policies/artifact-preservation.json`, matching `workspace_manager.py` and the other atomic-write owners. Classification rule unchanged; destination images are never deleted. | `test_secure_publish_owned_prepared_cleanup_is_recoverable_reclamation` failed (`KeyError`) |
| `runtime/verification_inputs.py` | `MAX_AST_NODES` 2,100,000 → 2,150,000, with the measured closure (2,112,900) and 37,100-node headroom recorded beside the bound. No validator, file, byte, entry or membership bound relaxed; no custody root excluded. | guarded reindex raised `source AST node budget exhausted` at 2,099,026 nodes |

A negative control (`test_startup_still_fails_closed_on_a_tampered_canonical_image`) passes
**before and after** the world-state change: a canonical image edited after sealing still
raises `invalid world state: hash`, and one claiming another revision still raises
`stale_source`. The repair adds a fallback; it does not weaken tamper detection.

### 12.3 Generated projection reconciled — one target only

`registry/test_group_index.json` was regenerated through the **guarded** publisher:

```
scripts/build_test_group_index.py --admission-event-id gap-event:...:000000036366
```

This is the single revision/generated-projection reconciliation for the index and nothing
else. **No other projection, ownership registry, producer fingerprint, revision, or campaign
state was refreshed.** The contract registry still has SHA256
`02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`.

### 12.4 Governed result — 4 failures down to 1

`test-section run testing-governance`, receipt `cd55604f…0619`, 334.531 s, exit 1,
`passed=false`, `execution_valid=false`. `chunk-01` is a **reused** input-bound
receipt and was not re-executed this run; chunks 02–07 executed live:

| Chunk | Members | Result | Live |
|---|---|---|---|
| chunk-01 | 8 | passed | no (reused) |
| **chunk-02** | 8 | **1 failed, 191 passed, 1 skipped in 162.37s** | yes |
| chunk-03 | 8 | passed | yes |
| chunk-04 | 8 | passed | yes |
| chunk-05 | 8 | passed | yes |
| chunk-06 | 8 | passed | yes |
| chunk-07 | 1 | passed | yes |

Exactly one node still fails. The four failures recorded in §11 are gone: both
test-group index/status tests and the startup boundedness test now pass.
**This is not a pass and not certification** — the section remains failed with
`execution_valid=false`.

### 12.4.1 What is still failing, and why it was not "fixed"


`tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`
still fails. Its 215 reported errors are **not** one defect:

- **authored producer-custody review** — dozens of producers have no current source-backed
  classification (`runtime/agent_runtime.py`, `runtime/process_supervisor.py`,
  `scripts/clean_source_export.py`, …), and several are unclassified by discovery
  (`runtime/gremlin/authorization.py`, `runtime/memory_broker.py`, `scripts/rollout/*`);
- **generated registries remain stale** — `registry/effect_surface_ownership.json` and
  `registry/mutating_producers.json` are generated projections of that same unreviewed state.

Relabelling these producers or republishing their fingerprints without an individual source
review is exactly what the earlier handoffs prohibit. This needs its own bounded review
session with its own admission; it is recorded as the remaining blocker, not hidden.

### 12.5 Admission and effects

Two bounded sessions, because the guarded publisher refuses a repository-root write grant
and scope expansion requires closing the prior session:

| Session | Checkpoint | Admission | Scopes |
|---|---|---|---|
| `day1-startup-custody-20261029` | `…000000036362` | `…000000036363` | read/write: repository + external owned temp |
| `day1-publication-scope-20261029` | `…000000036365` | `…000000036366` | write: `registry`, `runtime-core`, `resource-lifecycle` exactly |

Every effect was guarded separately (`guard-work --effect read|write|execute`, each
`valid: true`) before use. Evidence: `evidence/day1-startup-custody-verification.json`, with
`resume10-day1-startup-custody-*.{json,log}` for the focused and governed runs.

The governed section was launched detached (a foreground call is killed by the 120 s
terminal limit) through an adaptation of `.tmp/resume10/run_governance_external.py` that
keeps its supervision, ownership, retention and log-hashing contract and only substitutes
this session's exact scopes. Result recorded in
`evidence/day1-startup-custody-verification.json` (receipt `cd55604f…0619`; evidence
`resume10-day1-startup-custody-testing-governance.{json,log}`, proof log SHA256
`14cd81f8…1150`, tree closed, resource inactive).

### 12.6 Unchanged / not done

Nothing staged, nothing committed; `main` remains `a4bddfde`. No mechanical fingerprint
renewal, no effect-surface or mutating-producer republish, no revision reconciliation, no
full profile, validation, package, install, certification or push. Intake remains open with
112 unresolved findings and 0/105 reviewed closures; provider/host commissioning and
persisted mesh restart/recovery fencing remain open from §9–§11.
