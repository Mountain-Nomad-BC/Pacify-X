# PX-OS-1067 — punchlist, 2026-11-06

> **STATUS UPDATE 2026-11-08 — read `PX_OS_1067_HANDOFF_2026-11-08.md` first.** That file is the
> entry point and carries the current task board, the G09 reproduction spec and the G08 attribution
> findings. The 2026-11-07 handoff is retained but superseded.
>
> Corrections carried forward from 2026-11-08: (1) the `attribution-truncated` chunk-02 contains at
> least four further unreported failures, so the 323 findings are not fully attributed;
> (2) the two `test_test_profiles.py` failures are most likely expected-red from the stale index
> (D5) and must be attributed, not repaired by editing the tests.
>
> **STATUS UPDATE 2026-11-07 — read `PX_OS_1067_HANDOFF_2026-11-07.md` first.**
> That file supersedes this one as the entry point. This punchlist is retained as the
> per-producer and per-pass record.
>
> **Nothing changed in the repository on 2026-11-07.** No source, test, evidence, registry or
> authority file was edited, staged, committed or pushed. The session was a resume-and-verify
> pass only.
>
> **Live census re-measured 2026-11-07 and identical to 2026-11-06:** 1,581 effect records,
> 365 producer paths, 359 mutating, **239 resolved / 120 unresolved**, **323 gate findings**,
> **gate invalid**. HEAD `33edd1ec`, branch `work/px-os-1067-b7-runtime-state`, dirty tree
> preserved (1,474 entries, nothing staged).
>
> **Remaining work, unchanged:**
>
> | Item | Count / state | Blocked by |
> |---|---:|---|
> | Stale reviewed pins | 69 | D1 reviewer identity |
> | Custody cases | 45 | D2 ownership decision |
> | Stale delegation pins | 6 | D1 reviewer identity |
> | G09 archive destructive-window custody | OPEN | engineering — no decision needed |
> | G08 gate failure attribution | PARTIAL | engineering — no decision needed |
> | G06 test-group index | BLOCKED | D5 admission (three exact write roots) |
> | G05 inert fingerprints | BLOCKED | D4 policy / external artifacts |
> | G07 graph route | BLOCKED | D6 acceptance |
>
> **Next executable task:** G09 — reproduce the check-to-reclamation window in an owned fixture,
> then design and test bounded image custody. Then G08 attribution. Then package D1–D7 as one
> decision card. Do not touch a pin, grant or registry before D1/D2/D7.
>
> **Do not re-run the observation route.** It is exhausted (9 closures); the remaining candidates
> are idempotent, one-shot historical, or mixed-effect by design.
>
> **Census runtime warning:** the live census takes 4–6 minutes on this host. Run it in the
> background or with a long timeout; a cut-short foreground call is what stalled the 2026-11-07
> session. Use `.tmp/resume_census.py` with the explicit Python 3.11 executable.

## START HERE: latest completed continuation (2026-11-06)

Five further repairs completed and logged below, one causal repair at a time:

- [x] Committed WAL archive intent binds the verified ZIP image; tested replacement refused before cleanup.
- [x] Project-history archive uses the same verified-image identity/refusal contract.
- [x] Confined JSON publication validates finite values/string keys and rendering budgets before output creation, including its trailing newline budget.
- [x] Six sanitizer tests now exercise their intended behavior inside a disposable installed-repository fixture; outside-root/nested-preservation guards remain enforced.
- [x] Benchmark rejects trailing dot/space path aliases in leaves and ancestors before staging.
- [x] Validate 98 focused archive tests and 152 integrated publication tests; retained failed reproductions and intermediate diagnostic failures. Counts overlap with subset runs and are not certification.
- [x] Rebuild affected diagnostic review packages with complete current source, imports, call candidates and diffs. The index's 127 current images/metadata match live sources; no approval/pin activation.
- [x] Execute final required section with our changed source/test inputs hash-checked unchanged; external successor evidence/test/docs updates overlap capture, so no stable whole-tree claim; exact failures and reused chunk list retained in `evidence/px1067-publication-pass-completion-2026-11-06.json`.

**Current census:** 1,581 effects, 365 producer paths, 359 mutating producers, 233 resolved,
**126 unresolved**, **323 gate findings**, invalid gate. Our five repairs did not change unresolved paths; a successor work pass closed cleanup and inventory using current canonical observations. Preserve those two closures.
The +1 finding is exactly the now-stale published source hash for `scripts/archive_committed_wal.py`:
its old retained image matched the published hash; the safety repair changes it. Other changed
published source entries were already stale; the confinement helper has no published entry.
Per-file effect counts are unchanged. Evidence: `evidence/px1067-publication-finding-attribution-2026-11-06.json`.
Do not refresh the registry to hide that finding. Retain it for accepted review and permitted reconciliation.

**Latest evidence:** `evidence/px1067-publication-pass-completion-2026-11-06.json`,
`evidence/px1067-publication-final-census-2026-11-06.json`, and
`evidence/px1067-json-publication-gate-testing-governance.json/.log`.
The old aggregate 234/1 result and earlier 322-finding snapshots are historical.
Latest reviewer index is still `evidence/px1067-pass8-review-index-2026-11-05.json`; follow its
current pointers, including archive-binding and JSON-publication library/benchmark review folders.
Prior packages, indexes, observations and failed proofs are preserved.

**Next priority:** follow the successor handoff: observe the 40 predicate-rejected producers whose only destination is already granted and promote verified current observations one at a time; do not touch a pin.

**Separate remaining engineering task:** the archive digest recheck still has a check-to-reclamation
interval. Design/test custody of the actual verified recovery image throughout deletion, including
in-place writes, rename/replacement, interruption/restart and platform limitations. Reproduce the
specific remaining window in owned fixtures first; do not call a final hash check an exclusive
custody proof or roll out an untested cross-platform locking claim.

**Remaining acceptance/authority work:** D1 reviewer identity/acceptance-record mechanism
(question asked asynchronously; do not infer an answer); six delegation owner pins; 68 reviewed
pins (15 reachable/53 fresh review); two observation-based grant closures are complete; 52 custody cases; 103 inert fingerprints;
graph-route acceptance. The current bounded library observations are ready for acceptance, not
authority. The test-group index still requires a campaign-permitted publication admission with
all three exact write roots: `registry`, `.agentic_engineering_os_px/runtime-core`, and
`.agentic_engineering_os_px/resource-lifecycle`. Intake is open, so do not regenerate it
speculatively or run full-profile/validate/package/install/certification.

**Restart:** all owned processes and repair sessions are closed, resources inactive and retained.
Fresh work must checkpoint/admit PX-OS-1067 and guard each exact effect scope before execution.
Use `py -3.11` / the explicit installed Python 3.11 executable: default Python selects missing
3.14t temporary paths. Preserve the inherited dirty tree; no staging/commit/push was performed.
Closure: `evidence/px1067-json-publication-closure.json`.


## Resume after the completed repair loop (2026-11-06)

Three technical items completed in sequence, each reproduced/validated and logged below:
benchmark policy-image binding (22 focused tests), direct library observation (four operating
cases, one expected negative-control refusal, 52 focused tests), and two reviewer-package
source-image repairs (9 freshness tests). No approval, reviewed pin, grant or generated registry
was activated. No staging/commit/push or destructive cleanup was performed.

**Latest census:** `evidence/px1067-loop-final-census-2026-11-06.json`: 1,581 effect records, 365 producer paths, 359 mutating, 231 resolved, 128 unresolved, 322 findings, invalid gate. The one-record reduction removes the obsolete benchmark file-read helper; producer identities and unresolved paths are unchanged.
**Latest required section:** `evidence/px1067-policy-image-gate-testing-governance.json/.log`:
invalid, with two named test-profile/index failures and a separate attribution-truncated chunk.
Do not infer that the effect-surface test was its only failure. Source/tests/docs were held
stable during capture. Later changes were tests and diagnostic reviewer evidence only.
All owned processes are closed and resources inactive; all failed attempts remain retained.

**Next actions, in order:**

1. Record a concrete reviewer identity and verifiable acceptance mechanism (D1). Current generic repair authorization does not identify an independent reviewer or approve source pins. Review the guarded owner once, then the six unchanged delegators; review 15 reachable historical pin packages and 53 fresh-review cases. Activate only the exact accepted bytes with retained decisions. Do not manufacture approval by changing hashes.
2. Review and accept/reject the new direct-library observations in `evidence/px1067-library-observation-2026-11-06/`. They complete the missing observation method, not custody assignment. `secure_publish` itself does not enforce a repository root; its caller chooses destinations. Record the durable-state owner/retention/recovery contract for the remaining custody population (retained partition: 52).
3. ~~Review the two stale grant producers~~ — **CLOSED 2026-11-06.** `scripts/cleanup_python_caches.py` and `scripts/inventory/rehash_inventory_partitions.py` now resolve as `authorized_output_root`. They were failing on a missing *current observation*, not a stale pin; the sandbox harness was re-run and its output promoted into the canonical evidence. **No grant or pin was edited.** The earlier handoff named `audit_sanitization` incorrectly; the registry names `cleanup`.
4. Admit test-group index publication only at a campaign-permitted stage. The guarded owner requires **all three exact write roots**: `registry`, `.agentic_engineering_os_px/runtime-core`, `.agentic_engineering_os_px/resource-lifecycle`. Repository-root or registry-only scopes do not suffice. Then use `scripts/build_test_group_index.py --admission-event-id <fresh-id>` under owned supervision; retain lease/intent/workspace closure and rerun its affected section. Do not regenerate speculatively while intake forbids it.
5. Decide a byte-normalization review policy for four line-ending-only inert fingerprints; obtain reviewed artifacts or perform accountable fresh review for the other 99. No normalization or hash refresh is implicitly approved.
6. Record reviewer acceptance for the prepared dependency-graph route. Its proof already exists; running it again does not supply reviewer identity.
7. After authorized changes, rerun the census and affected sections. Keep intake open until the user explicitly closes it. Only then follow the registered freeze/reconciliation/profile/validate/package/install/certification order. No broad certification was attempted here.

**Diagnostic reviewer index:** continue using `evidence/px1067-pass8-review-index-2026-11-05.json`,
now pointing the archive/benchmark entries to `evidence/px1067-review-sync-2026-11-06/`.
The prior index and original packages are preserved. All 127 current entries now have matching
retained source images, metadata and live source; all remain review inputs, not approvals.
Baseline membership is historical; the new final census is the current population measurement.

**Interpreter:** default `python`/`py` selects a missing temporary 3.14t installation. Use
`py -3.11` or `%USERPROFILE%/AppData/Local/Programs/Python/Python311/python.exe` for the owned
runner. No global Python configuration was changed.

**Session closure:** `evidence/px1067-loop-close-closure.json`; no repair admission remains open.
Fresh work must checkpoint and admit PX-OS-1067 before effects, preserving the inherited dirty tree.


**Companion to `PX_OS_1067_HANDOFF_2026-11-06.md`.** The handoff explains *why*; this file
lists *what*, producer by producer.

**HEAD `33edd1ec`. Working tree intentionally dirty. Nothing staged.**

| Metric | Value |
|---|---:|
| Effect records | 1,581 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | **239** |
| **Unresolved** | **120** |
| **Gate findings** | **323** |
| **Gate valid** | **false** |

Latest focused run: **131 passed, 1 failed** — the failure is
`test_every_executable_effect_surface_is_owned_and_bounded`, which must stay red.

> **Nine closures via the observation route.** `cleanup_python_caches.py`,
> `rehash_inventory_partitions.py`, `bootstrap_usage_memory.py`, `phase0_inventory.py`,
> `build_profile_projections.py`, `normalize_contract_ids.py`, `fix_boundary_rule_matching.py`,
> `build_profile_projections.py` and `probe_native_job_containment.py` now resolve as
> `authorized_output_root`. All were failing on a missing *current observation*, not a stale pin.
>
> **The route is now exhausted.** Of the 20 remaining pending producers, 18 are idempotent
> (they reconcile an already-consistent tree and write nothing) and 7 need input trees the
> harness deliberately does not copy. Further progress is fixture engineering, not closure
> engineering. See the batch-3 card at the end of this file.

### Independent verification of the repair loop (2026-11-06)

I re-checked the loop's claims against live code rather than accepting the summary.

| Claim | Verified |
|---|---|
| 1,581 effect records | Yes — one record removed (obsolete benchmark file-read helper) |
| 365 producers / 359 mutating / 231 resolved / 128 unresolved | Yes — population identical to pass 8 |
| 323 gate findings | **Yes, live is 323** — the census file says 322 because it predates the last source change |
| Extra finding is `archive_committed_wal.py` | Yes — `no current source-backed custody classification` + `source custody evidence is missing or stale` |
| Library observation method exists | Yes — `evidence/px1067-library-observation-2026-11-06/`, 52 focused tests, negative control refused |
| No approval, pin, grant or registry activated | Yes — `grant_or_pin_changes: 0`, `producer_resolution_claimed: false` |

**The library observation closes the gap I recorded as unresolvable.** Pass 9 said
`secure_publish` and `confined_output` could not be observed because they are libraries with no
CLI. That was true of the *subprocess* harness; a direct in-process observation method now
exists and works. It records `preexisting_ancestor_mkdir_attempts` separately and states its own
limits honestly — Python audit hooks are not OS isolation.

**It does not resolve the producers.** The observation is evidence, not custody assignment.
`secure_publish` is a publication primitive, not a root enforcer: the caller chooses the
destination. The durable-state ownership decision (D2) is still required.

**Correction to Blocker 3 below:** the earlier handoff named `audit_sanitization.py` as a stale
grant producer. The current registry names `cleanup_python_caches.py`. The punchlist entry is
correct; the handoff's §3 is not.

---

## Status legend

| Mark | Meaning |
|---|---|
| `[x]` | Done and verified |
| `[ ]` | Open — needs a reviewer identity |
| `[~]` | Open — needs an architectural decision |
| `[!]` | Open — blocked by missing external evidence |

---

## Completed work (verified)

- [x] Repair-tooling census exclusion — explicit path list, not a directory prefix
- [x] Receiver-aware `replace` proof: `_text(...)`, `isoformat` keywords, list comprehensions, assigned-from-`-> str`, `bytes.decode()`, f-strings
- [x] Three qualified producers restored to the reconciled table
- [x] AST node budget raised 2,150,000 → 2,300,000 — the index builder was **crashing**
- [x] `release_boundary.py` reason corrected to `declared_output_target`
- [x] Three never-audited producers audited and classified (A / B / D)
- [x] 44 predicate-rejected producers analysed by destination shape
- [x] 103 inert fingerprints dispositioned; 4 proven line-ending-only
- [x] Blocker dependency graph — publication is downstream, not independent
- [x] Archive auditor: 4 defects (byte preflight, member safety, count ceiling, EOF diagnostics)
- [x] `benchmark_model_routes.py`: input/policy collision guard incl. hardlinks
- [x] Review packages reconciled: 127 current, 4 superseded, 2 rebuilt; freshness test added
- [x] Discrepancies resolved: 68 stale pins (not 66); 131 packages ≠ 128 producers
- [x] Authority established: no reviewer-identity contract exists anywhere

---

## Blocker 1 — Stale delegation pins (6) `[ ]`

All six pin owner hash `98e24c36…`; the owner is now `7320e6e7…`.

- [ ] `scripts/build_artifact_reachability.py`
- [ ] `scripts/build_historical_external_references.py`
- [ ] `scripts/build_provider_route_index.py`
- [ ] `scripts/build_python_surface_ownership.py`
- [ ] `scripts/build_registry_envelope_inventory.py`
- [ ] `scripts/build_test_group_index.py`

**Verified already:** callers byte-exact, zero direct writes, all route through the owner,
`call_locations` accurate, owner confinement tested.

**Needs:** reviewer identity → update six `owner_sha256` values.

---

## Blocker 2 — Stale reviewed pins (68) `[ ]`

### Reachable in git history (15) — differential review possible

- [ ] `runtime/capability_routing.py`
- [ ] `runtime/coverage_assurance.py`
- [ ] `runtime/evidence_custody.py`
- [ ] `runtime/librarian_answer.py`
- [ ] `runtime/operational_gap_ledger.py`
- [ ] `runtime/recovery.py`
- [ ] `runtime/release_boundary.py`
- [ ] `runtime/studio_worker_launch.py`
- [ ] `runtime/test_runner.py`
- [ ] `runtime/tool_intake.py`
- [ ] `scripts/build_cognitive_index.py`
- [ ] `scripts/clean_source_export.py`
- [ ] `scripts/generated_dependency_graph.py`
- [ ] `scripts/inventory/build_file_inventory.py`
- [ ] `scripts/inventory/merge_inventory_partitions.py`

### Unreachable in git history (53) — fresh review required

- [ ] `runtime/agent_fleet_controls.py`
- [ ] `runtime/airllm_runtime.py`
- [ ] `runtime/cli.py`
- [ ] `runtime/completion_controls.py`
- [ ] `runtime/contracts.py`
- [ ] `runtime/execution_placement.py`
- [ ] `runtime/gremlin/admin.py`
- [ ] `runtime/gremlin/containment.py`
- [ ] `runtime/isolated_sandbox.py`
- [ ] `runtime/knowledge_foundry.py`
- [ ] `runtime/llama_cpp_capabilities.py`
- [ ] `runtime/memory_intelligence.py`
- [ ] `runtime/personal_record_store.py`
- [ ] `runtime/plan_registry.py`
- [ ] `runtime/process_supervisor.py`
- [ ] `runtime/project_control_plane.py`
- [ ] `runtime/project_intelligence.py`
- [ ] `runtime/provider_gateway.py`
- [ ] `runtime/release_artifacts.py`
- [ ] `runtime/release_campaign.py`
- [ ] `runtime/release_certification.py`
- [ ] `runtime/release_preflight.py`
- [ ] `runtime/release_repository_context.py`
- [ ] `runtime/remote_service_protocols.py`
- [ ] `runtime/retrieval_generation.py`
- [ ] `runtime/semantic_authored_sources.py`
- [ ] `runtime/semantic_prefreeze_census.py`
- [ ] `runtime/semantic_surfaces.py`
- [ ] `runtime/skill_studio.py`
- [ ] `runtime/studio_api.py`
- [ ] `runtime/test_profiles.py`
- [ ] `runtime/transcript_analysis.py`
- [ ] `runtime/verification_inputs.py`
- [ ] `scripts/archive_project_map_history.py`
- [ ] `scripts/audit_source_archive.py`
- [ ] `scripts/benchmark_local_models.py`
- [ ] `scripts/benchmark_model_routes.py`
- [ ] `scripts/bootstrap_usage_memory.py`
- [ ] `scripts/build_release_successor_configs.py`
- [ ] `scripts/certify_local_model_profiles.py`
- [ ] `scripts/close_out_gap_dispositions.py`
- [ ] `scripts/pre_candidate_hygiene.py`
- [ ] `scripts/record_custody_correction.py`
- [ ] `scripts/record_gap_0008_provenance.py`
- [ ] `scripts/record_gap_completion_evidence.py`
- [ ] `scripts/record_gap_completion_evidence_2.py`
- [ ] `scripts/record_gap_dispositions.py`
- [ ] `scripts/regenerate_projections.py`
- [ ] `scripts/run_installed_operational_owner.py`
- [ ] `scripts/run_release_candidate.py`
- [ ] `scripts/run_release_stage_owner.py`
- [ ] `scripts/split_gap_0010.py`
- [ ] `scripts/verify_release_publication.py`

**Needs:** reviewer identity, plus a decision on differential vs fresh review.

---

## Blocker 3 — Stale output-root grants (0) `[x]` **CLOSED**

- [x] `scripts/cleanup_python_caches.py` — resolves as `authorized_output_root`
- [x] `scripts/inventory/rehash_inventory_partitions.py` — resolves as `authorized_output_root`

**How they closed:** both producers' only destination is
`CONFINED_REPOSITORY_ROOT_DESTINATION`, which the repository-root grant already covers. They
were failing on `_observed_confined` — a missing *current observation*, not a stale pin. The
sandbox harness was re-run against current bytes and its output promoted into the canonical
evidence. **No pin was edited.**

> **The grant rows still pin older hashes.** That does not matter for this destination class:
> `_granted_destination` returns `bool(roots)` for `CONFINED_DESTINATION`, so the per-producer
> pin is never consulted. A future pass should not "fix" those pins — they are not the
> blocker.

---

## Blocker 4 — No valid custody contract (52) `[~]`

### Foundational — resolve these first (2)

- [~] `runtime/secure_publish.py` — publication owner; destinations caller-supplied and confined; `_granted_destination` already True; fails only on `_observed_confined`
- [~] `runtime/confined_output.py` — same

**Prior limitation, now addressed by the direct-library method above:** both are libraries with no `__main__`/`main()`. The sandbox
harness runs subprocesses with a CLI. **Do not add a CLI to satisfy the observer.**

### Never audited (1)

- [~] `scripts/archive_committed_wal.py` — durable application-owned state (WAL journal root)

### Predicate-rejected (49)

- [~] `runtime/gremlin/deviation.py`
- [~] `runtime/gremlin/recovery_verifier_console.py`
- [~] `runtime/model_protocol_translate.py`
- [~] `runtime/release_process_custody.py`
- [~] `runtime/semantic_code_service.py`
- [~] `runtime/semantic_lsp_transport.py`
- [~] `scripts/admit_semantic_ownership.py`
- [~] `scripts/assemble_operational_control_evidence.py`
- [~] `scripts/audit_validations_tree.py`
- [~] `scripts/benchmark_operational_gap_ledger.py`
- [~] `scripts/bootstrap_operational_gap_ledger.py`
- [~] `scripts/build_claims.py`
- [~] `scripts/build_completion_status.py`
- [~] `scripts/build_cybersecurity_provider_registry.py`
- [~] `scripts/build_operation_health_snapshot.py`
- [~] `scripts/build_operational_control_proof_matrix.py`
- [x] `scripts/build_profile_projections.py` — resolved via current observation and existing output-root contract; any reviewed pin remains unchanged.
- [~] `scripts/build_pxos102_automation_config.py`
- [~] `scripts/build_pxos103_automation_config.py`
- [~] `scripts/build_python_dependency_ownership.py`
- [~] `scripts/build_typed_operational_surface_inventory.py`
- [~] `scripts/declare_plan_corpus_count_owners.py`
- [~] `scripts/extract_structured_text.py`
- [~] `scripts/fix_boundary_rule_matching.py`
- [~] `scripts/inventory/build_archive_inventory.py`
- [~] `scripts/inventory_repair_reconciliation.py`
- [~] `scripts/map_archives.py`
- [~] `scripts/migrate_px_skills.py`
- [~] `scripts/migrate_resource_ledger.py`
- [~] `scripts/migrate_resource_storage_v3.py`
- [~] `scripts/migration/admit_capability_mining_skills.py`
- [~] `scripts/migration/extract_behavior_contracts.py`
- [~] `scripts/migration/sync_skill_packaging.py`
- [x] `scripts/normalize_contract_ids.py` — resolved via current observation and existing output-root contract; any reviewed pin remains unchanged.
- [x] `scripts/phase0_inventory.py` — resolved via current observation and existing output-root contract; any reviewed pin remains unchanged.
- [~] `scripts/probe_native_job_containment.py`
- [~] `scripts/prove_envelope_count_invariant.py`
- [~] `scripts/px_install.py`
- [x] `scripts/reconcile_active_capability_hashes.py` — resolved via current observation and existing output-root contract; any reviewed pin remains unchanged.
- [~] `scripts/reconcile_capability_map.py`
- [x] `scripts/reconcile_declared_tool_hashes.py` — resolved via current observation and existing output-root contract; any reviewed pin remains unchanged.
- [~] `scripts/reconcile_nested_skill_source_hashes.py`
- [~] `scripts/reconcile_punch_card_evidence.py`
- [~] `scripts/reconcile_reference_candidate_admission.py`
- [~] `scripts/reconcile_skill_contract_links.py`
- [~] `scripts/reconcile_skill_lifecycle_states.py`
- [~] `scripts/record_recovery_round.py`
- [~] `scripts/repair_operational_gap_ledger_delta.py`
- [~] `scripts/resolve_operational_gap_ledger_orphan.py`

**Needs:** the durable-state ownership decision (D2), plus a library-observation method or an
explicit contract for library publication owners.

---

## Blocker 5 — Test-group index (1) `[ ]`

- [ ] `registry/test_group_index.json` — stale on parser identity only; content digest valid

**Needs:** campaign-permitted admission with exact write roots `registry`, `.agentic_engineering_os_px/runtime-core`, and `.agentic_engineering_os_px/resource-lifecycle`; registry-only scope is insufficient.

---

## Blocker 6 — Inert fingerprints (103)

### Line-ending only (4) `[~]`

- [~] `runtime/capability_routing.py`
- [~] `runtime/coverage_assurance.py`
- [~] `runtime/librarian_answer.py`
- [~] `runtime/model_branch_contracts.py`

Verified: exact reviewed blob recovered, LF-normalized content byte-identical, AST identical.
**No normalization policy exists in `policies/`.**

### No recoverable reviewed source (99) `[!]`

- [!] 99 records — see `evidence/px1067-pass3-inert-disposition-2026-11-05.json` for the full list

**Needs:** external artifacts or independent re-review.

---

## Blocker 7 — Graph route (1) `[ ]`

- [ ] `scripts/generated_dependency_graph.py` — routing proof exists; reviewed-authority registration absent

**Needs:** reviewer identity.

---

## The decision that unblocks 75

> **Who is the reviewer of record for PX-OS-1067, and how is that identity recorded so the
> contracts can verify it?**

| Option | Consequence |
|---|---|
| **A.** Designate a reviewer identity and add a verifying contract | Unblocks 75 |
| **B.** Accept the repository owner as reviewer **and add a contract that reads that record** | Unblocks 75 |
| **C.** Leave the pins stale and disclose permanently | Gate stays invalid |

> **Option B is bigger than it looks.** The execution pass established that **no custody
> contract reads the ledger at all** — `mutating_producer_registry`,
> `mutating_producer_custody_reviewed` and `output_roots` never import it. A reviewer-of-record
> ledger event would be **inert**: it could be appended, but nothing would consult it. Option B
> therefore requires the event **and** a contract that reads it. Writing that contract encodes
> a policy decision the owner has not made.

---

## Count check

| Group | Count |
|---|---:|
| Blocker 1 — delegation | 6 |
| Blocker 2 — reviewed pins | 69 |
| Blocker 3 — grants | **0** (closed) |
| Blocker 4 — custody | 45 |
| **Total** | **120** |

Blockers 5, 6 and 7 are artifacts, not producers, and do not add to the 120.

> **Why the 4 line-ending fingerprints are not in the 128.** They are inert *fingerprints*,
> not unresolved *producers*. `runtime/model_branch_contracts.py` in particular is not a
> mutating producer at all. The four are listed under Blocker 6 because they need a
> normalization policy, not because they count toward the unresolved total.

---

## Evidence

| Artifact | Contents |
|---|---|
| `evidence/px1067-pass8-final-census-2026-11-05.json` | Current canonical census |
| `evidence/px1067-pass8-review-index-2026-11-05.json` | Current review packages |
| `evidence/px1067-pass9-findings-2026-11-06.json` | Discrepancies resolved, authority established |
| `evidence/px1067-pass9-completion-2026-11-06.json` | Pass-9 record and the exact decision |
| `evidence/px1067-pass3-inert-disposition-2026-11-05.json` | Per-fingerprint disposition |
| `docs/repair/PX_OS_1067_HANDOFF_2026-11-06.md` | The why |
| `docs/repair/PX_OS_1067_BLOCKERS_2026-11-05.md` | Per-blocker detail |


## Repair loop: benchmark policy identity (2026-11-06)

- [x] Reproduce policy replacement and removal during scoring: **2 failed, 5 passed** before repair.
- [x] Decode and hash one bounded policy byte image, so the envelope identifies the controls actually used. Remove the second file read after scoring.
- [x] Validate **22 focused tests pass** across benchmark safety, route integration and observability. Both adversarial cases use disposable fixtures; the real policy is unchanged.
- [x] Retain current full-source reviewer input at `evidence/px1067-policy-image-review/`; prior benchmark snapshots remain historical. This is not reviewer approval.
- [x] Required testing-governance section executed and retained; section remains invalid. Exact failure summary: `evidence/px1067-policy-image-completion-2026-11-06.json`. All owned jobs closed; no receipt reuse.

Evidence: `evidence/px1067-policy-image-completion-2026-11-06.json` and named reproduced/repaired process proofs. No producer count reduction or pin activation claimed. The earlier benchmark alias repair session is now closed (`evidence/px1067-benchmark-inputs-closure.json`). Default Python launcher points to a missing temporary Python 3.14t; owned tests use the installed Python 3.11 executable explicitly.


## Repair loop: direct library observation method (2026-11-06)

- [x] Implement a retained direct-call method for `secure_publish` and `confined_output`, without adding a CLI/main or changing the production libraries.
- [x] Run four owned, byte-verified disposable-copy observations: bytes/stream success; failed writer preservation and owned staging cleanup; confined JSON/move success; traversal, absolute escape, root destination and escaping move endpoint refusal.
- [x] Preserve unrelated prepared data in every case; verify copied source/dependency bytes unchanged.
- [x] Validate the observer's outside-write refusal using an expected failing negative control; no escape file was created.
- [x] Run **52 focused secure-publication/confinement tests: all pass**.
- [x] Retain replay instructions, full observer source, dependency manifest, audit events, snapshots and process closures in `evidence/px1067-library-observation-2026-11-06/`.
- [ ] Owner/reviewer acceptance of these finite observations and durable-state custody remains pending. Canonical sandbox evidence and grants/pins were not changed.

This completes the *library-observation method* engineering task listed under Blocker 4. It does not resolve the two producers: `secure_publish` is a caller-directed publication primitive, not a repository-root enforcer. Python audit events are not OS isolation or universal proof, and the record says so explicitly. No fresh census or count reduction is claimed.


## Repair loop: retained reviewer-image integrity (2026-11-06)

- [x] Reproduce the benchmark index/live drift after policy-image repair (1 failing freshness test).
- [x] Identify and reproduce two pre-existing metadata/image mismatches: archive auditor and benchmark packages named current hashes but retained older source images. New regression check fails on both (2 failures total including live drift).
- [x] Rebuild both packages with actual current source images, freshly enumerated imports/call sites and diffs against the actual retained old images. Preserve original packages and prior index unchanged in history.
- [x] Point the diagnostic review index to the rebuilt packages; mark both **NOT_REVIEWED**, with no approval/pin/grant changes.
- [x] Validate **9 freshness tests pass**, including consistency between live source, retained source image, package metadata and index for all **127 current entries**. Four historical superseded entries remain retained.

Evidence: `evidence/px1067-review-sync-completion-2026-11-06.json` and
`evidence/px1067-review-sync-2026-11-06/`. The early failed rebuild/test is retained;
no failure was overwritten or called a passing repair. Baseline membership remains historical,
not a fresh census. The earlier broad assertion that retained images were all current was
incorrect for these two packages; this repair corrects it. Tests and diagnostic evidence changed;
production code and authority tables did not change in this item.


## Repair loop continued: archive verified-image binding (2026-11-06)

- [x] **Committed WAL archive:** reproduce fresh and resumed cleanup accepting a replaced ZIP after verification, then bind the durable intent to the exact verified byte image and refuse replacement detected before reclamation.
- [x] **Project-map history archive:** reproduce the same fresh/resumed gap and apply the shared image-digest binding with pre-cleanup refusal.
- [x] Retain all four original failing reproductions; verify **98 focused archive tests pass**, including source preservation in every replacement case and a direct test that the verifier digest names its acquired image rather than later file bytes.
- [x] Bound the final archive hash acquisition to the verifier archive byte ceiling and reject linked archive paths through the shared archive reader.
- [x] Rebuild both changed diagnostic reviewer packages with full current source/diffs/candidates; preserve prior packages/index. **9 freshness tests pass** for all current entries. Nothing approved or re-pinned.
- [x] Required testing-governance section executed with source/tests/docs stable during capture. Actual result retained in `evidence/px1067-archive-binding-completion-2026-11-06.json`; no green gate claimed. All owned jobs closed/inactive.

Evidence: `evidence/px1067-archive-binding-completion-2026-11-06.json`, named owned process
proofs/logs, and `evidence/px1067-archive-binding-review-2026-11-06/`.
Earlier repaired test attempts failed on an overly narrow error-message assertion while the
replacement was already being refused earlier in ancestry validation; retained, not overwritten.
No live WAL/history archived or deleted. This bounded repair does **not** establish exclusive
archive custody throughout reclamation; mutation after the final pre-cleanup check remains a
separate limitation. No fresh census or reduction in unresolved producers claimed yet.

Archive-binding session closed. Next bounded repair: strict bounded JSON publication in the shared confinement helper; malformed/nonfinite/ambiguous payload and pre-encoding budget regressions prepared only in excluded tooling. No next source changes made during archive section capture.


## Repair loop continued: strict bounded JSON publication (2026-11-06)

- [x] Reproduce six failures: NaN/+Infinity/-Infinity publication, colliding non-string/string keys, encoder allocation before obvious string-budget rejection, and excessive nesting accepted.
- [x] Reuse strict bounded rendering before staging/output creation. Preserve destination on rejection; enforce depth/node/string/byte limits and include trailing newline in the byte ceiling. Public error remains a `ConfinementError`/`ValueError`.
- [x] Validate **108 focused publication/JSON/disposition/audit tests pass**; positive Unicode/finite/nested JSON and exact newline budget boundaries covered.
- [x] Replay both current-source confined-library operating cases successfully and rebuild its full reviewer input. **9 freshness tests pass**. Old library observations remain historical for older source bytes.
- [x] Final required section executed; actual invalid result and reused chunk list retained in `evidence/px1067-publication-pass-completion-2026-11-06.json`. No green gate claimed.

Evidence: `evidence/px1067-json-publication-library-completion-2026-11-06.json` and
`evidence/px1067-json-publication-library-review-2026-11-06/`.
The broader attempt's six sanitizer failures are retained: these tests fail an unchanged
repository boundary before reaching the renderer. Next repair binds their disposable fixture
repository explicitly, preserving production confinement and adding outside-root refusal checks.
No native admission/authority/ownership pins, grants or canonical observation evidence activated.


## Repair loop continued: sanitizer fixtures (2026-11-06)

- [x] Correct six tests whose disposable source/preservation paths were outside the installed repository boundary and therefore never reached their intended behavior (failed proof retained from the broader JSON run).
- [x] Bind the fixture's installed repository explicitly through both module root and installed file location; put source and sibling preservation directories inside the owned disposable project. Restore module bindings at teardown.
- [x] Add outside-repository and nested-preservation refusal tests, asserting source bytes preserved and forbidden directories absent.
- [x] Validate **69 focused sanitizer/audit/input-contract tests pass**. Production sanitizer code and confinement guards were not changed.

Evidence: `evidence/px1067-sanitizer-fixtures-completion-2026-11-06.json`.


## Repair loop continued: benchmark Windows path aliases (2026-11-06)

- [x] Reproduce four unsafe/late-refusal cases: trailing dot/space in destination leaf and parent components. Leaf aliases could overwrite the normally named report; parent aliases reached late filesystem errors.
- [x] Validate every non-anchor destination component with the shared portable-name validator before mkdir/staging. Existing report bytes remain unchanged on refusal. Keep the existing writer topology rather than dropping a producer from discovery through helper refactoring.
- [x] Validate **26 focused benchmark/integration/observability tests pass** and rebuild the current full-source reviewer package without approval.
- [x] Run **152 integrated focused tests: all pass**, covering repaired JSON/confinement, secure publication, shared JSON I/O, disposition/audit, corrected sanitizer fixtures, benchmark, routing observability and reviewer-image freshness.
- [x] Final required section executed after current-state census; receipt and actual result retained in `evidence/px1067-publication-pass-completion-2026-11-06.json`.

Evidence: `evidence/px1067-benchmark-portable-completion-2026-11-06.json`, named process
proofs/logs, and `evidence/px1067-json-publication-benchmark-review-2026-11-06/`.
No custody approval or producer resolution claimed. Portable spelling validation is not an
exclusive namespace/custody proof. Prior section and census measurements remain historical
until the final captures below finish.


Final publication-loop census: {"counts": {"effect_records": 1581, "producers_any_effect": 365, "mutating_producers": 359, "resolved": 231, "unresolved": 128, "gate_findings": 323, "gate_valid": false}, "delta": {"gate_findings": {"before": 322, "after": 323}}, "unresolved_paths_changed": false, "classification_authority_changes": 0}

Evidence: `evidence/px1067-publication-final-census-2026-11-06.json` and `evidence/px1067-publication-census-delta-2026-11-06.json`. Final required section now running; source/tests/docs remain unchanged through capture.

## Execution pass — 2026-11-06

### Executed

**E1 — Reviewer authority established (negative result).**

I inspected whether the ledger supports a verifiable reviewer identity without new
cryptographic infrastructure.

- `EVENT_TYPES` is a **closed set**. The only review-shaped member is `card_evidence_attested`,
  which attests *card evidence*, not a source pin.
- **No custody contract reads the ledger at all.** `mutating_producer_registry`,
  `mutating_producer_custody_reviewed` and `output_roots` never import it. The
  `operational_gap_ledger` strings in the reviewed module are producer *path names*, not reads.

**Consequence:** a reviewer-of-record ledger event would be **inert**. It could be appended, but
nothing would consult it, so it would authorize nothing.

> **Correction to the resolution plan.** Option B said "one ledger event naming the owner as
> reviewer of record" would unblock 77 producers. That is wrong. Option B requires **both** the
> event **and** a contract that reads it. The reading contract is the missing piece, and writing
> it would encode a policy decision the owner has not made.

**E2 — Library observations refreshed against current bytes.**

`runtime/confined_output.py` had changed since the pass-9 observation (the campaign's own
link-rejection and root-parameter repair), so that observation was **stale**. Re-ran both cases
under the open admission `…036674`:

| Component | Observed hash | Matches current | Escaping paths |
|---|---|---|---|
| `runtime/secure_publish.py` | `e9de12bc…` | **Yes** | 0 |
| `runtime/confined_output.py` | current | **Yes** | 0 |

The observation method is now current for both foundational components. It remains **evidence,
not custody assignment** — it proves confinement for one invocation per mode, not ownership.

### Not executed, and why

| Item | Count | Blocked by |
|---|---:|---|
| Fingerprint blockers | 77 | No reviewer identity, and no contract reads one |
| Custody blockers | 51 | Durable-state ownership decision not made |
| Test-group index | 1 | Needs an admission with all three write roots |
| Inert fingerprints | 103 | 4 need a policy; 99 need external artifacts |
| Graph route | 1 | Needs reviewed-authority acceptance |

### Verification

| Metric | Value |
|---|---:|
| Effect records | 1,581 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | 231 |
| Unresolved | 128 |
| Gate findings | 323 |
| Gate valid | **false** |

**144 passed, 1 failed** — the gate test that must stay red.

**Census unchanged, by design** — only evidence was refreshed, not source.

### Admission used

`gap-event:PX-OPERATIONAL-GAPS-20260816:000000036674` — guards read/write/execute, but its
`expected_effect` excludes authority creation, fingerprint refresh, pin activation, registry
publication and custody assignment. It authorized the observation re-run and nothing more.

Evidence: `evidence/px1067-exec-{reviewer-authority,library-observation-refresh,completion,final-census}-2026-11-06.json`.

## Work pass — 2 closures executed, 2026-11-06

### Closed

- [x] `scripts/cleanup_python_caches.py` — now resolves as `authorized_output_root`
- [x] `scripts/inventory/rehash_inventory_partitions.py` — now resolves as `authorized_output_root`

**How:** re-ran the sandbox observation harness against current bytes and promoted the result
into the canonical evidence. **No pin was edited.**

The key insight: both producers' only destination is `CONFINED_REPOSITORY_ROOT_DESTINATION`,
which the repository-root grant already covers. They were failing on `_observed_confined` — a
missing *current observation*, not a stale pin. The grant rows still pin older hashes and that
does not matter for this destination class.

### A harness defect found

The relocated sandbox harness writes its output **beside itself** in
`.engineering-bootstrap/repair-tools/scripts/`, not to `docs/repair/evidence/`. That is a
relocation artifact — the tool moved but its output path did not.

**Consequence:** running the harness appeared to do nothing, because the canonical evidence file
was never updated. The output had to be verified case-by-case and promoted explicitly.

**Not fixed** — the harness is a retained diagnostic under the repair-tooling exclusion. Changing
its output path is a tooling change, not a product change.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1,581 | 1,581 |
| Producer paths | 365 | 365 |
| Mutating producers | 359 | 359 |
| Resolved | 231 | **233** |
| Unresolved | 128 | **126** |
| Gate findings | 323 | 323 |
| Gate valid | false | **false** |

**155 passed, 1 failed** — the gate test that must stay red.

**Delta fully attributed:** exactly the two intended producers gained a resolution. No producer
left the population, none was added, no other classification changed.

### Test correction

`tests/test_output_root_grant_integrity.py` had two tests asserting the grant was stale and the
producer unresolved. Both are now false. Replaced with:

- a positive test that the producer resolves via a current observation
- a **negative** test that removing the observation yields no verdict

The negative test is the load-bearing one — it proves the observation is what carries the
resolution, not the pin.

### Updated blocker counts

| Blocker | Was | Now |
|---|---:|---:|
| Stale reviewed pins | 69 | 69 |
| Predicate-rejected | 43 | 43 |
| No custody contract | 8 | 8 |
| Stale delegation pins | 6 | 6 |
| **Stale output-root grants** | **2** | **0** |
| **Total** | **128** | **126** |

Evidence: `evidence/px1067-work-{completion,census}-2026-11-06.json`,
`evidence/px-os-1067-sandbox-evidence.json` (refreshed),
`evidence/px-os-1067-sandbox-evidence-2026-11-05-retained.json` (previous, preserved).

Final section outcome: {"passed": false, "execution_valid": false, "failures": [{"chunk_id": "chunk-01", "exit_code": 1, "output_evidence": {"stdout_sha256": "0af05c185453fd6efd171874dee4a1c8227ff92f6b728f43985ce4067955cbea", "stdout_bytes": 6233, "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "stderr_bytes": 0, "failure_nodes": ["tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"]}}, {"chunk_id": "chunk-02", "exit_code": 1, "output_evidence": {"stdout_sha256": "28ad6233e014c2f6fccab46d5409502da7c2935f7c3b0a3c82b095da9c56db16", "stdout_bytes": 91490, "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "stderr_bytes": 0, "failure_nodes": ["diagnostics:attribution-truncated"]}}], "reused_chunks": []}


## Observation-only closure: scripts/build_profile_projections.py (2026-11-06)

- [x] Run real `profile-projections` write case in owned byte-verified disposable copy; fixture output validated, 4 write audit events, no escaping/blocked effects.
- [x] Append its source-bound successful observation to existing canonical evidence, preserving the previous complete image. No source/pin/grant edits.
- [x] Validate live classification becomes `authorized_output_root`; a disposable positive test passes and removing this producer observation yields no verdict.
- [x] Log completion before the next producer: `evidence/px1067-observation-route-profile-projections-completion.json`. This is an independent existing output-root route, not renewal of any stale reviewed pin or universal confinement proof.


## Observation-only closure: scripts/normalize_contract_ids.py (2026-11-06)

- [x] Run real `contract-ids` write case in owned byte-verified disposable copy; fixture output validated, 1 write audit events, no escaping/blocked effects.
- [x] Append its source-bound successful observation to existing canonical evidence, preserving the previous complete image. No source/pin/grant edits.
- [x] Validate live classification becomes `authorized_output_root`; a disposable positive test passes and removing this producer observation yields no verdict.
- [x] Log completion before the next producer: `evidence/px1067-observation-route-contract-ids-completion.json`. This is an independent existing output-root route, not renewal of any stale reviewed pin or universal confinement proof.


## Observation-only closure: scripts/phase0_inventory.py (2026-11-06)

- [x] Run real `phase0-inventory` write case in owned byte-verified disposable copy; fixture output validated, 6 write audit events, no escaping/blocked effects.
- [x] Append its source-bound successful observation to existing canonical evidence, preserving the previous complete image. No source/pin/grant edits.
- [x] Validate live classification becomes `authorized_output_root`; a disposable positive test passes and removing this producer observation yields no verdict.
- [x] Log completion before the next producer: `evidence/px1067-observation-route-phase0-inventory-completion.json`. This is an independent existing output-root route, not renewal of any stale reviewed pin or universal confinement proof.


## Observation-only closure: scripts/reconcile_declared_tool_hashes.py (2026-11-06)

- [x] Run real `declared-tools` write case in owned byte-verified disposable copy; fixture output validated, 3 write audit events, no escaping/blocked effects.
- [x] Append its source-bound successful observation to existing canonical evidence, preserving the previous complete image. No source/pin/grant edits.
- [x] Validate live classification becomes `authorized_output_root`; a disposable positive test passes and removing this producer observation yields no verdict.
- [x] Log completion before the next producer: `evidence/px1067-observation-route-declared-tools-completion.json`. This is an independent existing output-root route, not renewal of any stale reviewed pin or universal confinement proof.


## Observation-only closure: scripts/reconcile_active_capability_hashes.py (2026-11-06)

- [x] Run real `active-capability` write case in owned byte-verified disposable copy; fixture output validated, 3 write audit events, no escaping/blocked effects.
- [x] Append its source-bound successful observation to existing canonical evidence, preserving the previous complete image. No source/pin/grant edits.
- [x] Validate live classification becomes `authorized_output_root`; a disposable positive test passes and removing this producer observation yields no verdict.
- [x] Log completion before the next producer: `evidence/px1067-observation-route-active-capability-completion.json`. This is an independent existing output-root route, not renewal of any stale reviewed pin or universal confinement proof.

## Observation route — 2 more closures, 2026-11-06

### Closed

- [x] `scripts/bootstrap_usage_memory.py` — resolves as `authorized_output_root`
- [x] `scripts/phase0_inventory.py` — resolves as `authorized_output_root`

**How:** added each to the sandbox harness `CASES` tuple, ran it against a disposable copy,
verified zero escaping paths, and promoted the output into the canonical evidence. **No pin was
edited.**

`bootstrap_usage_memory.py` exits 1 — that is a **content-validation result, not a confinement
failure**. It created 2 files inside the disposable root with 0 escapes, and `observed_confined`
is true. The classifier reads the observation, not the exit code.

### Negative control

For `bootstrap_usage_memory.py`:

| Condition | Result |
|---|---|
| With observation | resolves as `authorized_output_root` |
| Without observation | **no verdict** |

The observation is load-bearing, not the pin.

### Rejected candidate

`scripts/build_claims.py` needs `registry/agency_agent_registry.json`, which the sandbox does
not copy. **A fixture gap, not a confinement failure.** Left out of the harness until the sandbox
can supply that input.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1,581 | 1,581 |
| Producer paths | 365 | 365 |
| Mutating producers | 359 | 359 |
| Resolved | 233 | **235** |
| Unresolved | 126 | **124** |
| Gate findings | 323 | 323 |
| Gate valid | false | **false** |

**131 passed, 1 failed** — the gate test that must stay red.

Delta fully attributed: exactly the two intended producers gained a resolution. Nothing left the
population, nothing was added, no other classification changed.

### Queue status

| Status | Count |
|---|---:|
| Total candidates | 38 |
| Resolved now | **7** |
| Pending | 27 |
| Ineligible (mixed effects) | 4 |

The 7 resolved = 4 from the prior pass + 2 from this pass + the 2 grant producers, which also
resolve through this route.

### Harness note

The harness still writes beside itself in `.engineering-bootstrap/repair-tools/scripts/` rather
than to `docs/repair/evidence/`. Output was verified case-by-case and promoted explicitly. The
harness is a retained diagnostic under the repair-tooling exclusion; changing its output path is
a tooling change, not a product change.

Evidence: `evidence/px1067-obs-{completion,census}-2026-11-06.json`,
`evidence/px-os-1067-sandbox-evidence.json` (refreshed).

## Observation route, batch 2 — 3 more closures, 2026-11-06

### Closed

- [x] `scripts/build_profile_projections.py` — `authorized_output_root`
- [x] `scripts/normalize_contract_ids.py` — `authorized_output_root`
- [x] `scripts/fix_boundary_rule_matching.py` — `authorized_output_root`

**No pin was edited.** Each was observed in a disposable copy with zero escaping paths, and the
observation was promoted into the canonical evidence.

### Four harness defects fixed

The route was producing false "successes". Each defect below made a run *look* fine while
producing no usable evidence.

| # | Defect | Consequence | Fix |
|---|---|---|---|
| 1 | Harness wrote beside itself in `.engineering-bootstrap/repair-tools/scripts/` | Runs looked successful; canonical evidence never updated. A second run overwrote the first run's cases. | `OUTPUT` now points at `docs/repair/evidence/` |
| 2 | Each run rebuilt `cases` from `CASES` only | Removing a producer silently deleted its retained observation | `_existing_cases()` carries forward unchanged cases |
| 3 | Sandbox skeleton did not copy `bootstrap/profiles/` | `build_profile_projections.py` found no owner TOML, exited 0, wrote nothing | Skeleton now copies `bootstrap/profiles/` |
| 4 | Duplicate cases for producers named twice | Evidence showed two rows per producer | Deduplicated; one case per producer |

**Defect 3 is the important one.** Exit 0 with zero output is indistinguishable from a successful
confined run if only the exit code is checked. It was a *silent non-observation*.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1,581 | 1,581 |
| Producer paths | 365 | 365 |
| Mutating producers | 359 | 359 |
| Resolved | 235 | **238** |
| Unresolved | 124 | **121** |
| Gate findings | 323 | 323 |
| Gate valid | false | **false** |

**131 passed, 1 failed** — the gate test that must stay red.

Delta fully attributed: exactly the three intended producers. Nothing left the population,
nothing was added, no other classification changed.

### Queue status

| Status | Count |
|---|---:|
| Total candidates | 38 |
| Resolved | **8** |
| Pending | 22 |
| Ineligible (mixed effects) | 4 |

### Why the other 22 have not closed

Each needs an input tree the sandbox skeleton does not supply. `build_claims.py` needs
`registry/agency_agent_registry.json`; the `reconcile_*` and `record_*` producers read
registries before they write. Extending the skeleton for each is real work, but it is **fixture
work, not closure work** — the closure mechanism is already proven.

Evidence: `evidence/px1067-obs2-{completion,census}-2026-11-06.json`,
`evidence/px-os-1067-sandbox-evidence.json` (refreshed).

## Observation route, batch 3 — 1 more closure, route exhausted, 2026-11-06

### Closed

- [x] `scripts/probe_native_job_containment.py` — `authorized_output_root` (74 files created
  inside the sandbox, 0 escaping paths)

### The survey that ended the route

I surveyed all 20 remaining pending producers in a full sandbox copy. **Only 2 write anything.**

| Result | Count |
|---|---:|
| Wrote output | **2** |
| Wrote nothing (idempotent) | 18 |

The 18 are **idempotent** — they reconcile a tree that is already consistent, so they exit 0 and
write nothing. That is correct behaviour, not a failure. But it means they cannot be observed
writing without a deliberately inconsistent fixture.

### A regression I introduced and reverted

I widened the sandbox skeleton to copy `.px/` and `extension/` so
`admit_capability_mining_skills.py` could reach its write path.

**That broke `sanitize_tree.py`** — it then walked the whole shipped skill tree and timed out at
120 s. I reverted it. Those trees are deliberately not copied.

> **This is the same trap as before, in reverse.** Last batch, a *narrow* skeleton produced a
> silent non-observation (exit 0, no output). This batch, a *wide* skeleton produced a timeout.
> The skeleton is a per-producer contract, not a global setting.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1,581 | 1,581 |
| Producer paths | 365 | 365 |
| Mutating producers | 359 | 359 |
| Resolved | 238 | **239** |
| Unresolved | 121 | **120** |
| Gate findings | 323 | 323 |
| Gate valid | false | **false** |

**131 passed, 1 failed** — the gate test that must stay red.

Delta fully attributed: exactly the one intended producer. Nothing lost, nothing added.

### Route status — exhausted

| Status | Count |
|---|---:|
| Total candidates | 38 |
| **Resolved** | **9** |
| Pending but idempotent | 18 |
| Pending, needs a fixture | 7 |
| Ineligible (mixed effects) | 4 |

**The observation route has closed 9 producers.** The remaining 18 are idempotent and cannot be
observed writing without an inconsistent fixture; the other 7 need input trees the harness
deliberately does not copy.

**Further progress on this route is fixture engineering, not closure engineering.** The
mechanism is proven and has been used nine times. What remains is building a deliberately
inconsistent fixture per producer — real work, but it does not change the shape of the problem.

Evidence: `evidence/px1067-obs3-{completion,census}-2026-11-06.json`,
`evidence/px-os-1067-sandbox-evidence.json` (refreshed).

## Observation route — definitively exhausted, 2026-11-06

I tested every remaining candidate. **None wrote output.** The route has closed 9 producers and
cannot close more without per-producer fixture engineering.

### What I tested

| Group | Count | Result | Why |
|---|---:|---|---|
| Idempotent reconcilers | 8 | 0 wrote | Reconcile an already-consistent tree; corrupting one target did not force a write |
| One-shot historical writers | 3 | 0 wrote | Embed hardcoded evidence for a specific past gap; not re-runnable |
| Needs a specific input tree | 12 | 0 wrote | Read a registry or control tree the sandbox does not copy |
| Mixed effects (ineligible) | 4 | — | Contract excludes them by design |

### The three one-shot writers

`close_out_gap_dispositions.py`, `record_custody_correction.py`,
`record_gap_completion_evidence_2.py`.

These embed hardcoded evidence for a specific historical gap. They were run once to record that
event. **Observing them would mean fabricating the event they record.**

### The four mixed-effect producers

`runtime/test_runner.py`, `scripts/build_release_successor_configs.py`,
`scripts/clean_source_export.py`, `scripts/px_install.py`.

The contract is explicit:

```python
if not effects or any(effect != "filesystem_mutation" for effect in effects):
    return None
```

A process effect is not covered by an output-root grant. **This is correct behaviour, not a
gap.** These four need a different custody contract, not an observation.

### Why this is the end of the route

The route works by observing a producer write inside a disposable copy. **A producer that writes
nothing cannot be observed writing.** Making it write requires either an inconsistent fixture
(which the reconcilers ignore) or a fabricated historical event (which would be inventing
evidence). Neither is lawful.

### What remains — 120 unresolved

| Blocker | Count | Blocked by |
|---|---:|---|
| Stale reviewed pins | 69 | Reviewer identity |
| Custody cases | 45 | Ownership decision |
| Stale delegation pins | 6 | Reviewer identity |

**75 of the 120 need a reviewer identity. 45 need an ownership decision.** There is no third
category left.

Evidence: `evidence/px1067-obs-route-exhausted-2026-11-06.json`.
