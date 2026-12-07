> **START HERE: `docs/repair/CONTINUATION_BRIEF_20261130.md`** — it contains the owner's
> already-made decisions (do not re-ask), the exact ordered commands, the gotchas that cost
> three candidates, measured budgets, environment facts, and completion criteria. This handoff
> below is supporting history.

## Authoritative continuation - 2026-11-30 (end of session), 093u prepared, one ordered step remains

**Read this section first. It supersedes every section below.**

### Ground truth right now (all verified this session)

| Item | State |
|---|---|
| Campaign `pacify-x-private-20261122-093u` | **cleared, unused**, apply_count 0, no identity, no claim |
| Current freeze | `.tmp/093u_source_freeze.json` -> `68e0bd1e...`, 15,338 files, **drift 0** at capture |
| Open admissions | **none** |
| Scope quarantines | **0 total, 0 held** |
| Custody | active_processes 0, active_paths 0, cleanup_pending 0, cleanup_failures 0 |
| Symlink security tests | **executed and PASSED** (2 tests) - the old skip classification is superseded |
| Incomplete-marker review | **126/126 reviewed**, 16 intentional, 4 stale retired, `audit_complete: true` |
| Generated artifacts | 16 of 21 green; **5 ownership projections stale** (see below) |

### The real blocker, now understood and half-fixed

`reconcile` failed for 093t-adjacent candidates because of a **self-reference**: the
registry-envelope inventory enumerated *every* freeze receipt under
`registry/source-freeze/current-campaign/*/receipt-*.json` (46 directories and growing).
Capturing a freeze added a receipt, which changed the inventory that same freeze had just
captured, so reconcile's post-audit could never agree with itself. This is the same class as
candidate `c`'s "freeze/inventory self-reference".

**Fixed this session (authored source, reviewed rationale in the code comments):**

1. `scripts/build_registry_envelope_inventory.py` - enumerates only the **active campaign's**
   receipt(s), not the historical accumulation.
2. `runtime/release_source_identity.py` - new `current_campaign_freeze_receipts()` and
   `_active_freeze_receipts()`, falling back to the newest receipt when no identity is bound.

Verified effect: inventory 194 -> 98 records and stable across freeze captures.

### Exactly what remains (do these in this order; skipping any step is what consumed 093u)

Because two files changed, five ownership projections are stale - their `input_sha256` covers
those files. They are: `python_surface_ownership`, `effect_surface_ownership`,
`dependency_ownership`, `artifact_reachability`, `test_group_index`.

1. **Review the two changed files** and retain real review evidence.
2. **Refresh the reviewed producer custody pins** (`REVIEWED_PRODUCER_CUSTODY`,
   `DECLARED_OUTPUT_TARGET_RECONCILED`) in `runtime/mutating_producer_custody_reviewed.py`.
   Do not blindly rehash - inspect the diff.
3. **Republish in dependency order**: python surface -> effect surface -> dependency ownership ->
   artifact reachability -> test group index LAST (it hashes every group input).
4. **Re-freeze** (capture AFTER republishing), verify drift 0.
5. **Rebuild the 093u config** from the build spec against the new freeze
   (`.tmp/build_093u.py` does this; it needs the old config pair removed first, retaining copies).
6. **Hygiene then readiness back to back** - hygiene re-checks live state, so any change between
   them invalidates it: `.tmp/093u_hygiene.py rN`, then `--check`.
7. **Walk**: `.tmp/093u_launch.py` (detached; survives a closing shell). Move any prior
   `.tmp/093u-campaign-report.json` aside first or the runner refuses.

### Gotchas that cost candidates 093t and 093u (do not repeat)

- The runner opens **one admission per stage itself**. Never pre-open an admission before
  `--execute-all`; it fails with "mutating work admission conflicts with an open admission".
- Hygiene must be regenerated **immediately** before `--check`; the guard re-reads it live.
- The projection driver needs, in order: a fresh unexpired admission, write scopes including
  `.agentic_engineering_os_px` **and** `.../runtime-core`, read scope including
  `%USERPROFILE%/AppData/Local/Pacify-X/authority-keys`, and `PX_STUDIO_KEY_ROOT` from
  `studio_authority_locator_environment()`, plus `PX_GREMLIN_RECOVERY_VERIFIER`.
- `current_evidence_index` publishes with exit 2 until a walk completes. That is expected; do
  not treat it as a defect or try to force it.
- Never write a doc into `docs/` after capturing a freeze - it drifts authored source. Capture
  the freeze **last**.

### Stage budgets - measured, not guessed

`structural-adversarial` measured **1,247 s** against a 1,200 s budget and was terminated 47 s
over, which unsettled nested custody and surfaced as the opaque
"owner resources did not close after exit". Raised to **1,900 s**, giving
`__sequential_stage__ = 15,490 s` against the contract cap of 15,600 s. Do **not** raise it
further without also raising `STAGE_TIMEOUT_LIMITS` in `runtime/certification_contract.py` -
ethe builder refuses anything above 15,600.

### Deferred defect (recorded, not fixed)

`runtime/process_supervisor.py::execution_fence` rewrites every currentness exception as
`PermissionError("process currentness owner rejected <Type>")`, discarding the originating
exception. That opacity cost candidates `n`, `q` and 093t their diagnosis. Fixing it is a
reviewed-source change and is **not** required to complete the walk.

---

## Superseded - 2026-11-30, candidate t prepared; walk not yet run

> The section below is retained for history. Its "source is unchanged" statement is no longer
true: authored changes were made later this session (see the section above).

**Source is unchanged. The s freeze remains the live freeze and was never re-captured.**
`.tmp/093s_source_freeze.json` -> receipt `receipt-1313a863...`, file sha `29e196ad...`, frozen
tree `7c184b77...` (15,335 files, drift 0); producer registry 357 valid, generated-artifact
audit all 21 passing. Every transition below was runtime state under
`.agentic_engineering_os_px/`; no authored byte changed.

### What actually happened to s

The s candidate passed archive_clear/reconcile/identity, then its sections owner (pid 22452)
wrote its `running` marker, claimed the stage and died at 04:14:09Z while registering its
first child. The child pid was never live and no section evidence was written. That attempt
was retired honestly: stale marker and never-started claim registry archived to `.tmp`, owner
custody closed by the canonical persisted-absence reconciliation
(`cleanup-07c1f26919d947d79b82ea24a1b74f01`, resources_reclaimed=1, dry_run=false), all
counters zero. Evidence `.tmp/093s-sections-stale-recovery.json`.

Sequence of record for the repair (all retained, none replayed): `.tmp/093s-claim-closure.json`
(sections claim closed passed=false), `.tmp/093s-prerun-reset.json` (s archived with its
pre-identity marker; canonical archive written), `.tmp/093s-2-retirement.json` and the full
record backup `.tmp/093s-2-retired-campaign-record.json` for the interim successor that ran no
stage, `.tmp/093t-prep-state.json`, `.tmp/093t-live-successor.json`.

### Candidate t (predecessor s) is prepared and verified

`.tmp/093t_config_location.json` -> base
`configurations/095a75e831a832b4df720c535b75f78913642475d86bda91da9c3d3b4244362a`,
built at its closed locator from `.tmp/093s_source_freeze.json`. Observed results:
config build exit 0; quarantine valid; quarantine validation valid; **hygiene passed every
assertion including the 13 (0 blocking) stale predecessor receipts and projection
consistency**; readiness prints `valid: true`, `errors: []`, `next_step: reconcile`;
campaign `pacify-x-private-20261122-093t` is cleared/unused/identity-null and
`already_established_successor` is true; repair phase repair_frozen; all resource counters
zero; no open admissions. Evidence `.tmp/093t-final-state.json` (valid true).

### The reconcile "failure" was not a reconcile result

Two walk attempts recorded `reconcile: failed`. The failed entry's own `details.error` is
**"owner log already exists"** - the stage owner's fail-closed precondition, raised before it
executed anything. A zero-byte `px1067-private-093t-reconcile.log` from the first interrupted
attempt caused it. That log is archived at `.tmp/093t-reconcile.log.interrupted`; the
no-effect journal entry was removed under `.tmp/093t-final-state.json` and its pre-removal
journal retained at `.tmp/093t-automation-state-pre-final.json`. **No test failed, no source
drift occurred, and no reconcile effect exists.** archive_clear's passed record and log digest
are retained.

### Remaining work - one command, in a shell that will not be killed

The 093t walk was never completed: no full_profile, validate, package, install,
installed_operational, card_reconcile, preflight or finalize ran. The interactive shell used
for this session is terminated at ~2 minutes, which is shorter than the sections stage, so the
walk must be driven from an ordinary long-lived terminal:

```powershell
$env:PATH += ';C:\Program Files\nodejs'
$env:PX_GREMLIN_RECOVERY_VERIFIER='runtime.gremlin.recovery_verifier_console:console_human_approval_verifier'
& '%USERPROFILE%\AppData\Local\Programs\Python\Python314\python.exe' -B scripts/run_release_candidate.py `
  --config .agentic_engineering_os_px/runtime-core/release/configurations/095a75e831a832b4df720c535b75f78913642475d86bda91da9c3d3b4244362a/automation.json `
  --execute-all --confirm-candidate pacify-x-private-20261122-093t --gap-id PX-OS-1067 `
  --campaign-report .tmp/093t-campaign-report.json
```

Do not pre-open an admission: the runner opens one per stage itself, and a pre-opened
admission makes archive_clear fail with "mutating work admission conflicts with an open
admission for the active gap". Do not delete the campaign report path mid-run; move an old
report aside first. If a stage fails, retain its log and receipt and stop - do not replay.

Still required after the walk: exact VSIX sha256/size from package, private 0.9.3 install,
installed operational acceptance on Windows and Ubuntu WSL, certificate verification via
`runtime.release_certification.verify_release_certificate`, truthful closure, then the
separately-admitted Git integration. No release, install or certificate success is claimed.

---

## Implemented s disk-envelope repair and recovery - 2026-11-28

Cause confirmed: registered derived-integrity workspace27197662976bytes (25.3GiB), within its registered6-unit48GiB allowance but above outer wrapper8GiB. Implemented release_command_disk_work_units: full_profile sums registered group disk_work_units plus cross-group1; aggregate_test_disk_consumption_limit feeds native supervision budget. Current16units ->128GiB outer; ordinary commands remain8GiB and child ceilings unchanged. Whole-volume fallback remains; unrelated disk activity is not established as cause. No clock/currentness/Job gate removed.

**36 focused tests passed in61.75s**, elapsed72.87s; native tree closed/workspace reclaimed (.tmp/093s-profile-disk-causal.json). Regression proves native single-unit overrun terminates/closes, aggregate same usage passes, policy units compose and invalid units reject. Durable review/source SHA/evidence: docs/repair/evidence/px1067-finish-2026-11-11/nov28-full-profile-disk-envelope.json.

Actual r cleanup COMPLETED: verified Job-zero proof06f70fe35e3942cf4ad3d1320696289afcc7e0240c057ae30e2a29e46a4c6d59; no held quarantines. Two absent process records retired; exact inner/outer workspaces reclaimed natively,27197662976bytes; all resource counters zero. .tmp/093s-r-owned-closure.json and evidence/release/px1067-private-093r-terminal-cleanup.json. Partial receipts retained in evidence/release/px1067-private-093r-partial-profile.json. Initial rewind refused still-claimed full_profile. Canonical finish_release_stage(False) then failed-stage rewind passed sections_current ->repair_frozen (.tmp/093s-r-claim-failed.json, .tmp/093s-rewind.json). No replay.

Canonical s reconciliation COMPLETED (session27823 exit0):357 valid/all21 checks passing, .tmp/093s-final-producer-check.json and .tmp/093s-pre-freeze-audit.json. git diff --check for changed code passed. Final authored handoff update complete. Current repository-only admission037142 in .tmp/093s_admission.json (read live; cleanup session completed). Next .tmp/093s_reconcile.py ->357/all21; final authored handoff edit; .tmp/093s_freezeprep.py ->NEW freeze then dynamic inventory/index AFTER capture, equality/357/all21/resource zeros; only then .tmp/prepare_successor_completion.py --suffix s --predecessor r --source-freeze .tmp/093s_source_freeze.json --audit .tmp/093s-generated-audit.json. Planned until observed. Preserve r. Main handoff fixed after s freeze; live progress evidence/release/px1067-private-093s-execution-handoff.md. Full successful release/certificate/VSIX/private installed operational checks and reviewed Git integration still required; no completion claimed.

---

## Authoritative continuation - 2026-11-28 noon, terminal r / successor s diagnosis

**r is terminal failed; do not replay r or helper43460.** Report `.tmp/093r-campaign-report.json` finished17:06:56Z (12:06EST): archive_clear/reconcile/identity AND entire sections stage passed. Sections owner finished all required current receipts and its phase postcondition, duration5139.034s. All14 newly executed section command logs are retained in r config; earlier live observations listing10 are historical. Full_profile then terminated after2785.175s. No validate/package/install/installed-operational/certificate stages executed. No VSIX/install/repository completion is claimed.

Exact native cause: `disk_budget_exceeded`, tree_closed=true, exit3221225786; `.agentic_engineering_os_px/runtime-core/release/processes/8dd939d6d850c4b5a443ce7ed4b3aecf14069249798277a9b9c23c30c18a0888/cleanup-receipts/process-04d4e855f662449eb1d872c637818cba.json`. Duration2647.775s, zero stdout/stderr, native start16:21:51Z/end17:05:58Z. Command log `pacify-x-private-20261122-093r-full_profile.log` preserves typed terminal footer. Outer owner subsequently reports resources not closed. Do not label this as a test assertion or source drift. Native supervisor defaults8GiB. Release command action currently omits explicit disk_consumption_paths, therefore supervisor fallback measures whole-volume free-space reduction. Investigate actual accounting and owned temp/resource records before deciding correction; external disk activity has not yet been established as cause, and no ceiling bypass is authorized.

Current fresh repair admission is recorded in `.tmp/093s_admission.json`; read live ledger and guard exact effects. r full-profile admission037134 closedcancelled037135, checkpoint037136. Next: retain native receipts/partial full-profile evidence; inspect held quarantines and owned resources; settle only via independently authenticated native closure; reclaim only exact registered owned ephemerals under admitted scopes; canonical failed-stage rewind. Repair causal accounting defect if established, run owned focused regressions and governed affected gates. No terminal replay or speculative broad profile rerun. Then canonical producer/dependency/reachability/inventory/test-index reconciliation, all357/all21; final authored handoff update before NEW s freeze, dynamic inventory/index AFTER freeze, live equality/resource zeros; fresh successor s/predecessor r only after all checks. s controls/freeze/preparation do not exist yet.

Still required: successful complete stage walk through finalize, certificate verification, exact VSIX hash/size, private0.9.3 installation and installed operational acceptance, truthful native/admission closure, reviewed intended Git commit/main integration and remote convergence. Preserve unrelated files; no reset/clean/force-push/Marketplace. Live s continuation belongs under evidence/release after its future freeze; update this authored handoff during current repair.

---

## Authoritative continuation - 2026-11-28, terminal q / successor r

**q is terminal failed; never replay q or helper session72014.** Report `.tmp/093q-campaign-report.json` finished 2026-11-27T23:50:25Z: archive_clear/reconcile/identity passed; sections failed after3580s; no later stage executed. Six new section logs completed through host-containment. model-group-execution native supervision failed currentness; its per-command log was not published. Native failure receipt records904.335s elapsed, tree_closed=true, context deadline23:47:55Z, native settlement23:48:36Z. This is consistent with bounded authority expiry after slow setup/currentness; the retained failure does not disclose the exact rejected callback reason. Do not claim a test assertion failure or source drift. Independently re-read q freeze is fully live-equal: zero changed/missing/added, retained archive valid/recoverable. Do not widen clocks or bypass currentness from inference alone.

Fresh owned focused model-group suite **95 passed in25.37s**, elapsed34.22s, native tree closed and managed workspace reclaimed: `.tmp/093r-model-group-causal.json`. No production source repair was needed for those tests. Both q quarantines resolved using independently authenticated schema1 native Job-zero proof; intents failed, leases released. q's exact owned pytest workspace reclaimed natively. Settlement `.tmp/093r-q-settlement.json`; failed-stage rewind `.tmp/093r-rewind.json`; require actual passing results and zero owned-resource counters. Current repair admission **37118** (`.tmp/093r_admission.json`);037114 superseded by037116 for exact external workspace cleanup;037116 now completed. Canonical publication uses repository-only write scope; the initial r publisher rejected the completed external cleanup scope before publication. Re-read live ledger before effects.

Canonical r reconciliation COMPLETED (session72915 exit0): all357 producers valid and all21 generated-artifact checks passing, `.tmp/093r-final-producer-check.json` and `.tmp/093r-pre-freeze-audit.json`. Current admission037118. Final authored handoff edit complete. Next use NEW successor r, predecessor q, preserving every failed candidate/control/log. `.tmp/093r_reconcile.py`: canonical producers, dependency ownership before reachability, envelope inventory and test index; require357 valid/all21. Final authored handoff edits precede `.tmp/093r_freezeprep.py`; finalfreeze then dynamic inventory/index publication, live equality,357/all21/resource zeros. Then only `.tmp/prepare_successor_completion.py --suffix r --predecessor q --source-freeze .tmp/093r_source_freeze.json --audit .tmp/093r-generated-audit.json`. These are planned artifacts until produced: inspect actual exit/results. During frozen execution update `evidence/release/px1067-private-093r-execution-handoff.md`, not this authored file. If r fails again, retain native timing/output and diagnose before further successor; no terminal replay or blind ceiling growth.

Still required: entire stage walk exit0 through finalize, independently verified certificate and exact VSIX hash/size, private0.9.3 installation and installed operational acceptance, truthful custody/admission closure, reviewed intended Git commit/main integration and verified remote convergence. None is claimed complete. Preserve unrelated dirty files, no reset/clean/force push or Marketplace publication. Prior Git facts below are observations only; refresh refs under separate network admission before integration.

---

## Authoritative continuation - 2026-11-27 evening, interrupted p / successor q

**p is terminal interrupted/failed; never replay p or session82764.** Actual Windows reboot: retained native custody boot18, current native BootId19. No release processes survived. Ten new section command logs passed (dashboard/event/execution-placement/host-containment/release-lifecycle/revision-lifecycle/runtime-domain-contracts/secure-persistence/source-authority/source-inventory); studio-memory-graph interrupted during chunk09 receipt publication. No whole-sections success, full profile, validation, package, install or certificate. Historical `.tmp/093p-campaign-report.json` remains unfinished (it cannot imply success); canonical automation Journal and release claim now terminal failed via their owners. Preserve original logs, claims and observation `evidence/release/px1067-private-093p-reboot-observation.json`.

Admission037094 closed cancelled; exact active checkpoint037096; current repair **037097**, `.tmp/093q_admission.json` (read live before effects). Repair: native ResourceManager can recover physical closure after an independently observed strictly increasing BootId on the same Windows host. Distinct signed schema2 boot-transition proof; exact custody identity retained, authority_granted=false, current boot rechecked when resolving. Existing schema1 Job-zero validation unchanged. Same/older/foreign/missing boot or signature/identity ambiguity fail closed; do not fabricate Job-zero or resolve same-boot owner loss from mere PID absence.

Final focused suite **50 passed in14.32s** (`.tmp/093q-reboot-final-tests.json`), owned tree closed/workspace reclaimed. Actual production recovery PASSED: both p studio quarantines independently resolved from native18->19 proof; outer stage process retired from proven absence; prepared receipt tmp resource closed only via native reclamation after verifying actual published chunk09 receipt. All active/reclaimable/pending/failure resource counters zero. Canonical finish_release_stage(False), automation Journal.finish(False) and failed-stage rewind passed, repair_frozen. Full settlement `.tmp/093q-p-interruption-settlement.json`; durable review `docs/repair/evidence/px1067-finish-2026-11-11/nov27-native-reboot-closure-recovery.json`. No synthetic fixture is production evidence.

Canonical `.tmp/093q_reconcile.py` completed (session42232 exit0): **357 valid**, zero stale/unclassified, **all21 audit checks passing**. Evidence `.tmp/093q-final-producer-check.json` and `.tmp/093q-pre-freeze-audit.json`. Final authored handoff edit is complete. Then `.tmp/093q_freezeprep.py`: finalfreeze after authored edits, dynamic envelope inventory/test index AFTER capture, live equality,357/all21/resource zeros. Fresh helper only: `.tmp/prepare_successor_completion.py --suffix q --predecessor p --source-freeze .tmp/093q_source_freeze.json --audit .tmp/093q-generated-audit.json`. Keep authored handoff fixed after capture; live updates belong in `evidence/release/px1067-private-093q-execution-handoff.md`. Do not launch duplicate or replay terminal suffixes. Inspect report/processes on resume, especially after a reboot. Finish full stage walk, actual certificate/VSIX/install/operational checks, truthful closure and reviewed Git integration. No completion claim yet.

---

## Authoritative continuation - 2026-11-27, terminal o / successor p repair

**o is terminal; do not replay candidate o or session85660.** `.tmp/093o-campaign-report.json` finished13:07:05Z: archive_clear/reconcile/identity passed; sections failed; no full profile, validation, package, install or certification. Eleven new section command logs passed. testing-governance chunk02 failed one existing regression (`test_governance_and_receipt_progress_cannot_mutate_frozen_product_identity`), 254 passed: KeyError for registry/completion_status.json. Remaining chunks passed. Earlier live progress is historical.

Cause and implemented repair under admission037079 (`.tmp/093p_admission.json`): authored source-boundary correctly excludes completion_status.json, but release-artifact walk must retain its explicit control_output inventory disposition. Added that exact path to `_RELEASE_VISIBLE_CONTROL_PROJECTIONS`; no prefix exclusion or hashing of mutable bytes. Existing regression exercises product digest stability AND explicit inventory presence. Also corrected native terminal settlement: authenticated `read_physical_process_tree_closure` returns a proof body, without status-wrapper valid/tree_closed fields; those nonexistent fields previously skipped quarantine resolution and masked the test failure. Native resolve_quarantine is now called directly after authenticated read and independently reauthenticates proof; ambiguity still raises before release. No authority/fence removal or terminal retry.

Actual o closure completed: `.tmp/093p-o-quarantine-closure.json` retains native Job proof ed29b4a9f2b350380cfc4adb1110896bc78fd9aa8cc7cb52c1e259cb9469b9a8, both leases resolved/released, intents failed. Global resource counters were zero before new focused runs. Canonical failed-stage rewind PASSED (`.tmp/093p-rewind.json`), revision_reconciled -> repair_frozen, retaining failed o controls. No orphan claim existed.

Focused owned suites completed: **140 passed** inventory/source suite, **21 passed** final native custody suite, **161 total**. Both native trees closed and temporary workspaces reclaimed. Actual final custody evidence `.tmp/093p-terminal-custody-final.json`; two intermediate failed fixtures remain retained. Admission **037081** supersedes closed037079 and adds exact tests/test_scope_quarantine.py repair scope. Pure increment permission is correctly asserted to create no mutation leases/intents while native cleanup receipt proves closure; unsupported mutation uses existing controlled non-pure executor fixture. Historical run locators: `.tmp/093p_causal.py` session33671 -> `.tmp/093p-source-custody-tests.json`; `.tmp/093p_terminal_causal.py` session3379 -> `.tmp/093p-terminal-custody-tests.json`. Inspect actual exit/result, do not assume pass. Source review: `docs/repair/evidence/px1067-finish-2026-11-11/nov27-completion-inventory-native-closure.json`.

Canonical reconciliation completed (session84827 exit0): producer registry **357 valid** (295 exempt/62 leased, zero stale), generated-artifact audit **all21 passing**, `.tmp/093p-final-producer-check.json` and `.tmp/093p-pre-freeze-audit.json`. Initial stale source hashes retained in `.tmp/093p-stale-producer-check.json`; fixed `.tmp/093p_reconcile.py` now canonically publishes mutating-producer registry before dependent inventories. Focused suites and this final authored handoff edit are complete. Then `.tmp/093p_freezeprep.py`, require source equality, generated all21 after inventory publication, zero owned resource counters. Then fresh `.tmp/prepare_successor_completion.py --suffix p --predecessor o --source-freeze .tmp/093p_source_freeze.json --audit .tmp/093p-generated-audit.json`. Keep authored handoff fixed after freeze, live progress in `evidence/release/px1067-private-093p-execution-handoff.md`. All remaining stage walk, certificate/exact VSIX/install/operational verification and reviewed Git integration remain required. Prior Git observations/HTTPS fallback below remain applicable but remote refs must be refreshed before integration. No release success claimed.

---

## Authoritative continuation ? 2026-11-27, terminal n / successor o repair

**n is terminal; do not replay it or unified session59842.** All29 section commands AND the final sections phase/currentness postcondition passed, confirming the prior revision fingerprint repair. Full_profile then terminated at 2026-11-27T09:22:17Z with `owner resources did not close after exit`; retained owner log says `PermissionError: process currentness owner rejected PermissionError`. No validation, package, install or certification occurred. Report `.tmp/093n-campaign-report.json`; automation admission037048 closed cancelled, checkpoint037050.

Exact cause verified before edits: native CLI group-refresh refreshes `registry/completion_status.json` just before derived-integrity at 09:21:57Z. This generated non-certifying projection was erroneously AUTHORED. Full n freeze verification found exactly1 changed file (that JSON), no added/missing; archive still valid/recoverable. Native source fence correctly rejected it ~10seconds later and killed the owned tree before nested finally blocks could close ledger entries. `.tmp/093o-completion-source-drift.json` binds expected/actual file SHAs and writer. Slow diagnostic reads completed; there was no permanently blocked source file.

Repair implemented: exact runtime-state boundary rule for `registry/completion_status.json`, canonical owner `scripts/build_completion_status.py`; no prefix exclusion. Regression proves rewriting projection preserves authored hashes while policy neighbors and similarly named backups remain authored and policy edits invalidate identity. Focused owned suite **97 passed in60.10s**, native process tree closed and managed workspace reclaimed: `.tmp/093o-source-custody-tests.json` (session46675 completed exit0). Review evidence: `docs/repair/evidence/px1067-finish-2026-11-11/nov27-completion-projection-source-boundary.json`.

Closure completed honestly under **037053** (`.tmp/093o_admission.json`), superseding closed037051. Native absent-process retirement and gated nested-then-parent workspace reclamation retained receipts in `.tmp/093o-n-owned-closure.json`; all active/reclaimable/pending/failure resource counters zero. Both held full-profile execute/log quarantines resolved from independently authenticated native Windows Job-zero proof `afff53e6d215ae77c1fe963b27f1286d4193fabfdd70e0e8423300f4c7228b9b`; intents failed, no retry/replay (`.tmp/093o-n-quarantine-closure.json`). Do not delete/recreate n controls or fabricate missing stdout.

Current reconciliation admission is **037055**, `.tmp/093o_admission.json`; completed037053 contained the exact external cleanup scope, which was removed before canonical registry publication (that publisher requires repository-only write scopes). Canonical publication and explicit validation passed **all357**, zero stale/unclassified (`.tmp/093o-producer-check.json`). Actual recovery: full_profile was orphaned CLAIMED, not pending. Native `release_orphaned_release_stage_claim` passed (`.tmp/093o-orphan-claim-release.json`), preserving the released claim; invalid-active retained-prefix rewind then passed (`.tmp/093o-rewind.json`), repair_frozen with retained sections pass. No manual phase/stage edits.

Canonical reconciliation completed: provider/effect/Python surface, dependency ownership, claims/README, reachability, dynamic inventory and test index in order. `.tmp/093o-pre-freeze-audit.json` passed **all21** (session38554 exit0). Final authored handoff edit now complete. Next: capture final o freeze with `.tmp/093o_freezeprep.py`. Capture o freeze then publish dynamic inventory and test index AFTER capture; verify equality/all21/producer/resource zeros. Fresh helper invocation only after those pass: `.tmp/prepare_successor_completion.py --suffix o --predecessor n --source-freeze .tmp/093o_source_freeze.json --audit .tmp/093o-generated-audit.json`. Do not reuse stale n freeze/config. Preserve all old reports. Runtime progress belongs in `evidence/release/px1067-private-093o-execution-handoff.md` after freeze; latest runtime n handoff must redirect there. Full remaining release walk and reviewed Git integration are still required; no completion claim yet.

---

## Authoritative continuation ? 2026-11-27, terminal m and successor n repair

Candidate **093m is terminally failed; preserve its controls and do not replay it**. `.tmp/093m-campaign-report.json` records archive_clear/reconcile/identity passed and sections failed at 2026-11-27T03:24:08Z. All **29 section command logs are valid**, but final owner postcondition rejected currentness. No full profile, validation, packaging, installation or certification occurred. Admission 037027 was closed cancelled (037028), checkpoint 037029; no release runner remained. Earlier m launch/provisional-freeze statements below are historical, superseded by retained runtime handoff `evidence/release/px1067-private-093m-execution-handoff.md` and report.

Cause: the sections owner first accepts all current receipts, advances revision phase to sections_current, then its postcondition rechecks them. Canonical revision publication rewrites active-revision.json campaign/policy hashes and validation-policy.json campaign_state_sha256; all section inputs include those authority files. Thus phase progress invalidates the evidence it just accepted. Actual authored m source freeze still verifies equal. This is a verification identity cycle, not failed tests or changed product source.

Repair in progress under **037030**, `.tmp/093n_admission.json`: verification_inputs keeps raw digests for concurrent-change detection and full current_revision_root checks, but fingerprints selected revision authority files using semantic content excluding only the phase cursor hashes. All policy requirements, authority, project, event, predecessor bindings remain included. Real disposable revision/WAL regression verifies phase publication preserves section/chunk identity, genuine policy change invalidates it and corrupted campaign authority fails closed. Final focused suite **173 passed in 17.93s**, owned process tree closed and workspace reclaimed (`.tmp/093n-source-custody-tests.json`); earlier 37/171 runs are retained diagnostics. Producer exact-byte review: `docs/repair/evidence/px1067-finish-2026-11-11/nov27-revision-verification-identity.json`.

Recovery also repaired: `rewind_invalid_active_release_campaign_repair` now dispatches through the revision WAL owner, which independently requires an exact source-invalid active contiguous passed prefix without an active claim. Existing coherent identities are rejected. Admission **037032** supersedes closed 037030. Actual canonical state was active m with sections passed and remaining stages pending (automation owner terminal failure is separate). Guarded live rewind passed (`.tmp/093n-rewind.json`), sections_current ? repair_frozen, retaining m's stage state and all terminal controls. Evidence: `docs/repair/evidence/px1067-finish-2026-11-11/nov27-revision-currentness-recovery.json`.

Custody registry was canonically republished and validates all357 (295 exempt/62 leased, no stale/unclassified). The first n audit passed20/21; dependency ownership was stale due added test-fixture imports. Canonical dependency ownership, dependent artifact reachability and test-group index were then republished in that order. Re-audit `.tmp/093n-pre-freeze-audit.json` passed **all21**. Fixed `.tmp/093n_reconcile.py` includes the missing canonical dependency publication for future recovery.

Next: require all21 from that audit, then capture final n freeze (`.tmp/093n_source_freeze.json`), publish dynamic registry-envelope inventory and test-group index AFTER freeze, require source equality/resource closure/all21, then fresh successor n/predecessor m using `.tmp/prepare_successor_completion.py --suffix n --predecessor m --source-freeze .tmp/093n_source_freeze.json --audit .tmp/093n-generated-audit.json`. Planned artifacts must be inspected; no passing result is implied before production. Keep authored handoff fixed after final freeze; write live progress to `evidence/release/px1067-private-093n-execution-handoff.md`. Preserve all terminal logs. Complete full stage walk, certificate/artifact/private installed operational verification, then reviewed Git integration under owner authorization. No release success is claimed.

---

# PX-OS-1067 execution handoff - updated 2026-11-26 (second revision)

## Latest implementation update - m supervisor envelope wiring

**Hold candidate m execution until the new source changes below are reconciled and freshly frozen.** No m candidate has been launched; no m controls have been built. `.tmp/093m_source_freeze.json` and the initial passing m audits are now a PROVISIONAL OLD CAPTURE, invalidated by these subsequent source edits. Do not use that freeze or run preparation against it.

The prior-session clock repair missed the native supervisor's own budget. Owned causal probe `.tmp/093m-clock-probe2.json` ran a trivial child with 3-second nominal command budget and 60-second live authority context, but slow currentness checks caused `total_timeout` (exit 137, tree closed) before any child stdout. `.tmp/093m-clock-probe.json` is only the earlier invalid-budget fixture attempt, not causal proof.

Implemented `runtime/release_process_custody.py::release_command_supervision_budget`: derive the native supervisor's bounded total/startup/idle envelope from the same existing `nested_command_timeout_envelope` as leases/authority and aggregate parent-stage clocks. `run_release_command` now uses it. The governed CLI still enforces its original test/profile deadline. External native package/install commands are explicitly supervised within the full declared command-plus-custody envelope; this corrects the historical statement below that the supervisor budget was unchanged. No capability/currentness/Job/lease check is removed or cached, no clock reset occurs after spawn, and no parent ceiling is silently widened.

Strengthened `tests/test_release_process_custody.py` to exceed the nominal 3-second command budget with real one-second currentness callbacks, using the production supervision-envelope helper. **3 focused custody tests passed in 40.70 seconds**, owned runner valid, tree closed, temporary workspace reclaimed: `.tmp/093m-custody-tests.json`. Genuine expired authority and rejected currentness remain tested fail-closed. Validation caller in `scripts/run_release_stage_owner.py` was restored from 2400 to 1800 so its native 1800+600 envelope matches the existing 2400-second parent stage (the prior change double-counted the allowance).

Exact source review retained in `docs/repair/evidence/px1067-finish-2026-11-11/nov26-native-supervisor-envelope-wiring.json`. Stage-owner reviewed source pin refreshed without changing classification; release custody remains structurally classified as owned_durable_resource. Canonical producer publication completed, and `.tmp/093m-producer-after-wiring.json` validates all 357 entries with zero stale/unclassified entries. **97 stage-owner/driver tests passed in 22.91 seconds**, native execution valid, process tree closed and workspace reclaimed (`.tmp/093m-stage-tests.json`). Session 9952 is complete, exit zero. Combined new focused validation is 100 passes including the 3 custody tests.

Read-only local Git inspection: branch `work/px-os-1067-b7-runtime-state` is 15 commits ahead of local main, with no main-only commits (`git rev-list --left-right --count main...HEAD` = 0/15). Worktree had 1,271 entries at observation; preserve unrelated changes. Remote refs have not been fetched, so no claim of remote convergence is made. After release correctness, review/stage intended project changes, commit, fetch with a separately scoped network admission, reconcile actual remote divergence, and fast-forward/merge the intended main branch without reset, clean or force-push. Do not blindly stage runtime temporaries or all dirty files.

Current admission `.tmp/093m_admission.json` is **037014**, session `px1067-20261126-final-native-envelope-reconciliation`; 037010 was superseded by 037012, and 037012 closed completed after the custody tests. Re-read live ledger and guard exact scopes before effects. Next: finish pending focused checks, reconcile provider/effect/Python ownership, build claims and reachability through canonical publishers, update this handoff with results, capture NEW final m freeze, then publish inventory and test-group index after freeze; verify producer registry, all 21 checks, source equality and zero active/pending resources. Only then use fresh successor helper with suffix m, predecessor l. Preserve all l reports/controls. Do not rerun old l removal/restart helpers.



## Authoritative live correction - 2026-11-26 successor m preparation

The latest owner requests full completion, a working private VSIX install, and proper repository update/merge. This supersedes historical blanket no-staging/no-commit instructions for the eventual reviewed integration; preserve unrelated dirty work, inspect branch/upstream/divergence and intended merge target before integrating, never reset/clean or force-push. No Marketplace publication is authorized.

Read-only verification found checkpoint **037009**, **zero open admissions**, no Python release runner, and canonical campaign **093l cleared with no active claim**. The retained `.tmp/093l-campaign-report.json` proves archive_clear PASSED and reconcile FAILED at 2026-11-26T21:33:51Z. The earlier assertions below that l never started/no stage effects occurred and that 036998 remains open are incorrect. Do not remove l controls or replay l. Preserve all terminal evidence and use fresh successor **pacify-x-private-20261122-093m**, predecessor **093l**.

Fresh repair/preparation authority is recorded in `.tmp/093m_admission.json`; re-read live ledger before every effect. Preparation script `.tmp/093m_freezeprep.py` checks phase and performs only the canonical consumed-cleared rewind if needed, captures the final authored freeze, then publishes registry-envelope inventory and test-group index AFTER freeze, verifies live equality, validates the producer registry and all 21 generated checks, and observes resource counters. It fails closed on any invalid observation. Results: `.tmp/093m_source_freeze.json`, `.tmp/093m-freeze-verification.json`, `.tmp/093m-generated-audit.json`, `.tmp/093m-producer-check.json`, `.tmp/093m-resource-status.json`. These are planned paths until the script finishes; inspect actual results.

If preparation passes, inspect and use `.tmp/prepare_successor_completion.py --suffix m --predecessor l --source-freeze .tmp/093m_source_freeze.json --audit .tmp/093m-generated-audit.json`. It closes the repair session, creates separate hygiene preparation admission, builds NEW m controls without deleting l, runs canonical quarantine/hygiene, closes preparation, checks readiness and executes the whole candidate once. Retain `.tmp/093m-campaign-report.json` and m logs; no terminal owner replay. Freeze keeps this authored handoff unchanged during execution; record live progress under evidence/release. After terminal outcome update this document under a fresh admission before any further freeze.

The nested clock repair and 265 focused-test passes below are prior-session evidence, not final certification. Full current sections, exactly one owned full profile and validation, packaging, private install, installed operational checks, certificate verification and truthful closure remain required. The Git integration request is additional work after source/release correctness; do not claim completion until both release and repository integration are verified.

---



This is the current execution handoff for a fresh session. It supersedes the earlier contents of this file and the 2026-11-22 handoff. Read it completely and read `AGENTS.md` before effects. The project is **not yet released or certified**. Candidate k is terminally failed and rewound to repair_frozen; the nested native command-clock contract repair is complete and validated; the first l stage walk was refused before any effect and its preparation admissions are superseded; the exact remaining repair chain is documented at the top.



## Repair status update (2026-11-26) - nested clock contract REPAIRED; l stage walk NOT YET started



**The k blocker documented below has been repaired under admission 036998 (session `px1067-completion-20261125-native-envelope-l2`).** What was done, with evidence:



1. **One authoritative envelope function.** `runtime/test_profiles.py::nested_command_timeout_envelope(child_timeout_seconds)` returns `{child_timeout_seconds, authority_expiry_seconds = child + NESTED_COMMAND_AUTHORITY_ALLOWANCE_SECONDS (600)}`. The allowance is bounded and measured from k's retained evidence (about 142 s pre-launch authority checks plus post-closure settlement). No clock is reset after spawn; every currentness/lease/Job check is intact.

2. **`run_release_command` derives its authority/lease expiry from that envelope** (`runtime/release_process_custody.py`). The child's supervised budget is unchanged; only the enclosing envelope grew.

3. **Aggregate clocks compose the same allowance explicitly and within explicit caps.** Sections sequential is now 44,430 s under a raised explicit sections cap 46,800 s (`SECTIONS_STAGE_TIMEOUT_LIMIT_SECONDS`); other stages use `DEFAULT_STAGE_TIMEOUT_LIMIT_SECONDS = 15,600 s` (full-profile stage 14,910 s, validate outer 2,400 s, package 1,200 s, install 2,400 s covering install-realize 900 s + install-list 60 s plus two nested envelopes). No silent clamping; `validate_certification_pipeline.py`/readiness floors are unchanged and pass.

4. **Failure diagnostics preserved before the fence.** The per-command log is now published from retained native stdout/stderr immediately after independent physical-closure reading, *before* the post-closure currentness fence; terminal-failure quarantine resolution proceeds only on valid physical-closure proof, and quarantines are retained on ambiguity.

5. **Regression added.** `tests/test_release_process_custody.py::test_nested_envelope_covers_slow_currentness_owner_around_short_child` runs a real supervised child under a currentness owner whose pre-launch cost is a large fraction of the child's budget: the child completes validly inside its bounded budget, and genuine expiry/authority-drift still fail closed.

6. **Focused causal validation: 265 tests passing** across five owned groups, retained in `.tmp/093l-test-evidence.json` with per-group logs `.tmp/093l-focused-tests.log`, `.tmp/093l-readiness-tests.log`, `.tmp/093l-stage-owner-tests.log`, `.tmp/093l-custody-tests.log`, `.tmp/093l-causal-tests.log`.

7. **Reviewed producer custody re-review and canonical republication.** Four changed reviewed rows were re-reviewed on their exact current bytes with retained machine evidence (`.tmp/093l-producer-review.json`, `.tmp/093l-declared-output-recheck.json`); pins in `runtime/mutating_producer_custody_reviewed.py` were refreshed; `registry/effect_surface_ownership.json` (1,587 records) and `registry/mutating_producers.json` (**357 producers, valid, 0 stale**) were republished through their canonical producers and the producer registry was explicitly re-validated (`.tmp/093l-producer-validate.log`). The j-terminal effect-surface test now passes.

8. **Canonical rewind of failed k passed** (`.tmp/093l-rewind.json`: sections back to repair_frozen). All five stale generated projections were rebuilt in the correct order (provider index, python surface, dependency ownership, reachability *after* its inputs, test-group index last) and the 21-check generated-artifact audit now passes **all 21 checks** (`.tmp/093l-generated-audit.json`, valid).

9. **Fresh successor-l source freeze captured and verified live-equal** (drift 0): `.tmp/093l_source_freeze.json` → latest capture `registry/source-freeze/current-campaign/<tree>/receipt-b2bcb4400a66b6800ebd33b2facb705f9d0cf65b4ad703ed791c9a0ae55d63d8.json` (multiple capture directories exist; the latest tree hash is authoritative in `.tmp/093l_source_freeze.json`), archive SHA-256 `4a0807aa41f9278db54edbff1bce0e74e55479574e91ec6513b5ab0c796ebe4b`. **Builder anchor SHA-256 (hash of the receipt file bytes, what `verify_source_anchor` checks): `f454142e17f5b3d195d5f16717a69e1ebd3dfd251cc2792af6bc098c615f6062`** — not the receipt's internal `receipt_sha256` self-digest (`3215cb1e4cd0119e072ac797bd3acbbae4da3de040768d79cc5f59f699805a12`); use the file-bytes value when building the successor spec.

10. **Successor configurations built** for `pacify-x-private-20261122-093l` (config directory `.agentic_engineering_os_px/runtime-core/release/configurations/a8bc5db76240e38093d63a91977a3ed8561fa117c248e72a1b692697f29e711a`), with the envelope-consistent timeouts (sections 44,430; full_profile 14,910; validate 2,400; package 1,200; install 2,400). Quarantine, quarantine validation, hygiene and readiness all **passed** (`.tmp/093l-hygiene.log`, `.tmp/093l-readiness.log`, hygiene report JSON/MD). Pre-candidate control files were removed once (after the first run attempt wrote them) under their own admission `037002` with retained bytes `.tmp/093l-removed-control-files.json`, then rebuilt through the canonical builder.



### Blocker found by the first l execution attempt (exact, repaired by the chain below)



The first `--execute-all` launch (2026-11-26T21:31Z, report `.tmp/093l-campaign-report.json`, retained also as `.tmp/093l-terminal-attempt-20261126t210944-campaign-report.json`) **failed during the reconcile stage before any stage effect was committed**: the reconcile owner's post-audit found the generated-artifact audit invalid — `registry_envelope_inventory` stale. Diagnosis: `build_registry_envelope_inventory()` scans every file under `registry/source-freeze/current-campaign/*` (72 rows across 36 directories at diagnosis time); **each new freeze capture creates a new directory there, which stales the previously published inventory.** This session captured several freezes while iterating on the handoff text, so the inventory published before the last captures no longer matched live. **Ordering rule established: handoff/source edits first, then the final freeze capture, then republish the registry-envelope inventory, then the 21-check audit, then build configs and run. Do not edit the handoff after the final freeze.** The envelope inventory and test-group index are themselves runtime state (not authored), so republishing them does not invalidate the freeze; only new authored bytes (handoff/source edits) require a fresh freeze. A second attempt at 4:09 PM had already been refused in admission validation (a preparation admission 037000 was still open; it was closed as superseded with evidence by `.tmp/093l-close-prep.py`). No campaign stage effect was committed by either attempt; both preparation admissions (037000, superseded) are closed; admission 036998 remains the repair-session authority for the completion chain.



### Exact remaining chain (in order; no step may be skipped or reordered)



1. **No further handoff/source edits after this update.**

2. Capture the **final** l freeze (`freeze_source(..., current_campaign=True)`, freeze id `pacify-x-private-20261122-093l-source-freeze`), verify live equality, and update `.tmp/093l_source_freeze.json`. Reuse `.tmp/093l-freeze.py` (fix its `valid` key to accept `source_identity_equal`).

3. Compute the builder anchor as the **SHA-256 of the receipt file bytes** and write it into `.tmp/093l_build_spec.json` `source_freeze` (pattern: `.tmp/093l-spec-anchor.py`).

4. Republish `registry/registry_envelope_inventory.json` through its canonical publisher (`scripts/build_registry_envelope_inventory.py --admission-event-id <current admission>`) — it must be published **after** the final freeze so it contains the new capture directory. Then rebuild `registry/test_group_index.json` **last** if any test file changed (none did this session; verify with the audit instead of blindly republishing).

5. Run the 21-check generated-artifact audit (`.tmp/093l-audit.py`); require **all 21 passing**.

6. Remove the pre-candidate control files (automation.json, stage-owner.json) under their own single-effect admission with retained bytes (pattern: `.tmp/093l-remove-controls.py`, which also rebuilds them through the canonical builder), so the fresh configs embed the final freeze anchor.

7. Hygiene: quarantine + quarantine validation + in-process `assess()` (artifact_sha256="", artifact_size=0) + readiness `--check` (pattern: `.tmp/093l-hygiene.py`). All must pass.

8. Execute the canonical stage walk: `.tmp/093l-run.py` (sets PATH, verifier, `PX_RELEASE_ADMISSION_EVENT_ID` in the same invocation; refuses to overwrite a retained campaign report). Stages: archive_clear → reconcile → identity → sections (bounded 44,430 s) → full_profile → validate → package → install → installed_operational → card_reconcile → preflight → finalize.

9. On any terminal stage failure: retain logs, close resources honestly, stop; do not replay. Diagnose from the per-stage logs under the config directory's `logs/` plus the campaign report.

10. Completion criteria remain the canonical ones at the bottom of this handoff (fresh runner exit zero through finalize, certificate verification, artifact hash/size match, private VS Code profile at 0.9.3, installed operational pass, truthful closure of all processes/workspaces/admissions, worktree preserved, no Marketplace/git staging).



**Session/ledger state at this update:** checkpoint `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036997` remains active; admissions 036998 (repair, open), 037000 (preparation, superseded/closed), 037001 (envelope-inventory publication attempt, superseded/closed), 037002 (control-file removal, completed/closed). Read the live snapshot before any effect; never assume an old admission is still open.



## Mission, authority and boundaries



Finish the **private local release of Pacify-X 0.9.3**, including private installation, installed-system operational verification and certification. Ben's standing authorization is ledger owner decision 036823 (`gap-event:PX-OPERATIONAL-GAPS-20260816:000000036823`). Do not re-request generic permission for already authorized reversible work. Do not fabricate approvals, signatures, receipts, passing tests or cleanup certainty.



Do not publish to Marketplace. Do not stage, commit, push, reset or clean the intentionally dirty worktree. Preserve changes from before this session. Last observed HEAD was `0d653be762ff57bb1c859c1bca0f5efe0308d231`; the last status count was 1,266 entries, not a stable completion invariant.



Repository: `%USERPROFILE%\Documents\bootstrap_project\Pacify-X`.

Windows shell: PowerShell 5.1. Use **only** `%USERPROFILE%\AppData\Local\Programs\Python\Python314\python.exe` (3.14.10), with **-B on every invocation**, for Windows Python. Node is `C:\Program Files\nodejs\node.exe`. Ubuntu WSL is installed; its Python observed 3.14.4 is used only by the explicit Linux export proof.



## Current stopping point - terminal successor k (2026-11-25)



**No release runner is active. Candidate `pacify-x-private-20261122-093k` is terminally FAILED; do not replay it.** Unified execution session 77000 completed with exit 1. Its predecessor was j. Suffix **l is reserved only by a diagnostic admission; no l candidate/configuration/freeze has been created or executed**.



Completed in this continuation:



- Reproduced the one stale source pin for `runtime/source_boundary.py`, then canonically published `registry/mutating_producers.json`. All **357 producers** validate (295 exempt, 62 leased), with unchanged classifications. `.tmp/093k-producer-before.json`, `.tmp/093k-producer-after.json`.

- Owned focused causal validation: **31 passed in 139.05 +seconds**; native execution valid, process tree terminated, managed workspace reclaimed without errors. `.tmp/093k-source-custody-tests.json`.

- Canonical failed-j rewind passed (`.tmp/093k-rewind.json`). Reconciled provider/effect/Python ownership, build claims/README, reachability, registry-envelope inventory and test-group index. Both pre-freeze and post-freeze audits passed **all 21 checks**; explicit final producer check passed.

- Updated this authored handoff before k's freeze. Captured a new freeze, verified live equality, observed all active/reclaimable/pending/failure resource counters zero. Configuration, quarantine, quarantine validation, hygiene and readiness passed.

- Ran k once: archive_clear passed (19.767s), reconcile passed (66.266s), identity passed (73.473s), sections failed (4,948.852s). Start `2026-11-25T13:12:30.449665Z`; terminal report `2026-11-25T14:37:38.891121Z`. `.tmp/093k-campaign-report.json`.

- **16 individual section logs are valid**, through native-runtime-integration, with no failed section-test log among those sixteen. Provider-settlement's lower test receipt also passed, but its outer native wrapper failed; it does not count as a completed release section. Testing-governance was not reached by k, so the 31 causal passes are the new proof of j's repaired pin, not a full fresh testing-governance section pass.



Configuration locator: `.tmp/093k_config_location.json`.



```text

.agentic_engineering_os_px/runtime-core/release/configurations/22c17672e52208bed8e29af950dcad7cf0dd96bfd60b241abb8d341064208862

```



Fresh retained freeze reference: `.tmp/093k_source_freeze.json`:



```text

registry/source-freeze/current-campaign/ec3d2dca40f9d5292721b2c5eaa1cd1773e3afda9287cf209d560b049c68529e/receipt-c616e3daf4a42a9c75faf356b538c17b6ee1bbf687749c5ed092501a3c029a86.json

SHA-256: 44fcb60c7ec4374126229ecab0521fad44d4c6ac28d1c4baea48824ecd0b850f

```



Other k evidence: `.tmp/093k-pre-freeze-audit.json`, `.tmp/093k-final-producer-check.json`, `.tmp/093k-freeze-verification.json`, `.tmp/093k-generated-audit.json`, `.tmp/093k-resource-status.json`. Runtime handoff during execution: `evidence/release/px1067-private-093k-execution-handoff.md` (now marked terminal). `.tmp/093k-progress.json` is an old preparation snapshot, not current status.



### New blocker: nested native command clocks and failure settlement



Outer sections log `logs/px1067-private-093k-sections.log` reports:



```text

PermissionError: process currentness owner rejected PermissionError

```



Native failed command: `sections-provider-settlement-contract`.

Execution key: `release-command-91bfff6a27578216190ca84fe422d4b6035c7cd7ba306d389f1ae01b85a244d8`.

Native state directory:



```text

.agentic_engineering_os_px/runtime-core/release/processes/91bfff6a27578216190ca84fe422d4b6035c7cd7ba306d389f1ae01b85a244d8

```



The retained facts distinguish passing tests from failed supervision:



| Observation | Evidence |

|---|---|

| Inner section policy timeout | 180 seconds in registry/test_profiles.json |

| Native command argument envelope | 300 seconds: 180 + SECTION_OWNER_CLOSURE_ALLOWANCE_SECONDS (120) |

| Execute lease acquired | 14:29:46.040985 UTC |

| Process created | 14:32:07.875927 UTC, about 142s after lease acquisition |

| Quarantine armed while suspended | 14:33:33-34 UTC |

| Inner section test result | passed, exit 0, execution_valid true, 44.644214s; `.agentic_engineering_os_px/test-evidence/sections/provider-settlement-contract.json` |

| Native supervision result | total_timeout, exit 0, 208.212061s, tree_closed true, 9,855 stdout bytes, no truncation |

| Context/lease expiry | 14:36:46.016593 UTC |

| Subsequent supervision failure receipt | 14:37:03.660 UTC, duration 419.257672s, PermissionError, tree_closed true, cleanup_errors empty |



Native receipts are `cleanup-receipts/process-76b3ca2f85d2461ea3169d6788534450.json` (timeout) and `process-1352d81c206044ddb13fe936fef31499.json` (subsequent supervision failure), under that native state directory. The outer wrapper never emitted its per-command log: the post-closure fence raised before `run_release_command` could publish it. Do not claim that the lost stdout has been recovered; only retained receipt byte counts and the independent test receipt are available.



A terminal live-freeze verification was **valid before this documentation update**: `.tmp/093l-k-freeze-terminal-check.json`. Thus authored drift was not observed. Expensive full-source currentness checks and native setup/closure consume the enclosing clocks. The terminal timestamps are consistent with expiry during a currentness callback; `process_supervisor.execution_fence` deliberately redacts the original exception, so its exact originating check is not directly retained. The confirmed total timeout still requires a clock-envelope repair. **No runtime clock fix has been applied yet.** Do not describe a proposed allowance as implemented.



### Custody closure completed honestly



The outer stage closed admission 036993 via 036994, checkpoint **036995**. The earlier repair 036980 and preparation 036982 were closed by the preparation/runner lifecycle. A new diagnostic admission **036996** (`.tmp/093l_admission.json`, session `px1067-completion-20261125-native-envelope-l`) was used for diagnosis, native quarantine resolution and this handoff update. Its eventual closure is recorded in `.tmp/093l-handoff-completion.json`; re-read the ledger before further effects.



Although resource counters were zero, two native scope quarantines were still held. Both were resolved through `ScopeLeaseStore.resolve_quarantine` using the original native ResourceManager's independently reconciled physical closure. Proof SHA-256: `8446a52c8fa9425b5774146ebec1c2b1c96e8087ea9f18c5364fc3a22aa80377`. Execute/log intents were then failed and leases released canonically. Both intent fences remain `failed`, `retry_safe:false`, attempt 1. No owner was replayed and no success was fabricated.



Evidence: `.tmp/093l-k-quarantine-closure.json`, `.tmp/093l-k-terminal-diagnosis.json`. `.tmp/093l-k-failed-leases.json` is a **before-resolution observation**, not the current quarantine state. The terminal diagnosis contains the resolved state and failed intent fences. Latest resource observation: valid, 6,160 records, zero active_processes, active_paths, reclaimable_paths, cleanup_pending and cleanup_failures. No runtime source/test edits were made during this diagnosis; the completed runtime repair in k was the canonical producer publication.



### Immediate next engineering work - before successor l



1. Read this entire handoff and AGENTS.md, inspect live checkpoint/open sessions, and create a new exact-scope admission. Do not reuse closed 036996 or rerun k's preparation helper. Preserve all k evidence.

2. Repair the **nested timing contract**, keeping test execution deadlines and every source/admission/lease/Job currentness check intact. Account explicitly for pre-launch authority checks, suspended creation/Gremlin enrollment, polling fences, physical closure, receipt/log publication and final authority checks. Allocate authority/lease expiry from the same admitted bounded envelope. Do not merely reset an expired clock after spawn or turn currentness checks into cached approvals.

3. Review all affected native command roles, not just provider settlement: `run_release_command` is shared by sections, full_profile, validate, package-build, install-realize and **install-list (currently only 60s)**. Existing package/install outer defaults equal or undercut nested command totals. A repair only to the short section will leave predictable later failures.

4. Compose builder/readiness/owner aggregate clocks from the same authoritative function. Current values: sections sequential **27,630s**; full-profile group refresh **13,050s**, profile owner **14,070s**, outer **14,190s**. `runtime/certification_contract.py::STAGE_TIMEOUT_LIMITS` caps sections at **43,200s** and other stages at **14,400s**; `run_release_command` also validates its incoming timeout at <=14,400. Adding 600s to each section exceeds the sections cap (45,030s); adding 600s to full-profile exceeds its current cap too. Any bounded-cap change must be explicit, tested and consistent across callers; do not silently clamp or accept undersized outer clocks.

5. Preserve failure diagnostics before a post-closure fence can discard native output metadata. Improve exception settlement only from native independent physical-closure proof; on ambiguous closure retain quarantines. Do not infer closure from PID absence or zero aggregate counters. The manual canonical resolution above shows the required proof path.

6. Add a meaningful regression with a slow currentness/native-setup owner around a short-lived child: it must demonstrate inner test completion plus valid bounded wrapper settlement, and still reject genuine expiry/cancellation/authority drift. Verify aggregate clocks cover every nested owner and stay within explicit caps. Use owned focused tests; never replay a terminal release owner.

7. If changing reviewed producer sources (likely release_process_custody.py, test_profiles.py, builder/runner and/or certification contract), expand/renew the admission first. Re-review the exact change, retain real review evidence, refresh applicable REVIEWED_PRODUCER_CUSTODY and DECLARED_OUTPUT_TARGET_RECONCILED pins, and publish canonically. Do not merely rehash an unreviewed policy change. Republish mutating-producer registry after final source edits and validate it explicitly, avoiding j's stale-pin recurrence.

8. Canonically rewind **failed k**, reconcile affected projections, run focused regression checks, update this handoff with actual results, then capture a **new l freeze**. Source changed by this handoff already prevents reuse of k's freeze. Audit all 21 generated checks plus producer validation, observe resource closure, then prepare fresh successor `--suffix l --predecessor k` only when those observations pass. There is no l build spec/config/freeze yet.

9. Complete the canonical stage sequence and honest completion criteria below. Full profile, validation, fresh package, private install, installed operation, preflight and certification are still pending. No Marketplace publication or Git staging/commit/push.



## Prior stopping point (candidate j)



Latest actual candidate: **`pacify-x-private-20261122-093j`**, predecessor `pacify-x-private-20261122-093h`. Planned suffix i failed readiness before any candidate execution; it is not j's predecessor.



Candidate j ran from `2026-11-25T07:14:49.728157Z` to `2026-11-25T09:24:07.725106Z` and exited 1. Report: `.tmp/093j-campaign-report.json`.



| Stage | Observed result |

|---|---|

| archive_clear | Passed, 18.597 seconds |

| reconcile | Passed, 62.396 seconds |

| identity | Passed, 69.522 seconds |

| sections | Failed, 7,607.402 seconds |

| full_profile through finalize | Not executed for j |



The runner error is `AutomationBlocked: owner failed and cannot be retried: sections`. **Do not replay j or remove its terminal markers.** Unified execution session 89201 is complete, exit 1; do not poll it again. No Python release runner was observed after closure.



The 26 individual section logs before testing-governance all report `valid: true`. Testing-governance is the 27th logged section and reports false. No later section has been demonstrated by this run. Earlier passing receipts are diagnostic evidence, not authorization to skip a fresh successor's required current receipts.



Configuration location is recorded in `.tmp/093j_config_location.json`:



```text

.agentic_engineering_os_px/runtime-core/release/configurations/c55a83c8596b3fef4c6da87baa5d79dae80a299aaec8611759a3f995eb3f1835

```



Within that directory use `automation.json`, `stage-owner.json`, `automation-state.json`, and `logs/`. The decisive log is `logs/pacify-x-private-20261122-093j-sections-testing-governance.log`; the outer log is `logs/px1067-private-093j-sections.log`.



### Current unresolved failure - exact evidence



Testing-governance chunk-02: **1 failed, 254 passed**, exit 1, no timeout; process tree terminated. The failing test is:



```text

tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded

AssertionError: ['mutating-producer: runtime/source_boundary.py: source custody evidence is missing or stale']

```



Chunk-01 now passes; chunks 03 through 07 pass. Thus the preceding PYTHONPATH and external-alias fixture repairs are no longer the observed blocker in this run.



`runtime/mutating_producer_registry.py::validate_registry` computes the current file SHA-256 and compares it with each published producer entry's `source_sha256`; this exact message comes from that mismatch. The final source-boundary repair was followed by provider/effect/build-claims publication, but the retained j run proves its mutating-producer source pin is stale. **Likely next repair: canonically republish the mutating-producer registry against the final source bytes, after checking classification/review evidence. This has not yet been done or verified.** Do not change the test or weaken the check to hide this failure.



Full log JSON has a native terminal footer after it. Parse with Python `json.JSONDecoder().raw_decode(raw.lstrip())[0]`, or split before `Native terminal status=`. `chunk_results` contains stdout/stderr; `section_receipt.chunks` contains bounded summaries and failure nodes. Preserve the original log.



### Ledger and resource closure



Last release checkpoint: `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036977`.

Sections admission 036975 closed by 036976. Repair admission 036962 and preparation admission 036964 were already closed. Old session-f/036833 is closed; the old instruction to close it later is obsolete.



Immediately before this documentation update, the snapshot showed **zero open admissions**. A read-only native resource observation after j returned:



```json

{"valid":true,"resource_count":5949,"active_processes":0,"active_paths":0,"reclaimable_paths":0,"cleanup_pending":0,"cleanup_failures":0}

```



This observation uses `resource_status(root / '.agentic_engineering_os_px/resource-lifecycle/ledger.json')`, not `resource_status(root)`. Passing the directory is an API misuse and raises WAL image validation, not evidence of corruption.



This handoff write is admitted as **036978**, session `px1067-handoff-update-20261125-terminal-093j`, bound to checkpoint 036977. Its closure and document hash are retained in `.tmp/handoff_20261125_completion.json`. Re-read the live snapshot when resuming; never assume an old admission is still usable.



## Completed repairs and validation



All changes below remain in the uncommitted worktree. Focused test passes are evidence for repairs; they do not substitute for final certification.



1. **Canonical projections restored.** Initial b failed on nine stale registries. Rebuilt provider-route scan, effect-surface ownership, contract ownership, registry-envelope inventory, Python surface ownership, test-group index, Python dependency ownership, build claims/README, and artifact reachability through their canonical publishers. Provider index must precede reachability; test-group index is rebuilt last. Later source edits can stale these again; the current mutating-producer failure proves that final all-source reconciliation still needs completion.

2. **Python scanner handles directories named `.py`.** `runtime/python_surface_certification.py::_source_python_candidate` checks `path.is_file()`. Regression in `tests/test_python_surface_boundaries.py`: 4 passed.

3. **Source freeze no longer includes its own dynamic inventories.** Exact registry-envelope inventory and test-group index paths are runtime state in `runtime/source_boundary.py`; authored `registry/test_profiles.json` remains frozen. The source-boundary/envelope/custody/hygiene/producer causal group had 103 passes: `.tmp/093d-causal-test-result.json`.

4. **Revision state correctly separated from authored source.** Exact active-revision pointer, revision campaign/policy state, succession/WAL/locks are runtime state. Nearby authored `design.json` remains authored. Canonical rewind now resolves the active revision rather than mutating legacy root campaign state. `runtime/revision_campaign_lifecycle.py::advance_release_phase` permits failed-phase to repair_frozen only with verified terminal failure and no active claim. Real WAL/pointer/refusal regressions: 67 passed, `.tmp/093e-focused-tests.log`.

5. **Quiet finite release commands retain their admitted budget.** `runtime/release_process_custody.py::release_command_budget` replaces the inappropriate 30-second startup cutoff with the bounded admitted command timeout. Logs are written before raising; terminal status/exit/cleanup receipt are retained. Independent physical closure settles intents and leases without replay. Regression includes a real quiet 31-second Python command with 45-second budget. 16 focused tests passed, `.tmp/093f-focused-tests.log`.

6. **MCP bundle rebuilt canonically.** `node extension/scripts/build-mcp.js` and `--check` repaired stale generated `extension/server/index.js`. The 67 tool-authority tests passed: `.tmp/093g-tool-authority-focused.log`. Old bundle retained at `.tmp/093g-mcp-bundle-before.js.bin`. No production authorization rule was weakened.

7. **Generated graph regression now tests an actually unreviewed producer.** `tests/test_generated_dependency_graph.py` used to assume the real production publisher lacked review; it now creates a temporary unreviewed producer while preserving production review authority. 11 focused tests passed, `.tmp/093h-causal-after.log`; before evidence `.tmp/093h-causal-before.log`.

8. **Abrupt-owner test uses the exact governed PYTHONPATH.** `tests/test_test_runner_controls.py` no longer appends ROOT to an already exact ROOT override. Before failure `.tmp/093i-abrupt-governed-env-before.log`; raw environment alone had misleadingly passed `.tmp/093i-abrupt-before.log`. Candidate j chunk-01 passes.

9. **Real Linux executable-bit export proof now runs from Windows.** `tests/test_clean_source_export.py` uses Ubuntu WSL, maps paths via wslpath, creates a ResourceManager-owned Linux `/tmp` workspace, unzips, checks executable bits, directly executes `verify.sh`, then verifies cleanup and zero resource counters. It does not rely on DrvFS permission semantics or skip on Windows. Ubuntu lacked unzip: separately admitted download/install of exact `unzip=6.0-29ubuntu1` completed. Evidence `.tmp/093i-ubuntu-unzip-network.log`, `.tmp/093i-ubuntu-unzip-install.log`; retained `.tmp/unzip_6.0-29ubuntu1_amd64.deb`. Two fixture tests passed in 6.89 seconds, `.tmp/093i-fixtures-after.log`.

10. **Test-owned external Python alias is explicitly unlinked.** `tests/test_build_release_successor_configs.py::test_current_builder_rejects_original_path_aliases` registers `request.addfinalizer(alias.unlink)` immediately after creating its alias. Only the alias is removed, never the Python executable target. Native chunk-02 before: 255 passed but invalid cleanup because the external link remained. After: 255 passed, zero skips, valid execution and workspace reclamation. Evidence `.tmp/093i-chunk02-native-before.json`, `.tmp/093i-chunk02-native-after.json`. The ledger-pinned `.tmp/093i-chunk02-native-result.json` intentionally retains the original before bytes; do not overwrite it. `.tmp/093i_chunk02.py` writes that same path, so change its output before any reuse.

11. **Two failed test workspaces reclaimed with explicit proof.** Exact roots `%USERPROFILE%\AppData\Local\Temp\pacify-x-pytest-lnkfhnp8` and `...\pacify-x-pytest-6q9n62vv`, resources `path-5b876faaa76f41828e7efa6889f80056` and `path-f35ad3f29a8f44bd9d6dc27946238684`, had only the known external alias obstruction. Separate scoped cleanup verified identity/containment, unlinked the alias, then used canonical reclamation and receipts. `.tmp/093i-prior-workspace-closure.json`. Its helper is terminal evidence, not a script to rerun.

12. **Operational ledger reclaim JSON excluded from authored identity.** Planned i readiness showed drift only in native `registry/operational_gap_ledger.reclaim.json`. `runtime/source_boundary.py` now classifies that exact `RECLAIM_SET_RELATIVE` runtime path. Regression proves mutation leaves authored identity unchanged while nearby `operational_gap_ledger.reclaim-policy.json` remains authored. 54 source-boundary tests passed, `.tmp/093j-boundary-tests.log`; causal drift `.tmp/093j-freeze-drift-before.json`. Fresh j readiness survived ledger admission appends. This source edit is the one now requiring refreshed producer custody publication.



Principal source/test files changed during this continuation:



```text

runtime/python_surface_certification.py

runtime/source_boundary.py

runtime/release_campaign.py

runtime/revision_campaign_lifecycle.py

runtime/release_process_custody.py

tests/test_python_surface_boundaries.py

tests/test_source_boundary.py

tests/test_revision_campaign_lifecycle.py

tests/test_release_process_custody.py

tests/test_generated_dependency_graph.py

tests/test_test_runner_controls.py

tests/test_clean_source_export.py

tests/test_build_release_successor_configs.py

```



Generated registries, README and the MCP bundle also changed. Do not attribute all existing dirty files to this continuation; reviewed runner overlays and substantial earlier work predate it.



## Candidate history - terminal evidence, not resumable owners



| Suffix | Reason work stopped |

|---|---|

| b | Nine stale generated registries |

| c | Freeze/inventory self-reference |

| d | Revision runtime state changed authored identity |

| e | Quiet CLI hit inappropriate startup timeout |

| f | Two tool-authority failures from stale MCP bundle |

| g | Runtime-domain test incorrectly assumed reviewed production graph publisher was unreviewed |

| h | Testing-governance PYTHONPATH duplication and external-alias cleanup invalidity; Windows POSIX proof also improved |

| i | Readiness only: operational ledger reclaim JSON drift; no candidate run |

| j | Testing-governance stale mutating-producer source custody pin for source_boundary.py (repaired before k) |

| k | 16 section logs valid; next provider-settlement test passed but native wrapper timed out and post-closure currentness rejected; physical closure reconciled, no replay |



Keep these receipts/configurations. No failed candidate is to be replayed or cosmetically marked passed.



## Retained freeze and audit identities



`.tmp/093j_source_freeze.json` points to:



```text

registry/source-freeze/current-campaign/5d132b8fe8e1f0ade4cea9b90e0211c90ee88539bf4022db1e2cf04911f581df/receipt-c3ab1ea2a3ff8e7e07e0cb25f1138fa4b2776e29d0a344e094a109445ef91f82.json

SHA-256: 3ae895293d86109d3293d59037fbb2e656adefb361e613e14969989d4f3a3eef

```



`.tmp/093j-freeze-verification.json` was valid before preparation. `.tmp/093j-generated-audit.json` and `.tmp/093j-pre-freeze-audit-final.json` passed all 21 generated-artifact checks at their observation times; this did not catch the stale producer pin later found by section tests. Authored registry count after the boundary repair was 532. `.tmp/093j-resource-status.json` is the pre-run zero-active observation; the post-run zero-active observation is captured separately with this handoff completion.



**This handoff is authored source. Updating it intentionally changes the authored tree after j. Do not reuse j's freeze for a successor. Finish documentation/source/projection repairs before capturing the next freeze.** Previous handoff bytes are retained in `.tmp/PX_OS_1067_EXECUTION_HANDOFF_20261124.before-20261125.md.bin`.



## What remains, and how to do it



### 1. Historical j source-custody repair procedure (completed before k)



Read `runtime.operational_gap_ledger.read_snapshot(root)`. Inspect the latest checkpoint, active gap and closures; append a fresh predecessor-bound `work_admitted` for PX-OS-1067. Use a unique session, future expiry, explicit authority/expected effect/rollback and retained evidence. Guard read, write and execute separately with `guard_work_admission` (or canonical `guard-work` CLI) against the exact admission/event/scope. An old task assignment is not a work admission.



For canonical publication, write scopes must include these three exact roots, in addition to intended edited paths:



```text

registry

.agentic_engineering_os_px/runtime-core

.agentic_engineering_os_px/resource-lifecycle

```



Inspect the live source SHA versus `registry/mutating_producers.json` entry for `runtime/source_boundary.py`. Check current source-backed classification and any reviewed evidence mappings. Rebuild through `runtime.mutating_producer_registry.publish_registry(root, admission_event_id=aid)`. Do not hand-edit the generated JSON. If a reviewed producer's source changed, inspect the authoritative `REVIEWED_PRODUCER_CUSTODY` and `DECLARED_OUTPUT_TARGET_RECONCILED` rows (where applicable), retain genuine review evidence and update both applicable pins; never invent approval or blindly rehash a review.



Run focused native causal tests for effect-surface and mutating-producer validation under admission. Preserve new result paths. Re-run the exact affected chunk only when needed to verify an unresolved concern. The release-stage owner j remains terminal throughout.



### 2. Return the active revision to repair and prepare one fresh successor



Use canonical `runtime.release_campaign.rewind_failed_release_campaign_repair(root, admission_event_id=aid)` with j's actual terminal failure evidence. Inspect active revision resolution; do not patch legacy root campaign state or hand-edit phase JSON. Confirm unresolved repair denominator and required processing order before freezing.



A direct governed `test-section run testing-governance` while phase is repair_frozen is blocked: the gate requires repair or revision_reconciled. `.tmp/093i-testing-governance-gate.json` records such a processing-order refusal, not a test execution. Do not bypass it. Use permitted focused causal tests during repair, then the canonical successor stage walk.



Rebuild all affected projections with canonical producers and `publish_guarded_registry_projection(root, relative, image, admission_event_id=aid)`. Explicitly include mutating-producer validation this time. Provider scan precedes reachability. Rebuild dynamic registry-envelope inventory and test-group index last. Audit generated artifacts, preserving all 21 results. Complete any source/document changes before freeze.



Capture a fresh `freeze_source(..., current_campaign=True)` receipt and its hash, verify live equality with `verify_freeze`, and refresh the permitted dynamic inventories. Observe canonical resource counters and resolve custody honestly. Avoid concurrent ledger writes during capture because membership can race. Keep old freezes unchanged.



The next unused suffix is **l**, predecessor **k**; finish the current clock repair above before preparing it. Check current state first. Reusable preparation helper:



```powershell

$env:PATH += ';C:\Program Files\nodejs'

$env:PX_GREMLIN_RECOVERY_VERIFIER='runtime.gremlin.recovery_verifier_console:console_human_approval_verifier'

& '%USERPROFILE%\AppData\Local\Programs\Python\Python314\python.exe' -B .tmp/prepare_successor_completion.py --suffix l --predecessor k --source-freeze .tmp/093l_source_freeze.json --audit .tmp/093l-generated-audit.json

```



**Inspect this helper before executing.** It is not diagnosis-only: it takes the latest repair admission, guards and closes it, opens preparation admission, clones the predecessor build spec, builds fresh configs/install paths, performs canonical quarantine/hygiene, closes preparation, checks readiness, then starts `--execute-all`. Supply genuinely current passing audit/freeze files first. Its scopes inherit the repair admission; include all required config/evidence/quarantine paths. It adds the exact external pytest hygiene root in the separate preparation admission; do not grant external writes in a guarded-registry publication admission. Never run it just to see what happens.



Hygiene requires two matching full-tree snapshots plus immediate pre-move equality. Planned artifact identity uses SHA empty string and size zero through in-process `assess()`; PowerShell CLI does not reliably preserve the empty argument. Generate hygiene and launch back-to-back because artifact observations are byte-bound.



### 3. Complete the release exactly in canonical order



```text

archive_clear -> reconcile -> identity -> sections -> full_profile -> validate

-> package -> install -> installed_operational -> card_reconcile -> preflight -> finalize

```



Inspect the new `automation.json` rather than guessing owner argv. Before execution, readiness is:



```powershell

& '%USERPROFILE%\AppData\Local\Programs\Python\Python314\python.exe' -B scripts/run_release_candidate.py --config <fresh-base>/automation.json --check

```



The canonical whole runner uses `--execute-all --confirm-candidate <fresh-id> --gap-id PX-OS-1067 --campaign-report .tmp/<fresh>-campaign-report.json`, with PATH and verifier set in the same invocation. Read readiness errors even if the process reports rather than raises an AutomationBlocked exception.



Require every section receipt current, then exactly one owned full profile and validation. Do not run an unsupervised raw unittest suite as certification owner. On any terminal owner failure, retain logs, close resources and stop that candidate; diagnose and create a fresh successor rather than replaying it. An interrupted running marker requires independent custody/physical process reconciliation, not deleting it and retrying.



After package, record SHA-256 and size of fresh `extension/dist/pacify-x-vscode-0.9.3.vsix`. Do not substitute the retained old `.tmp/retained-0.9.3-issued2.vsix`. Install to the successor-specific private profile, not the user's ordinary extension profile. Let canonical owner argv run packaging and installation.



Installed verification must exercise the installed artifact on Windows and Ubuntu WSL, including NSAI chat and Control Center coexistence, without hidden required failures/skips. Then run card reconciliation, preflight and finalize once. Read exact retained wheelhouse/artifact/signing-key paths from the fresh config. Do not create replacement approval or signing material. Verify the emitted certificate using the canonical `runtime.release_certification.verify_release_certificate` contract used by finalize; do not assume the publication verifier is appropriate for a private release.



### 4. Completion means all of these were observed



- Fresh runner exits zero through finalize and certificate verification succeeds.

- Fresh artifact hash/size match package/install/certificate evidence.

- Private VS Code profile reports version 0.9.3; installed operational behavior passes.

- All required current sections, full profile, validation and installed checks pass without suppressed failures/skips.

- All owned processes and temporary workspaces have truthful closure evidence; all admissions are closed.

- Worktree preserved, nothing staged/committed/pushed, no Marketplace publication.



None of the package/install/installed-operational/certification claims above has been achieved by j. Continue until these criteria are met; do not describe prior baseline operational proofs as verification of a newly packaged artifact.



## Custody and retained ambiguity - do not erase history



Earlier canonical recovery reconciled two pending resources. Eleven historical external directories failed safe reclamation due to generation mismatch or nested external links. They were retained with `retention_required=True`, not declared reclaimed: `.tmp/c4_historical_reclamation.json`, `.tmp/c4_historical_retention.json`.



The e-timeout left a cleanup effect with absent target but no acknowledgement. Original record and indeterminate cleanup evidence were retained in `.tmp/093f-interrupted-cleanup-retention.json`; no success was invented. Independent physical process closure was proven separately. Zero active counters do not mean these historical ambiguities disappeared.



Use ResourceManager's full canonical reclamation path, allowed-root containment, exact current generation/identity, nested-link checks and verified receipt. `reclamation_gate()` alone does not check all nested links. Do not delete authoritative/user/evidentiary/external/unclassified data. Do not unlink an alias target.



**Do not reuse these old instructions/helpers:**



- `.tmp/c4_settle_inline.py`: blindly marking absent paths reclaimed can mask ambiguous effects. The old handoff recommended it; that recommendation is withdrawn.

- `.tmp/c4_rel093e.py`: stale helper contains recursive configuration deletion. Preserve evidence instead.

- Old generic stale-marker advice to delete and rerun: terminal owners cannot be replayed.

- Old blanket claim that every `.tmp/c4_*.py` is safe: inspect each helper and its pinned outputs first.

- Old session-f is open / old b is current: both are obsolete.



## Practical execution notes



PowerShell 5.1 does not support `&&`. Use separate commands or structured scripts; avoid inline `python -c` quoting. A PowerShell single-quoted here-string piped to the exact Python executable with `-B -` works. For Unicode diagnostics call `sys.stdout.reconfigure(encoding='utf-8', errors='replace')`. Set PATH/verifier in each runner invocation; environment changes do not persist across tool calls.



Ledger append requires actor, normally `codex-primary`. `append_event` returns a nested payload; `read_snapshot()['work_admissions']` gives flattened entries. Use canonical closure checks including compacted closed-admission hashes; do not infer openness only from recent visible closures. Close each admission with nonempty retained evidence. Network/install/service/destructive effects each require their own single-effect admission; do not mix them into the repair session. No subagents are currently authorized or needed for this documentation task.



The latest user request authorizes continued release work, with handoff updates as items complete. The current blocker is the native timing/closure contract documented at the top. Both j and k are terminal. No runner remains active; no l successor has begun. Read the current stopping point before historical procedures.

