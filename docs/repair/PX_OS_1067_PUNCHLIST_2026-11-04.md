# Repair punchlist - 2026-11-04

> ## START HERE — pass 6 preparation complete (2026-11-05)
>
> **15 exact pin diffs, 53 fresh-review packages, 55 current custody cases, shared delegation
> owner/callers, index admission draft and graph acceptance draft are ready.** Verified 295
> files. No approvals or pin updates. The retained pass-5 baseline remains **131 unresolved /
> 315 findings / gate false**; no fresh census. The old 53-case custody list is corrected to
> **55**, and the previously Not started preparation tasks are now complete.
>
> Start: `evidence/px1067-pass6-review-packages/REVIEW_GUIDE.md`.
> Details/current readiness: the Pass 6 section at the end of this file.


> Latest continuation (2026-11-05): **16 source repairs completed and logged**, plus fresh
> cleanup dry/apply and inventory observations. Final utility/corpus suite: **98 passed**; prior inventory/confinement suite: **100 passed**.
> Required native section retains the same 3 failure nodes (ownership + 2 stale generated
> index checks); archive failure absent. No approval pins or generated projections refreshed.
> Read the final continuation/observation cards below; current review packet:
> `evidence/px1067-current-review-inputs-2026-11-05.json`.


## Continuation - 2026-11-05: preserve checkpoint persistence units

- [x] Reproduce the two existing ledger-copy failures and six new negative/chain cases (eight failures before repair).
- [x] Preserve a validated delta-dependent head, its exact referenced files, and their ancestor directories. Use the canonical ledger reference enumerator for both legacy projections and chained deltas; keep unreferenced deltas excluded.
- [x] Reject malformed/non-object heads and missing, escaping or unrelated-custody references before destination creation. No global source boundary or custody allowlist change.
- [x] Verify **28 focused tests pass**, including both previously failing copy assertions, delta lifecycle, utility publication and repository scope. Proof: `evidence/px1067-copy-deltas-focused-final.json/.log`.
- [x] Finish combined testing-governance verification for the final source state, including utility publication changes. Actual result: {"passed": false, "execution_valid": false, "failure_nodes": ["tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}. Owned process tree closed; no waiver.

The utility publication batch immediately below has completed its implementation and causal tests; this gate also covers those changes. Its broad-run copy failures are now repaired, not waived. No authoritative ledger reconstruction, inventory refresh, fingerprint update, generated reconciliation or census was performed. Checkpoint/admission: ...036590 / ...036591.

## Continuation - 2026-11-05: secure report publication

- [x] Reproduce data loss: a pre-existing PID-named staging file was overwritten and consumed by JSON publication.
- [x] Delegate publication to the existing `runtime.secure_publish.atomic_write_bytes` owner, already registered under `policies/artifact-preservation.json`. Keep destination confinement, JSON encoding and payload bounds; remove duplicate staging and hard-delete code from `runtime/confined_output.py`.
- [x] Verify **64 focused tests pass**, including confinement, cleanup, secure publication and operating-system publication tests. Proof: `evidence/px1067-secure-report-focused-green.json/.log`.
- [x] Complete required testing-governance verification for this source change, retaining actual result and owned process closure: {"passed": false, "execution_valid": false, "failure_nodes": ["tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}.

No custody allowlist entry, owner assignment, fingerprint update or source exclusion was added. The previous blanket statement that every remaining issue required an owner act was too broad: producer repairs can delegate to an already registered owner. The six decision-level blockers remain open; one of the three direct hard-delete implementations has now been removed through that existing owner. No new full census or numerical classification improvement claimed.

Checkpoint/admission: ...036582 / ...036583. Updated code/source hashes and final gate results will be recorded in `evidence/px1067-secure-report-completion-2026-11-05.json`.

## Continuation - 2026-11-05: local helper proof boundaries

- [x] Reproduce four proof errors: nested, conditional, async and generator helpers were accepted as string-returning sources despite the recognizer's module-level function contract.
- [x] Restrict this proof to a directly module-defined synchronous function without yields; retain the existing rebinding, decorator and annotation checks. This tightens the proof, adds no allowlist entry and refreshes no approval.
- [x] Verify **112 focused tests pass**, including all four negative fixtures, existing string receiver cases, repair-tooling census scope, reviewed-owner drift and stream discovery. Proof: `evidence/px1067-helper-scope-focused-green.json/.log`.
- [x] Complete the required testing-governance gate, retaining actual outcome and owned process closure: {"passed": false, "execution_valid": false, "failure_nodes": ["tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}. No census delta or green gate inferred.
- [ ] Complete the six owner-dependent items below after the required decisions/review artifacts exist. Independent reviewer-agent authorization has been requested; no reviewer spawned or approval invented.

Admission/checkpoint: ...036579 / ...036578. An initial test command named a nonexistent test file; that no-test invocation is retained separately as `px1067-helper-scope-repaired.json/.log`, not counted as passing verification.

> ## CURRENT STATE (measured 2026-11-05, pass 7)
>
> **HEAD `33edd1ec`. Working tree intentionally dirty — do not reset, clean, stage or commit.**
>
> | Metric | Value |
> |---|---:|
> | Effect records | 1,582 |
> | Producer paths | 365 |
> | Mutating producers | 359 |
> | Resolved | 231 |
> | **Unresolved** | **128** |
> | **Gate findings** | **322** |
> | **Gate valid** | **false** |
>
> Tests: **226 passed, 1 failed** — the failure is
> `tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`,
> which must stay red until the gate is genuinely valid.
>
> **Read the resolved count carefully.** It fell 240 → 231 at pass 6 because ten producers left
> the population when a `str.replace` false positive was fixed. They cannot be "resolved" if
> they are not producers. Unresolved is the number that matters, and it fell 131 → 128.
>
> **The engineering boundary is now measured, not asserted.** 22 `replace` sites remain in
> unresolved producers; every one is on an unproven receiver, and proving them would require
> receiver-type inference, which the campaign forbids. See the pass-7 card.
>
> ### Completed (verified)
>
> | # | Work | Evidence |
> |---|---|---|
> | 1 | Repair-tooling census exclusion (explicit path list, not a prefix) | `px1067-resume-completion` |
> | 2 | Receiver-aware `replace` proof (`_text(...)`, `isoformat`, comprehensions, assigned-from-`-> str`) | `px1067-pass5-completion` |
> | 3 | Three qualified producers restored to the reconciled table | `px1067-pass3-completion` |
> | 4 | AST node budget raised 2,150,000 → 2,300,000 (index builder was crashing) | `px1067-pass3-completion` |
> | 5 | `release_boundary.py` reason corrected to `declared_output_target` | `px1067-blocker-plan` |
> | 6 | Three never-audited producers audited and classified | `px1067-pass4-never-audited` |
> | 7 | 44 predicate-rejected producers analysed by destination shape | `px1067-pass5-predicate-rejected` |
> | 8 | 103 inert fingerprints dispositioned; 4 proven line-ending-only | `px1067-pass3-inert-disposition` |
> | 9 | Blocker dependency graph established (publication is downstream, not independent) | `px1067-pass3-blocker-graph` |
> | 10 | Archive auditor: 4 defects (byte preflight, member safety, count ceiling, EOF diagnostics) | `px1067-archive-repairs-completion` |
> | 11 | `benchmark_model_routes.py`: input/policy collision guard incl. hardlinks | `px1067-benchmark-inputs-focused-final` |
> | 12 | `fromisoformat` argument provenance — 10 false-positive producers removed | `px1067-pass6-completion` |
> | 13 | `bytes.decode()` and f-string provenance — 15 false-positive effect sites removed | `px1067-pass7-completion` |
> | 14 | Review packages reconciled: 127 current, 4 superseded, 2 rebuilt; freshness test added | `px1067-pass8-completion` |
>
> ### Remaining — all require owner authority
>
> | # | Blocker | Count | Status |
> |---|---|---:|---|
> | 1 | Stale delegation pins | 6 | Pending approval |
> | 2 | Stale reviewed pins | 68 | Prepared — 15 reachable, 53 need fresh review |
> | 3 | Stale output-root grants | 2 | Prepared — activation pending |
> | 4 | No-valid-custody producers | 53 | Investigated — needs the D2 custody decision |
> | 5 | Test-group index | 1 | Prepared — admission pending |
> | 6 | Inert fingerprints | 103 | Prepared — 4 provable, 99 need artifacts |
> | 7 | Graph route acceptance | 1 | Pending approval |
>
> **Do not re-pin a hash, publish a registry, regenerate a generated projection, or add a
> producer to a custody allowlist to move a number.** Every remaining item is blocked on a
> reviewer or a decision, not on engineering.
>
> **Two claims in earlier cards are superseded and must not be repeated:**
> 1. "312 findings are stale published-registry" — wrong. They are five distinct causes, and 86
>    of the named producers are currently *resolved*.
> 2. "`cleanup_python_caches.py` has no grant row" — wrong. It has a row, and the row is stale.
>
> Canonical census entry point: `from runtime.producer_census import census; census(Path('.').resolve())`.
> There is no `run_census` and no `classify_producer`.

- [x] Restore exact reviewed caller/owner enforcement: 44 focused tests pass, including all four formerly failing delegation cases. Evidence: evidence/px1067-punchlist-delegation.json/.log.
- [x] Re-audit importer sandbox observation: retained successful run matches current source; receipt and closure present.
- [x] Integration disposition sandbox observation: retained successful run matches current source; both outputs observed, receipt and closure present. These were already complete; no redundant runs. Evidence: evidence/px1067-punchlist-confined-completed.json.
- [x] Repair cache cleanup: explicit project boundary replaces installed-tool directory; both move endpoints checked. Six original failures fixed; 18 selected tests pass, including new source/target escape refusal tests. Evidence: evidence/px1067-punchlist-cache-regression.json/.log. The changed cleanup source invalidates its old grant/observation; no fingerprint refreshed.
- [x] Fix relative dependency capture under non-identifier directory names, without dropping sibling dependencies or accepting changed inputs. All 21 verification-input tests pass, including two new counterexamples.
- [x] Relocate 37 executable diagnostic scripts from evidence to `.engineering-bootstrap/repair-tools/scripts/`, byte-for-byte. Original paths, retained paths and hashes: `evidence/px1067-punchlist-tool-relocation.json`. No release policy relaxation. Historical references use that mapping; retained diagnostics need their output paths reviewed before reuse.
- [x] Verify final cache/confinement/dependency regression set: 38 tests pass, including relative source resolution when cwd differs from the selected project. Evidence: `evidence/px1067-punchlist-boundary-final.json/.log`.
- [x] Recheck five affected failures: all three release fixture tests pass. Two group tests now stop on stale generated index/parser identity; repair-phase reconciliation is prohibited. This follow-up remains open, not waived.
- [x] Run affected testing-governance section gate once after repairs; process tree closed. Actual result: {"passed": false, "execution_valid": false, "failure_nodes": ["tests/test_clean_source_export.py::test_current_source_archive_is_bounded_and_excludes_local_custody", "tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}.
- [x] Save results and updated handoff; close admitted session. Closure receipt: evidence/px1067-punchlist-closure.json.

No full census, approval pin refresh, generated registry refresh, or release work during intake.

Relocation preserves executable diagnostics as executable files. The bootstrap tree participates in source scanning, so a future census must attribute those relocated tools separately; no exclusion or custody exemption was added to hide them. Passing release-fixture checks does not mean these tools gained approved runtime custody.

## Remaining, not completed

> **Status as of pass 5 (2026-11-05).** All four items below are still open. The reasons have
> been measured precisely; see the CURRENT STATE table at the top of this file for the
> authoritative figures and the pass-3/4/5 cards for the exact cause of each.

- [ ] Reconcile generated test-group index/parser identity in the campaign-authorized reconciliation stage. No regeneration during open intake. **Measured cause:** the index pins `runtime/verification_inputs.py` at `c9b77be4…`; current bytes are `5d1211b6…` (this campaign's dependency-capture repair). **The AST budget defect that made regeneration impossible is fixed** (2,150,000 → 2,300,000); only the admission-gated parser staleness remains.
- [ ] Resolve actual effect-surface custody, owner decisions and independently reviewed source fingerprints; stale published registry remains blocked. **Measured cause:** 131 unresolved producers across seven root causes; publication is structurally blocked because `publish_registry` refuses while any producer is unclassified.
- [ ] Review the repaired graph publication route for acceptance; routing proof is not independent approval. **Unchanged:** routing proof exists, reviewed-authority registration is an owner act.
- [ ] Obtain fresh observed cleanup behavior and canonical grant review after its source change; do not mechanically update a hash. **Measured cause:** the grant row is stale (pinned `fabaa7fd…`, current `b03ff51d…`). Implementation re-verified as confined and non-destructive; a reviewed grant update is prepared but **not applied**. A second grant (`scripts/inventory/rehash_inventory_partitions.py`) is stale for the same reason.

Exact gate result, source and log hashes, failed attempts and prior failure nodes absent in this run: `evidence/px1067-punchlist-completion.json`.

## Archive follow-up

- [x] Reproduce the extra current-source archive failure independently with source and documentation unchanged during capture: **1 passed in 15.78s**, process tree closed. Evidence: `evidence/px1067-export-followup-current-archive.json/.log`.
- [ ] Establish why archive capture failed inside the governed section before claiming this section node resolved. No source change or detector waiver was made; the focused pass does not replace the failed section receipt.

Final section result remains four failure nodes: two stale generated group-index checks, effect-surface ownership, and the archive check that passes focused reproduction. Twelve previous failure nodes are absent in the new section run. No additional native gate was run solely to chase a green result while custody and generated-index causes remain open.

## Additional completed repair: repeat-safe cache quarantine

- [x] Preserve custom quarantine and its existing recovery receipts across subsequent cleanup runs.
- [x] Move nested cache trees exactly once by selecting the outermost cache directory.
- [x] Refuse a quarantine destination inside a selected cache before creating destinations or moving files.
- [x] Reproduce all three failures before the fix, then verify **22 relevant tests pass** (cache, confinement, CLI hygiene); diff whitespace check passes.

Changed `scripts/cleanup_python_caches.py` and `tests/test_cache_quarantine.py` only.
Before/after logs, process closure proofs and exact source hashes:
`evidence/px1067-cache-repeat-completion.json` and `px1067-cache-repeat-{reproduced,repaired}.json/.log`.
This is a focused utility repair, with no control-plane change or additional broad gate.
The prior native section receipt predates this repair and is not current acceptance.
No grant repin, custody approval, census, staging or release work. Existing blocked items remain open.
Admission/checkpoint: ...036563 / ...036562; session closure: `evidence/px1067-cache-repeat-closure.json`.

## Additional completed repair: selected-project CLI report publication

- [x] Resolve relative `--output` below `--root`, rather than this tool's installation directory.
- [x] Accept absolute report paths inside the selected project.
- [x] Refuse escaping report destinations before `--apply` can move caches; no report or quarantine destination is created on refusal.
- [x] Reproduce three regression failures before the fix; **25 relevant tests pass** after it. Diff whitespace check passes.

Changed `scripts/cleanup_python_caches.py` and `tests/test_cache_quarantine.py`.
Proofs, retained failed run, passing run, process closure and exact source hashes:
`evidence/px1067-cache-report-completion.json` and `px1067-cache-report-{reproduced,repaired}.json/.log`.
Focused utility repair; no control-plane change or new broad gate. Earlier section receipts
predate this change and are not current acceptance. No grant/fingerprint refresh or new custody
approval. Existing blockers remain open. Checkpoint/admission: ...036566 / ...036567.
Session closure: `evidence/px1067-cache-report-closure.json`. Mint fresh admission for further work.

## Additional completed repair: project-relative quarantine paths

- [x] Resolve relative `--quarantine-root` against the selected `--root`, not the process working directory.
- [x] Verify relocated bytes land in that project and no same-named destination is created beside the project.
- [x] Keep `../escape` refused before any cache move or destination creation.
- [x] Reproduce the cwd-dependent failure before the fix (1 failed, 1 passed), then verify **27 relevant tests pass**. Diff whitespace check passes.

Changed `scripts/cleanup_python_caches.py` and `tests/test_cache_quarantine.py` only.
Exact source hashes and retained before/after process proofs:
`evidence/px1067-quarantine-path-completion.json` and `px1067-quarantine-path-{reproduced,repaired}.json/.log`.
No control-plane change or new broad gate. Previous section receipts predate this utility repair;
no current section acceptance, grant refresh, custody approval, census or release claim.
Checkpoint/admission: ...036570 / ...036571. Closure: `evidence/px1067-quarantine-path-closure.json`.
Existing blocked items above remain open. Mint fresh admission before further work.

## Additional completed repair: Windows cache-directory casing

- [x] Recognize case variants of known cache directory names on Windows, consistent with the platform's normal path comparison.
- [x] Retain case-sensitive directory matching on other platforms.
- [x] Verify non-bytecode metadata inside an uppercase cache directory is recovered in quarantine with exact bytes.
- [x] Reproduce the regression before repair; **28 relevant tests pass** afterward. Diff whitespace check passes.

Changed `scripts/cleanup_python_caches.py` and `tests/test_cache_quarantine.py`.
Source hashes and retained failure/pass/process-closure evidence: `evidence/px1067-cache-case-completion.json`
and `px1067-cache-case-{reproduced,repaired}.json/.log`.
Focused utility repair, no control-plane change or new broad gate. Prior section receipts predate this
change; existing custody/reconciliation blockers remain open. No grants, fingerprints or approvals refreshed.
Checkpoint/admission: ...036574 / ...036575. Closure: `evidence/px1067-cache-case-closure.json`.
Mint a fresh admission before further effects. Latest implementation details are these appended cards.

## Resume execution: census scope, receiver-aware replace, delta attribution

Owner direction 2026-11-05: the dedicated PX-OS-1067 repair tooling is campaign
infrastructure, not product runtime source. Option A authorized a narrowly scoped
census exclusion; Option C was conditional and required evidence first.

- [x] **Option A — repair-tooling census exclusion.** `runtime/effect_surface.py` now
  excludes an explicit path list (`REPAIR_TOOLING_PATHS`): the 37 relocated diagnostics
  plus `.engineering-bootstrap/census-attribution/gate.py`. It is **not** a directory
  prefix, so an unrelated mutating file in the same tree is still discovered. Provenance:
  `evidence/px1067-punchlist-tool-relocation.json` (37 byte-identical files).
- [x] **Option C — `runtime/helper_mediated_custody.py` is a read-only analysis module.**
  Its single effect record was a false positive: `_text(node).replace("\\", "/")` at
  line 401, where `_text` is annotated `-> str`. The module contains no write, open-for-write,
  replace, unlink, mkdir or dump call. Corrected the classification with a receiver-aware
  proof; **not** added to `NATIVE_CONTROL_CUSTODY_OWNERS`, because it performs no durable
  write and native control custody is not the correct category.
- [x] **Delta attribution.** The 24 added producer paths and the 30 newly unresolved paths
  were different populations: 23 of the 24 added producers were mutating (22 repair-tooling
  files plus the helper module), and the 30 newly unresolved were those 23 **plus 7 product
  producers that lost a resolution they held in s8**. The 7 were not new producers.
- [x] **`delegated_publication` 21 → 11 explained.** `runtime/guarded_registry_projection.py`
  was hardened (prefix matching replaced by exact resolved custody roots). Every reviewed
  delegation pins that owner's bytes, so one owner change invalidated all six delegations at
  once. The callers did not change and still route every write through the owner. This is a
  correct invalidation, not a regression; no pin was rewritten.
- [x] **`cleanup_python_caches.py` grant confirmed stale.** The owner's original brief was
  right and my earlier correction was wrong: the registry does hold a grant row for this
  producer, and its pinned `source_sha256` no longer matches the current bytes. The producer
  is correctly unresolved. No hash was modified.

### Census after these changes

| Metric | s8 | Resume (before) | Final |
|---|---:|---:|---:|
| Producer paths | 377 | 401 | **377** |
| Mutating producers | 373 | 396 | **373** |
| Resolved | 248 | 241 | **241** |
| Unresolved | 125 | 155 | **132** |
| Effect records | 1684 | 1726 | 1684 |
| Gate findings | 319 | 341 | **316** |
| Gate valid | false | false | **false** |

The producer population is restored exactly to s8. The unresolved set is 132 rather than
125 because 7 product producers lost their resolution to the owner hardening and the stale
grant; they are listed individually in `evidence/px1067-resume-completion-2026-11-05.json`.

### New regression tests

- `tests/test_repair_tooling_census_scope.py` — 44 tests: repair tooling excluded, product
  producers included, unrelated bootstrap files still discovered, no prefix widening,
  boundary classification unchanged.
- `tests/test_string_replace_receiver_proof.py` — 10 tests: `-> str` local function proven;
  unannotated, decorated, multiply defined, rebound, imported and `datetime.replace` all
  rejected; a real write still discovered.
- `tests/test_reviewed_delegation_owner_drift.py` — 6 tests: owner drift invalidates every
  delegation, callers still route through the owner, pins never rewritten.
- `tests/test_output_root_grant_integrity.py` — 6 tests: stale grant fails closed, matching
  grant resolves, registry never rewritten.

### Still open — requires owner authority

- [ ] **Re-pin or re-review the 7 lost resolutions.** Six are reviewed delegations whose
  owner was hardened; one is a stale output-root grant. Re-pinning requires a reviewed
  fingerprint, which this campaign may not manufacture. Exact identities and hashes are in
  the completion evidence.
- [ ] Generated test-group index/parser identity — reconciliation stage only.
- [ ] Effect-surface custody and owner decisions for the remaining unresolved producers.
- [ ] Independent re-review for the 103 inert source fingerprints.
- [ ] Review/accept the repaired graph publication route.

No approval, fingerprint re-pin, registry publication, staging, commit or push was performed.
The gate remains invalid and is reported as such.

## Pass 2: gate-finding classification, delegation review, shared-cause analysis

Owner direction 2026-11-05: continue engineering work; do not treat 272 passing tests as
certification closure.

### Priority 1 — the 316 findings, classified exactly

The prior claim ("312 stale published-registry, 4 pre-existing non-producer") was
**imprecise**. The 312 producer findings are five distinct causes, and 86 of the named
producers are currently **resolved** — those are stale published entries, not unresolved
custody.

| Cause | Findings | Distinct producers | Unresolved | Resolved |
|---|---:|---:|---:|---:|
| `no current source-backed custody classification` | 123 | 123 | 123 | 0 |
| `source custody evidence is missing or stale` | 104 | 104 | 9 | 95 |
| `published classification differs from current source authority` | 38 | 38 | 0 | 38 |
| `stale producer entry` | 29 | 29 | 0 | 29 |
| `unclassified mutating producer` | 16 | 16 | 16 | 0 |
| `declared effect denominator differs from discovery` | 2 | 2 | 0 | 2 |
| **producer subtotal** | **312** | **218** | **132** | **86** |
| non-producer findings | 4 | — | — | — |

The union of producer findings covers all 132 unresolved producers plus 86 resolved ones
with stale published entries. Verified: no unresolved producer is unnamed.

**Publication is not authorized and is structurally blocked.** `publish_registry` raises
while any discovered producer is unclassified; with 132 unresolved it cannot succeed, and
forcing it would publish a projection that hides them. The 4 non-producer findings are
three hard-delete surfaces plus one stale effect-surface ownership registry.

### Priority 2 — the seven invalidated producers

**Six reviewed delegations.** All six pin owner hash `98e24c36…`, which matches neither
HEAD nor the working tree. Four other producers pin the current `7320e6e7…` and resolve.
All ten callers are byte-exact, have **zero direct write calls**, and route every write
through `publish_guarded_registry_projection`; the six stale-pin producers' reviewed
`call_locations` still match the source exactly.

The hardened owner was verified directly: `_canonical_scopes` refuses `../outside` and
`/etc`, and a sibling `registry-evil` does not satisfy `registry`. **This is a pin-table
defect, not a custody defect.** Re-pinning needs a reviewed fingerprint, which this
campaign may not manufacture.

**`scripts/cleanup_python_caches.py`.** Its grant row is stale (pinned `fabaa7fd…`, current
`b03ff51d…`). The implementation was re-verified: writes only below the selected project,
confined source and target, atomic receipt publication, no hard delete. A reviewed grant
update is prepared in the evidence; **no re-pin was performed**.

### Priority 3 — the 132 unresolved, by shared cause

The remaining 126 are **not one defect**:

- `os.replace` (61 sites) is atomic publication of a prepared temp, but only **3** producers
  are pure scaffolding — not a large shared win.
- `stream.write` (43 sites) is a bare `stream` name — genuinely ambiguous, correctly kept.
- `replace` (38 sites) is mostly string work, but the receivers are **unproven parameters**;
  admitting them would be type inference, which the campaign forbids.

No shared recognizer fix resolves a large share without weakening the proof. This is
recorded rather than papered over.

### Priority 4 — other items

- **Generated test-group index**: stale on parser identity — pins
  `runtime/verification_inputs.py` at `c9b77be4…`, current bytes `5d1211b6…` (this
  campaign's dependency-capture repair). Regeneration needs a governed admission and is
  prohibited during open intake.
- **103 inert fingerprints**: external originals or independent re-review. No lawful
  engineering action.
- **Graph publication route**: routing proof exists; reviewed-authority registration is an
  owner act.
- **Three hard-delete findings**: all are `unlink` of a self-created temp file after
  `os.replace`. The detector is a path allowlist, not a behavioral proof. Adding them to
  `RECOVERABLE_RECLAMATION_OWNERS` is a reviewed custody decision, not a mechanical edit,
  so it was **not** done.

### Change made this pass

`runtime/effect_surface.py`: `isoformat` keywords are admitted **only** when the receiver is
a proven stdlib datetime/date/time constructor. An unproven receiver with keywords still
refutes the proof, preserving the pre-existing contract
(`test_isoformat_with_keywords_is_not_admitted`). Five regression tests added, including the
unproven-receiver negative case.

**Census effect: none on this tree** — 1673 effects / 377 producers / 373 mutating /
241 resolved / 132 unresolved / 316 findings / gate invalid, unchanged. The change is a
correctness fix for a shape this repository does not currently contain, and it is reported
as such rather than as a count improvement.

### Verification

41 passed, 1 failed — the failure is
`tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`,
the gate test that must stay red.

### Remaining blockers — all owner-level

1. Reviewed fingerprints for the 6 stale delegation pins and the 1 stale grant.
2. Publication authorization (blocked until unresolved reaches zero).
3. Test-group index regeneration in the reconciliation stage.
4. 103 inert fingerprints: external artifacts or independent re-review.
5. Graph publication route acceptance.
6. Custody decision for the 3 self-created-temp hard-delete surfaces.

Evidence: `evidence/px1067-pass2-gate-findings-2026-11-05.json`,
`evidence/px1067-pass2-delegation-review-2026-11-05.json`,
`evidence/px1067-pass2-completion-2026-11-05.json`,
`evidence/px1067-pass2-census-2026-11-05.json`.

## Continuation - 2026-11-05: utility publication and canonical delta target

- [x] Replace both utility staging implementations with the existing secure publisher; preserve unrelated temporary files on success and failure. Four failures reproduced before repair.
- [x] Fix ledger repair's duplicated `registry/registry/` target, proved with a canonical project-relative head reference. Refuse targets outside the canonical checkpoint directory; preserve hash-mismatch refusal.
- [x] Verify 51 final focused tests pass. A broader run retained 61 passes and two `copy_clean_product` delta-persistence failures; those are the next concrete repair, not waived.
- [x] Confirm all three originally listed direct hard-delete implementations have now been removed by delegation to the existing registered publisher. No new owner/allowlist entry.

No authoritative inventories were rehashed and no actual ledger data was rebuilt; all execution
used disposable fixtures. Proofs and source hashes: `evidence/px1067-utility-publish-completion-2026-11-05.json`.
The inventory producer's grant is now stale after its source change; it was not repinned. Latest
review packet: `.tmp/px1067-utility-publish/review-inputs.json` (eight source inputs, not approvals).
The earlier `focused-green` filename contains the broader failing result; `causal-final` is the
successful final run. A fresh native gate is required after the upcoming copy-boundary fix and
will cover this batch too. No current section, census or classification-count acceptance claimed.
Checkpoint/admission ...036586 / ...036587. Closure: `evidence/px1067-utility-publish-closure.json`.

## Current follow-through after the 2026-11-05 repair batches

- [x] Tighten four nonordinary string-helper proof cases: 112 focused tests pass.
- [x] Fix shared report publication data loss using the existing secure publisher: 64 focused tests pass.
- [x] Fix both utility staging implementations and the canonical ledger delta target: 51 focused tests pass.
- [x] Fix checkpoint-copy dependency preservation and reject invalid references: 28 focused tests pass, including the two original broader-run failures.
- [x] Remove all three originally listed direct hard-delete implementations through existing registered publication custody; no allowlist additions.
- [x] Complete combined governed verification; retain actual failures and source/process proofs.
- [ ] Review/accept current source fingerprints and two stale grants (cleanup and now the edited inventory producer). Latest prepared packet: `.tmp/px1067-utility-publish/review-inputs.json` (eight inputs, not approvals).
- [ ] Complete other resource ownership and independent re-review decisions, graph route acceptance, and reconciliation at the campaign-permitted stage. Do not force publication while producers are unclassified.

The old six-blocker list is historical: its direct-hard-delete item is now addressed by producer
repairs, not new owner assignments. No new census was run; the old 132/316 figures must not be
reported as measurements of the changed source. Review authorization is still pending the
user's answer; no reviewer was spawned. The initial copy patch retained deltas but omitted their
head; that failed intermediate result is retained as `px1067-copy-deltas-focused-green.json/.log`.
The corrected implementation passes `focused-final`. Combined native result and all final hashes:
`evidence/px1067-copy-deltas-completion-2026-11-05.json`.

## Completed utility metadata repair - 2026-11-05

- [x] Reject malformed/non-object ledger heads and invalid event-count types before rebuilding a delta. Four regressions reproduced (including Boolean count accepting publication); final focused suite: **53 passed**. Existing unrelated staging files remain intact. Head read/decode failures now return an error diagnostic. Nonnegative integer counts retain their existing behavior.
- [x] Retain failing and passing evidence and close both owned process trees. Report: `evidence/px1067-delta-metadata-completion-2026-11-05.json`.

This is a utility-only repair. No new census, native section gate, authoritative reconstruction,
review approval, fingerprint update or generated reconciliation was performed. The previous
native section receipt predates this change and is not acceptance of this source state.
The remaining review/ownership and reconciliation items above remain open.
Fresh admission is required after this bounded session closes; closure evidence is
`evidence/px1067-delta-metadata-closure.json`.

## Completed utility source repair - 2026-11-05

- [x] Reject non-object ledger source records and handle source read/decode errors before rebuilding a delta. Four regressions reproduced (array/null records previously published when hashes matched, invalid UTF-8 and denied reads crashed); final focused suite: **57 passed**. Existing unrelated staging files remain intact. Source read/decode failures now return an error diagnostic; unrelated staging remains intact.
- [x] Retain failing and passing evidence and close both owned process trees. Report: `evidence/px1067-delta-source-completion-2026-11-05.json`.

This is a utility-only repair. No new census, native section gate, authoritative reconstruction,
review approval, fingerprint update or generated reconciliation was performed. The previous
native section receipt predates this change and is not acceptance of this source state.
The remaining review/ownership and reconciliation items above remain open.
Fresh admission is required after this bounded session closes; closure evidence is
`evidence/px1067-delta-source-closure.json`.

## Inventory report preflight - 2026-11-05

- [x] Inventory CLI validates report confinement before changing partition summaries. Escaping report failure reproduced; valid report still publishes. 16 utility tests pass. Evidence: `evidence/px1067-inventory-output-completion-2026-11-05.json`.

Utility-only repair; prior native gate predates this change. No authoritative inventory, generated projection or review fingerprint refreshed. Continuing partition-input preflight in the same bounded session.

## Completed inventory batch preflight - 2026-11-05

- [x] Preflight the entire inventory partition batch before rewriting. Malformed JSON, non-object summary and invalid markdown in a later partition preserve all earlier files; three failures reproduced; final focused suite: **63 passed**. Existing unrelated staging files remain intact. Valid JSON/markdown updates are verified. Publication is atomic per file; an I/O failure during commit is not rolled back across the batch.
- [x] Retain failing and passing evidence and close both owned process trees. Report: `evidence/px1067-inventory-preflight-completion-2026-11-05.json`.

This is a utility-only repair. No new census, native section gate, authoritative reconstruction,
review approval, fingerprint update or generated reconciliation was performed. The previous
native section receipt predates this change and is not acceptance of this source state.
The remaining review/ownership and reconciliation items above remain open.
Fresh admission is required after this bounded session closes; closure evidence is
`evidence/px1067-inventory-preflight-closure.json`.

## Inventory merge aliases - 2026-11-05

- [x] Refuse input/output, input/summary, output/summary and hardlink aliases before opening outputs. Four failures reproduced; four alias regressions pass, preserving every original byte. Evidence: `evidence/px1067-merge-aliases-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory merge publication - 2026-11-05

- [x] Failed duplicate-ID or malformed-input merges preserve the previous output and summary. Stream through the existing secure publisher, close input iterators on failure, and publish the summary atomically per file. Two failures reproduced; 64 focused corpus, publication and utility tests pass. Output and summary are not a multi-file transaction. Evidence: `evidence/px1067-merge-publication-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory merge ordering - 2026-11-05

- [x] Reject unsorted partition records, non-object records, missing ordering keys and non-string IDs with file/line diagnostics before publication. Four failures reproduced; 68 focused tests pass. Streaming merge remains bounded by input streams plus the existing duplicate-ID set. Evidence: `evidence/px1067-merge-ordering-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Completed inventory report alias repair - 2026-11-05

- [x] Reject report collisions with inventory input, JSON/markdown summaries and physical file aliases before rewriting any partition. Four failures reproduced; final focused suite: **72 passed**. Existing unrelated staging files remain intact. All original partition bytes remain intact on refusal; valid independent reports still publish.
- [x] Retain failing and passing evidence and close both owned process trees. Report: `evidence/px1067-inventory-alias-completion-2026-11-05.json`.

This is a utility-only repair. No new census, native section gate, authoritative reconstruction,
review approval, fingerprint update or generated reconciliation was performed. The previous
native section receipt predates this change and is not acceptance of this source state.
The remaining review/ownership and reconciliation items above remain open.
Fresh admission is required after this bounded session closes; closure evidence is
`evidence/px1067-inventory-alias-closure.json`.

## Confined path links - 2026-11-05

- [x] Reject original symlink/junction components before resolving confined destinations. Internal file, directory and dangling-link publication failures reproduced; all three now refuse without touching retained targets. 88 focused tests pass. This is preflight, not a pinned-handle guarantee for moves. Evidence: `evidence/px1067-confined-links-completion-2026-11-05.json`.

Runtime repair; required testing-governance gate pending after final source changes. No approval, census or generated refresh; no green native acceptance claimed.

## Confined path moves - 2026-11-05

- [x] Refuse occupied file/directory destinations and destinations below the source before creating parents. Use rename without shutil copy-and-delete fallback; controlled cross-device failure leaves all source bytes intact. Four failures reproduced; 106 focused tests pass. These are preflight checks, not concurrent-writer exclusion. An earlier no-test command named a nonexistent test file; its exit-4 proof is retained and not counted. Evidence: `evidence/px1067-confined-moves-completion-2026-11-05.json`.

Runtime repair; required testing-governance gate pending after final source changes. No approval, census or generated refresh; no green native acceptance claimed.

## Latest continuation handoff - eight repairs, 2026-11-05

- [x] Inventory report destination preflight: refuse escape before rewriting summaries (16 tests at completion).
- [x] Inventory batch preflight: validate all JSON/markdown and destinations before first rewrite (63 tests at completion).
- [x] Merge alias refusal: protect input/output/summary and hardlink aliases (four regressions).
- [x] Merge failure preservation: stream via unchanged existing secure publisher, close partition iterators on errors, preserve prior outputs for malformed JSON/duplicate IDs (64 tests at completion).
- [x] Merge ordering and record keys: refuse unsorted partitions and missing/non-string keys with file/line diagnostics (68 tests at completion).
- [x] Inventory report aliases: refuse collision with inventory JSONL and JSON/markdown summaries before any rewrite, including physical aliases (72 tests at completion).
- [x] Confined original paths: reject internal file/directory/dangling symlinks before resolution (88 tests at completion).
- [x] Quarantine moves: refuse occupied destinations and own-subtree moves before creating parents; fail on cross-device rename without copy-and-delete fallback (**106 focused tests pass**).
- [x] Required testing-governance run completed for final runtime source; actual status follows. No detector waiver or generated refresh.

{"passed": false, "execution_valid": false, "failure_nodes": ["tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}

Completion, current hashes, failed attempts and process-closure proofs:
`evidence/px1067-confined-paths-completion-2026-11-05.json`.
Earlier native receipts and review packets predate this final source. No fresh census or net
producer-resolution claim. All source and documentation remained unchanged during this gate
capture; only excluded repair-runner infrastructure was prepared while waiting.

Remaining work:
- [ ] Obtain independent source review/artifacts for stale delegations and cleanup/inventory grants; include current transitive helpers. No reviewer agent was spawned and no pins were refreshed.
- [ ] Complete durable-state ownership and graph-route decisions through the existing owner process; do not infer custody from writing or directory layout.
- [ ] Reconcile generated test-group/parser identities only at the authorized reconciliation stage, after repair intake is explicitly closed. Do not publish unclassified producers or run release/certification steps during intake.
- [ ] If extending concurrent-mutation guarantees, provide pinned/no-clobber move semantics and operating evidence; current path and destination checks are preflight, not race exclusion. Atomic summary/output publication is per file, not a batch rollback.

Fresh native admission required for further effects. Latest session:
`.tmp/px1067-confined-paths/session.json`; closure:
`evidence/px1067-confined-paths-closure.json`. Preserve inherited dirty changes and all failed
proofs. No staging, commit, reset, cleanup or push was performed in this continuation.

## Current cleanup observation - 2026-11-05

- [x] Fresh cleanup dry-run and apply observations completed for current source. Dry-run preserves fixture caches; apply relocates both fixture files and verifies their recovery-receipt hashes. Report: `evidence/px1067-cleanup-current-observation-2026-11-05.json`.
- [ ] Independent review and canonical grant acceptance remain open. The observation is not an approval and no grant or source fingerprint was refreshed. Specific-run Python audit evidence, not a universal confinement proof; existing-ancestor mkdir attempts are explicitly retained.

## Current inventory observation - 2026-11-05

- [x] Fresh inventory rehash observation completed for current source: JSON and markdown summaries agree with the actual input hash, and the report records one updated partition. Report: `evidence/px1067-inventory-current-observation-2026-11-05.json`.
- [ ] Independent review and canonical grant acceptance remain open. The observation is not an approval and no grant or source fingerprint was refreshed. Specific-run Python audit evidence, not a universal confinement proof; existing-ancestor mkdir attempts are explicitly retained.

## Final observation follow-through - 2026-11-05

- [x] Complete fresh cleanup observations for both dry-run and apply, including exact recovery hashes for both fixture files.
- [x] Complete fresh inventory observation, checking input SHA, JSON summary, markdown summary and report agreement.
- [x] Retain all three successful owned workspaces/process receipts and the initial refused audit-harness attempt; no retained workspace deleted.
- [x] Prepare current review inputs with source and transitive-helper hashes, plus pointers to the new observations. Snapshot: `evidence/px1067-current-review-inputs-2026-11-05.json`. This records review inputs; it changes no authority or approved fingerprint.
- [ ] Independent review and canonical grant acceptance remain open. Use the new packet; the earlier `.tmp/px1067-utility-publish/review-inputs.json` predates later source repairs.

The original combined cleanup item (fresh behavior plus grant review) is partially completed:
fresh behavior is now recorded for the current bytes, but review/acceptance is still pending.
The observations cover specific fixtures through Python audit events and SHA snapshots; they
are not an OS sandbox or a universal confinement proof. Existing-ancestor mkdir attempts by
the secure publisher are recorded separately, not hidden. The first dry-run harness refused
those no-op attempts and is retained as failed evidence; the correction did not alter product code.

Next actions remain the independent source reviews, durable-state/graph ownership decisions,
then generated reconciliation at the campaign-permitted stage. Do not re-pin approvals or
publish while custody remains unresolved. No new full census or claim of resolved producer
counts; no release/certification, staging, commit or push. All product source is unchanged
since the final native gate recorded in `evidence/px1067-confined-paths-completion-2026-11-05.json`.

Latest bounded observation session: `.tmp/px1067-current-observations/session.json`.
Closure: `evidence/px1067-current-observations-closure.json`. Fresh admission for further work.

## Inventory safeguards paths - 2026-11-05

- [x] Reject missing/file parts roots and directory reports or reports below a file parent before rewriting any partition. Four failures reproduced; 28 utility tests pass. Existing summaries remain unchanged on every refusal. Evidence: `evidence/px1067-inventory-guards-paths-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory safeguards streaming - 2026-11-05

- [x] Hash inventory files in fixed-size chunks instead of loading the complete corpus partition into memory. Empty and multi-chunk fixtures reproduce unbounded reads before repair and verify exact SHA256 afterward; 34 utility/corpus tests pass. Evidence: `evidence/px1067-inventory-guards-streaming-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory safeguards links - 2026-11-05

- [x] Reject linked inventory inputs, JSON/markdown summaries and linked parts roots before opening their contents. Four pre-read failures reproduced; 100 focused utility, corpus, merge, confinement and secure-publication tests pass. Original link components checked before resolution; no custody approval added. Evidence: `evidence/px1067-inventory-guards-links-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory guard follow-through - 2026-11-05

- [x] Invalid parts roots and invalid report/directory parent shapes refuse before any rewrite (4 failures reproduced, 28 utility tests pass).
- [x] Inventory SHA256 uses fixed-size reads instead of loading a whole partition (2 failures reproduced, 34 utility/corpus tests pass).
- [x] Refuse linked inventory/summary/markdown inputs and parts roots before opening content (4 failures reproduced, **100 focused tests pass**).
- [x] Refresh the disposable inventory observation once after all three changes; source hash, input/output digest agreement, code-copy immutability and owned process closure verified.

Completion: `evidence/px1067-inventory-guards-completion-2026-11-05.json`.
Current review input snapshot: `evidence/px1067-inventory-guards-review-inputs-2026-11-05.json`.
Earlier inventory observation and review packet predate these guards. No grant, authority or
reviewed fingerprint was refreshed. Native section receipt predates these utility-only changes;
no green section acceptance, full census or numerical producer-resolution claim. Independent
review, owner decisions and generated reconciliation remain open. Final closure:
`evidence/px1067-inventory-guards-closure.json`. Fresh admission for further repairs.

## Inventory merge destinations - 2026-11-05

- [x] Preflight both merge destinations before replacing output: refuse directory summaries, file parents, symlinks, hardlinks and parent/child destination collisions. Five failures reproduced; 87 focused tests pass. Publication remains per-file; this does not make output and summary a transaction. Evidence: `evidence/px1067-merge-preflight-destinations-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory builder repeat - 2026-11-05

- [x] Exclude only this invocation's four explicit output artifacts from its corpus input scan, preserving repeat determinism when output is inside a source root. Default/custom cases failed before repair; six builder/corpus tests pass. An ordinary file with an unused default-summary name remains indexed. No canonical producer-census exclusions changed. Evidence: `evidence/px1067-inventory-builder-repeat-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory builder collisions - 2026-11-05

- [x] Preflight four builder output paths before scanning or writing: reject colliding inventory/error/summary destinations, links, non-files, invalid parent shapes and parent/child conflicts. Five destructive collision cases reproduced; 11 builder/corpus tests pass. Every original byte is preserved on refusal. Evidence: `evidence/px1067-inventory-builder-collisions-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Inventory builder publication - 2026-11-05

- [x] Publish inventory/error JSONL through the existing secure stream publisher and JSON/markdown summaries through its byte publisher. Controlled partial-write failure preserves the prior inventory and custom sidecar parents are created. Two failures reproduced; 96 focused tests pass. UTF-8/LF outputs are deterministic; atomic per file, not a four-file transaction. Evidence: `evidence/px1067-inventory-builder-publication-completion-2026-11-05.json`.

Utility-only repair; no authoritative corpus, census, approval or generated refresh. Prior native gate predates this source.

## Latest implementation continuation - seven more repairs, 2026-11-05

- [x] Rehash invalid path preflight: refuse missing/file parts roots, directory reports and file parents before any rewrite (4 failing cases reproduced).
- [x] Rehash bounded hashing: fixed-size SHA256 reads preserve exact empty/multi-chunk digests (2 failing cases reproduced).
- [x] Rehash original-input link refusal: refuse linked inventory, JSON/markdown summaries and linked parts roots before opening their contents (4 failing cases reproduced).
- [x] Merge destination preflight: invalid summary destinations/links/parent-child conflicts do not replace a previous merged output (5 failing cases reproduced; 87 focused tests at completion).
- [x] Builder repeat determinism: exclude only the four explicitly selected generated files from the corpus scan; preserve ordinary similarly named inputs (2 failing cases reproduced).
- [x] Builder output preflight: four output artifacts must be distinct, physical files with valid parents; refuse collisions before scanning/writing (5 failing cases reproduced).
- [x] Builder atomic per-file publication: existing secure publisher preserves previous inventory on a controlled partial-write failure and creates custom sidecar parent directories (2 failing cases reproduced).
- [x] Final focused utility/corpus/merge/publication suite: **96 passed**. Prior rehash/confinement suite: **100 passed** (different coverage; not added together).
- [x] Refresh final-code rehash observation once after its three source changes; independent acceptance remains open.

Final report/current source hashes/process proofs:
`evidence/px1067-inventory-builder-completion-2026-11-05.json`.
Builder failed/passing proofs: `px1067-inventory-builder-{repeat,collisions,publication}-{reproduced,repaired}.json/.log`.
Merge preflight proofs: `px1067-merge-preflight-{reproduced,focused-final}.json/.log`.
The erroneous initial merge logging path refused before writing and was corrected; no failed
test evidence was overwritten. These are utility changes, with no new control-plane edit;
the preceding native testing-governance receipt predates these utilities and remains a
historical three-failure result, not acceptance of this final source state.

No new census, producer-resolution count, reviewed fingerprint, authority, generated index,
authoritative corpus or registry publication. Builder changes add no canonical-census exclusion
and reuse the unchanged existing secure publisher; no new owner or reclamation allowlist entry.
Sidecar publication uses explicit UTF-8/LF. Each file is atomic; a later file's I/O failure is
not a rollback of all four outputs. Move preflight still does not provide concurrent-writer
exclusion; stronger semantics require additional implementation and operating evidence.

Next work, in order:
1. Independent review/owner decisions: use `evidence/px1067-inventory-guards-review-inputs-2026-11-05.json` for the eight existing delegation/grant review inputs. Verify current bytes before review and include transitive dependencies. This is not approval. No reviewer agent was spawned without authorization.
2. Complete durable-state custodian and graph-route decisions through the existing owner process. Keep unclassified producers unresolved; do not infer an owner from its writes.
3. After the user explicitly closes repair intake and the campaign permits it, reconcile generated test-group/parser identities (including added test files), then collect current section receipts and follow the registered release order. No speculative reconciliation now.
4. If extending multi-file or concurrent-mutation guarantees, implement those contracts and operating evidence explicitly; current per-file atomicity and path preflight are documented limits.

Latest closed session: `.tmp/px1067-inventory-builder/session.json`.
Closure: `evidence/px1067-inventory-builder-closure.json`.
Previous closures: `px1067-inventory-guards-closure.json`, `px1067-merge-preflight-closure.json`.
Mint a fresh checkpoint/admission and guard every effect for further work. Preserve the dirty
tree and all failed attempts. No staging, commit, reset, cleanup or push in this continuation.

## Latest repair and resume point - 2026-11-05

- [x] Refuse an existing partition Markdown summary without its inventory digest marker, including an empty file, before rewriting any partition. This prevents a successful JSON refresh paired with an unchanged/misleading Markdown summary.
- [x] Reproduce both failures, including a malformed later partition that must leave earlier summaries intact; final focused suite: **98 passed**.
- [x] Refresh final-source inventory observation and retain its owned process/workspace; normal JSON/Markdown/report digest agreement verified.
- [x] Save exact source/log hashes, completion and closure evidence.

Completion: `evidence/px1067-markdown-digest-completion-2026-11-05.json`.
Latest review inputs: `evidence/px1067-markdown-digest-review-inputs-2026-11-05.json`.
Earlier inventory observations/review snapshots predate this source; use the latest snapshot,
recheck hashes and include transitive helpers. No grant, reviewed fingerprint or authority was
changed. No new census, native gate or generated reconciliation; preceding native receipt
remains historical, not acceptance of this final source state.

Resume from the ordered next-work list in the preceding implementation handoff: independent
source/grant review and owner decisions, followed by generated reconciliation only at the
campaign-authorized stage. Concurrency exclusion and multi-file transactions remain explicit
technical limits. No release/certification, staging, commit, reset, deletion or push performed.
Latest session: `.tmp/px1067-markdown-digest/session.json`; closure:
`evidence/px1067-markdown-digest-closure.json`. Fresh admission required for further effects.

## Review of the continuation repairs - 2026-11-05

Independent review of the 16 continuation repairs recorded above, plus a fresh census.

### The repairs are real

I re-ran the affected suites myself rather than trusting the recorded counts:
**84 passed** across release-boundary, inventory merge/rehash, confinement and
secure-publication tests. The repairs do what the cards say.

### The recorded figures were stale, as the cards warned

| Metric | Pass-2 | Now |
|---|---:|---:|
| Effect records | 1673 | 1652 |
| Producer paths | 377 | 377 |
| Mutating producers | 373 | 373 |
| Resolved | 241 | **238** |
| Unresolved | 132 | **135** |
| Gate findings | 316 | **318** |
| Gate valid | false | **false** |

**Resolved fell by 3 and unresolved rose by 3.** This is not a regression in behaviour: three
producers were edited by the continuation repairs, so their reviewed pins no longer match.

| Producer | Reviewed reason | Pin state |
|---|---|---|
| `runtime/release_boundary.py` | `read_only_classifier` | stale — matches neither HEAD nor working tree |
| `scripts/inventory/merge_inventory_partitions.py` | `declared_output_target` | stale — writes still caller-directed |
| `scripts/inventory/rehash_inventory_partitions.py` | `declared_output_target` | stale — writes still caller-directed |

All three are **pin-table staleness caused by legitimate repairs**, the same class as the six
delegations. The two inventory producers' `declared_output_target` reason remains valid: their
only writes are to caller-declared paths. No pin was refreshed.

### The gate improved in one real way

Non-producer findings fell **4 → 1**. The three hard-delete findings are gone because the
continuation repairs delegated those writes to the already-registered secure publisher. Only
the stale effect-surface ownership registry remains. This is the one place where the
continuation work genuinely reduced the gate, and it did so by delegation rather than by
allowlist — the correct method.

### A pre-existing classification defect found during review

`runtime/release_boundary.py` is reviewed as `read_only_classifier`, but it calls
`shutil.copytree` at line 84. **That call is present in HEAD**, so the classification was
already wrong before this campaign; the continuation repair did not introduce it.

I did **not** correct it. Reclassifying a producer is a reviewed custody decision, not a
mechanical edit. It is recorded here as a defect for the owner.

### Updated blocker list

The old six-blocker list is now **seven**, because the three newly-stale pins join the six
delegations and the cleanup grant:

1. Reviewed fingerprints for the 6 stale delegation pins.
2. Reviewed fingerprints for the 3 newly-stale pins above.
3. Reviewed grant for `scripts/cleanup_python_caches.py` (stale).
4. Publication authorization (blocked until unresolved reaches zero).
5. Test-group index regeneration in the reconciliation stage.
6. 103 inert fingerprints: external artifacts or independent re-review.
7. Graph publication route acceptance.

The direct-hard-delete item is **closed** — addressed by producer repairs delegating to the
registered publisher, not by a new owner assignment.

Evidence: `evidence/px1067-review-2026-11-05.json`,
`evidence/px1067-review-census-2026-11-05.json`.

## Blocker plan and the one lawful repair - 2026-11-05

Asked to "repair the seven blockers so none remain." I tested each against the live code
rather than asserting. **Six cannot be repaired by an engineer; one could and was.**

Full plan: `docs/repair/PX_OS_1067_BLOCKER_PLAN_2026-11-05.md`.

| # | Blocker | Mechanism | Verdict |
|---|---|---|---|
| 1 | 6 stale delegation pins | pinned bytes compared; mismatch returns `None` | Owner act |
| 2 | 3 newly-stale pins | same | Owner act |
| 3 | `cleanup_python_caches.py` stale grant | `output_roots.register` refuses a non-matching hash | Owner act |
| 4 | Registry publication | `publish_registry` raises while any producer is unclassified | **Hard gate** (135 unresolved) |
| 5 | Test-group index regeneration | requires an admission event | **Hard gate** |
| 6 | 103 inert fingerprints | requires external artifacts | Owner act |
| 7 | Graph route acceptance | acceptance *is* the review | Owner act |

### Why re-pinning is not a repair

The pin exists to detect that the bytes changed. Re-pinning without review converts a
*detected* drift into an *undetected* one. `output_roots.register` refuses a non-matching hash
by construction for exactly this reason. An engineer who edits the pin has not repaired the
blocker — they have deleted the check.

### Why publication and the index cannot be forced

`publish_registry` refuses while any producer is unclassified, so publication is *downstream*
of blockers 1–3 and 6, not independent of them. The index requires an admission event that
cannot be minted. The index is stale on **parser identity only** — its content digest is
valid — so the staleness is cosmetic until the reconciliation stage.

### The repair that was lawful

`runtime/release_boundary.py` was reviewed as `read_only_classifier`, which is **factually
false**: it calls `shutil.copytree` at line 101. That call is in HEAD, so the
misclassification predates this campaign.

Corrected to `declared_output_target`, because `copy_clean_product(source, destination)`
writes only to a caller-supplied destination and owns no durable state. Verified: `destination`
is a parameter, used once, never derived or reassigned; `copytree` is the only write surface.

**The pin was deliberately left unchanged.** The producer remains unresolved, so no approval
was granted. Correcting an inaccurate reason is a factual correction, not a review.

### Verification

- **106 passed** across release-boundary, registry-hardening, delegation-drift, grant-integrity,
  census-scope and string-receiver suites.
- New: `tests/test_release_boundary_classification.py` (5 tests), including one that asserts
  the correction did **not** grant approval.
- **Census unchanged:** 1652 effects / 377 producers / 373 mutating / 238 resolved /
  135 unresolved / 318 findings / gate invalid.

### What remains

Six owner acts. A tree with zero blockers would require either a reviewer or a decision, and
neither can be manufactured by the engineer being reviewed.

Evidence: `evidence/px1067-blocker-plan-2026-11-05.json`,
`evidence/px1067-blocker-plan-census-2026-11-05.json`.

## Pass 3: dependency graph, two real defects repaired, review packages prepared - 2026-11-05

### Phase 1 — the dependency graph

The seven blockers are **not** seven independent root causes. Measured from live code:

| Root cause | Count | Independent? |
|---|---:|---|
| Stale delegation pins | 6 | Yes |
| Stale reviewed pins | 3 | Yes |
| Stale output-root grant | 1 | Yes |
| **Qualified-but-dropped producers** | **3** | **Yes — implementation defect** |
| Predicate-unresolved producers | 50 | Yes — genuine custody gap |
| Never-audited producers | 3 | Yes |
| Test-group index admission | 1 | Yes |
| Inert fingerprints | 103 | Yes |
| Graph route acceptance | 1 | Yes |
| **Registry publication** | — | **No — downstream of all unresolved** |

Publication is a *consequence*, not a cause: it clears only when the unresolved set reaches
zero. Counting it as an eighth independent blocker would overstate the work.

### Phase 8 — two genuine defects repaired

**Defect 1: three qualified producers were silently dropped.**
`DECLARED_OUTPUT_PRECEDENCE` is consulted *before* `REVIEWED_PRODUCER_CUSTODY`, so a producer
in precedence that is missing from the hand-maintained reconciled table resolves to nothing —
even with a current reviewed pin and caller-parameter origins. Three producers were audited
`qualified` but omitted when the table was written:

- `scripts/build_reclamation_learning_promotion.py`
- `scripts/migration/build_external_requirement_disposition.py`
- `scripts/migration/plan_behavior_skill_admission.py`

Added using their **existing reviewed pins** — no new approval. All three now resolve.

**Defect 2: the AST node budget was exhausted.**
`MAX_AST_NODES` was 2,150,000; the governed capture consumes **2,205,908 nodes over 1,436
files**. `build_test_group_index` raised `source AST node budget exhausted`, so the index
could not be rebuilt *at all*. This was misreported in earlier cards as "stale on parser
identity only" — it was a hard failure.

Verified the overshoot is genuine authored growth, not a custody leak: no tracked file inside
`EXCLUDED_PREFIXES` is captured. Raised to 2,300,000 (94,092 headroom, ~4.1%), following the
same measured-justification pattern used on 2026-10-07 and 2026-10-29. No validator disabled.

### Phase 3 — inert fingerprints

| Disposition | Count |
|---|---:|
| `REVIEW_REQUIRED_LINE_ENDING_ONLY` | 4 |
| Other (no recoverable reviewed source) | 99 |

The four line-ending rows were verified **independently**: exact reviewed git blob recovered,
LF-normalized content byte-identical, AST identical, bytes differ only by CRLF. They are
mechanically provable — but the disposition requires an authorized normalization policy, and
**no such policy exists in `policies/`**. That is an owner decision, not an engineering gap.

### Phase 4 — test-group index

The budget defect that made regeneration *impossible* is fixed. The remaining blocker is the
known parser-identity staleness, which needs a governed admission event. Content digest is
valid; only the parser identity is stale. **No admission was minted.**

### Phase 9 — verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1652 | 1652 |
| Producer paths | 377 | 377 |
| Mutating producers | 373 | 373 |
| Resolved | 238 | **241** |
| Unresolved | 135 | **132** |
| Gate findings | 318 | **315** |
| Gate valid | false | **false** |

**133 passed.** Gained exactly the three intended producers; nothing lost; population unchanged.

### Phase 10 — status ledger

| Blocker | Status |
|---|---|
| 6 stale delegation pins | **Pending approval** — review package ready |
| 3 stale reviewed pins | **Pending approval** — review package ready |
| 1 stale output-root grant | **Pending approval** — review package ready |
| Qualified-but-dropped producers | **Executed and verified** |
| Test-group index | **Prepared** — budget defect fixed; admission pending |
| 4 line-ending fingerprints | **Prepared** — needs a normalization policy |
| 99 inert fingerprints | **Blocked by missing evidence** |
| Graph route | **Pending approval** |
| Registry publication | **Downstream** — 132 unresolved |

Evidence: `evidence/px1067-pass3-{blocker-graph,inert-disposition,completion,final-census}-2026-11-05.json`.

## Pass 4: never-audited audit, foundational classification, one recognizer repair - 2026-11-05

Owner authorized investigation, evidence preparation and engineering repairs — but **not**
blanket approval for pins, grants, custody or publication.

### Priority 1 — the three never-audited producers (executed)

All three were **rejected** by the declared-output-target predicate. Classified by actual
write behaviour:

| Producer | Category | Evidence |
|---|---|---|
| `scripts/benchmark_model_routes.py` | **A — caller-directed** | Writes only to `args.output`, a required CLI parameter. The predicate missed it because the destination flows through `_atomic_write(path, text)`. |
| `scripts/audit_source_archive.py` | **B — self-created temporary** | Writes only inside a `ResourceManager`-owned workspace. |
| `scripts/archive_committed_wal.py` | **D — durable application-owned** | Writes into the WAL journal root. |

No classification was added. A is a predicate gap worth fixing; B and D need custody
decisions and are recorded for D2.

### Priority 2 — foundational components (executed)

**`runtime/declared_output_target.py` was a false positive.** Its two effect records were
`value.lstrip("-").replace("-", "_")` on a `for` loop variable and
`options[-1].lstrip("-").replace("-", "_")` on a list-comprehension element. Both are string
operations on CLI option names. **The module classifies; it never writes.**

Corrected the recognizer with a narrow comprehension-provenance proof: a `replace` is a string
operation when its receiver is a `for` loop variable over a list comprehension filtered to
string-valued `ast.Constant` elements, or a subscript of such a list. An unfiltered
comprehension or an arbitrary iterable refutes the proof.

**Still open:** `runtime/secure_publish.py` and `runtime/confined_output.py` have no reviewed
custody entry. They are the owners other producers delegate to, so this remains the
highest-value custody gap.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1652 | **1650** |
| Producer paths | 377 | **376** |
| Mutating producers | 373 | **372** |
| Resolved | 241 | 241 |
| Unresolved | 132 | **131** |
| Gate findings | 315 | **314** |
| Gate valid | false | **false** |

**163 passed, 1 failed** — the failure is the gate test that must stay red.

**Every delta is attributed to the single recognizer correction.** No producer gained a
resolution, so no approval was implied. The removed producer is
`runtime/declared_output_target.py`; nothing was added.

### New tests

`tests/test_string_provenance_from_comprehensions.py` — 9 tests: filtered comprehension
proven; unfiltered, arbitrary-iterable, rebound and plain-list cases all rejected; the live
module has no effect records; a real write is still discovered.

### Status of the seven blockers

| Blocker | Status |
|---|---|
| 6 stale delegation pins | **Pending approval** — owner review package prepared |
| 68 stale reviewed pins | **Prepared** — 15 reachable, 53 need fresh review |
| 2 stale output-root grants | **Prepared** — behaviour validated, activation pending |
| 53 no-valid-custody producers | **Investigated** — 3 classified this pass; 50 remain |
| Test-group index | **Prepared** — budget fixed, admission pending |
| 103 inert fingerprints | **Prepared** — 4 line-ending provable, 99 need artifacts |
| Graph route | **Pending approval** |

Evidence: `evidence/px1067-pass4-{never-audited,foundational,completion,baseline-census,final-census}-2026-11-05.json`.

## Pass 5: predicate-rejected analysis, one repair, one reverted attempt - 2026-11-05

### Priority 3 — the 44 predicate-rejected producers (investigated)

They are **not one defect**. Destination shapes:

| Shape | Count |
|---|---:|
| `CONFINED_REPOSITORY_ROOT_DESTINATION` | 24 |
| No extractable destination | 20 |

The 24 write below the repository root through a confined helper, but the predicate could
not prove every destination is caller-supplied. **No classification was added** — this group
needs the durable-state custody decision (D2), not a recognizer change.

### Repair: assigned-from-`-> str`-function

`claimed = _utc_timestamp(...)` then `claimed.replace(...)` was counted as a filesystem
mutation. The inline form `_text(node).replace(...)` was already proven; the assigned form
was not. Added `_assigned_from_str_function`, which requires the name to be bound **exactly
once** in its scope to a call of a module-level function annotated `-> str`. Keywords are
admitted (they cannot change the return type); starred arguments and `**kwargs` refute it.

**Effect:** `runtime/model_health.py` left the producer population — it was a producer only
because of `text.replace("Z", "+00:00")` on a `_text(...)` result.

### Reverted attempt (recorded so it is not repeated)

I briefly treated a literal read mode (`path.open("rb")`) as a read on **any** receiver. That
contradicted a deliberate contract:
`tests/test_effect_surface.py::test_read_open_on_an_ambiguous_receiver_stays_unresolved`
requires an unproven receiver to stay a mutation candidate, because `config.open("r")` on a
parameter of unknown type could be any object whose `open` writes.

**Reverted.** The attempt would have removed real candidates from the census.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1650 | **1644** |
| Producer paths | 376 | **375** |
| Mutating producers | 372 | **371** |
| Resolved | 241 | **240** |
| Unresolved | 131 | 131 |
| Gate findings | 314 | **315** |
| Gate valid | false | **false** |

**178 passed, 1 failed** — the gate test that must stay red.

**The resolved drop is not a regression.** `runtime/model_health.py` is no longer a producer
at all, so it cannot be "resolved". The extra gate finding is the resulting stale published
entry. Unresolved is unchanged at 131.

### Status of the seven blockers

| Blocker | Status |
|---|---|
| 6 stale delegation pins | **Pending approval** |
| 68 stale reviewed pins | **Prepared** — 15 reachable, 53 need fresh review |
| 2 stale output-root grants | **Prepared** — activation pending |
| 53 no-valid-custody producers | **Investigated** — 44 analysed, 9 classified earlier |
| Test-group index | **Prepared** — admission pending |
| 103 inert fingerprints | **Prepared** — 4 provable, 99 need artifacts |
| Graph route | **Pending approval** |

Evidence: `evidence/px1067-pass5-{predicate-rejected,completion,final-census}-2026-11-05.json`.

## Pass 6 — review and decision packages completed (2026-11-05)

This is the current preparation status. Pass-5 census metrics remain the retained baseline,
not a fresh measurement: 1,644 effects, 375 producers, 371 mutating, 240 resolved,
131 unresolved, 315 findings, gate false. No product source or authority table changed.

- [x] Prepare all **15 reachable pin packages**: current source snapshots, exact reviewed blobs recovered from Git, matching reviewed SHA256, revision IDs and reviewed-to-current diffs.
- [x] Prepare all **53 unavailable-baseline fresh-review packages**: complete current source, historical authority row, import/call navigation, prior predicate evidence where available and explicit review checklist. No HEAD-as-reviewed substitution.
- [x] Prepare the historical 53 custody packages plus the 3 unallocated cases; mark the former producer historical. The active set is **55 cases**, not 53.
- [x] Prepare the shared `guarded_registry_projection.py` owner review and all six caller snapshots for D1 delegation review scope.
- [x] Prepare the **index admission draft**, with source/input hashes, stage prerequisites, command template and all three exact write roots required by the live guarded owner.
- [x] Prepare the **graph acceptance draft**, with builder/owner/policy hashes, acceptance checklist, existing evidence references and a gated future publication template.
- [x] Verify **295 package files**, source snapshots against current bytes, 15 reviewed-byte recoveries/diff hashes, disjoint/exhaustive producer partition, protected authority hashes and supervised Git process closure.

Read `evidence/px1067-pass6-review-packages/REVIEW_GUIDE.md` first, then
`evidence/px1067-pass6-review-packages/index.json`. Per-producer directories contain
`current-source.bin` and `review.json`; reachable cases additionally contain
`reviewed-source.bin` and `reviewed-to-current.diff`. Files use .bin/.diff so retained
source images are evidence, not newly executable repair scripts.

Completion/proofs: `evidence/px1067-pass6-preparation-completion-2026-11-05.json`.
Admission draft: `evidence/px1067-pass6-review-packages/index-admission-draft.json`.
Graph draft: `evidence/px1067-pass6-review-packages/graph-acceptance-draft.json`.

### Population correction discovered while assembling the packages

The old 53-case D2 list included `runtime/declared_output_target.py`, which is absent from
the retained pass-5 producer and unresolved populations. It omitted the three formerly
never-audited producers, all still unresolved in that same census:
`scripts/archive_committed_wal.py`, `scripts/audit_source_archive.py`, and
`scripts/benchmark_model_routes.py`. Audited does not mean resolved.

Thus **53 - 1 + 3 = 55 current custody cases**. Exact disjoint reconciliation:
**68 reviewed pins + 6 delegation pins + 2 grants + 55 custody cases = 131**.
This corrects evidence accounting; it does not classify, resolve or approve a producer.
Historical packages and measurements are retained, with the former producer clearly marked.

### Remaining seven decision-level blockers

| Item | Count | Current readiness |
|---|---:|---|
| Delegation pins | 6 | Shared owner and caller packages ready; D1 review scope and acceptance pending |
| Reviewed pins | 68 | 15 exact historical diffs and 53 fresh-review packages ready; actual reviews pending |
| Output-root grants | 2 | Existing current-source observations available; independent review/activation pending |
| No valid custody | **55** | Complete source/candidate-call packages ready; D2 owner decision pending |
| Test-group index | 1 | Admission draft ready; no admission minted or regeneration executed |
| Inert fingerprints | 103 | Prior disposition retained; normalization policy/external artifacts/independent review pending |
| Graph route | 1 | Acceptance draft ready; no route accepted or graph published |

**The four preparation tasks labeled Not started in pass 5 are now completed.** Preparation
is not source review: every package remains NOT_REVIEWED. D1 selects a lawful review standard
and accountable reviewer; it does not itself prove that 76 files were reviewed or authorize
mechanical pin updates. After the required reviews and decisions, activate authority through
canonical mechanisms and only perform generated reconciliation at the permitted campaign
stage. Registry publication remains downstream of zero unresolved custody.

No new census, native section gate, full profile, release/certification, staging, commit,
reset, deletion or push. All 43 read-only Git subprocesses were supervised and closed;
owned workspaces and evidence retained. Do not edit evidence snapshots as if they were
approvals. If source changes, drift-check and rebuild the affected package before review.

Resume: package guide -> D1 standard/reviewer decision -> actual package reviews -> D2/D7
decisions -> authorized stage transition/reconciliation. Fresh native admission is required
for further effects. Latest session `.tmp/px1067-review-packages/session.json`; closure
`evidence/px1067-review-packages-closure.json`.

## Continued execution — projection custody fixture repair (2026-11-05)

- [x] Repair stale projection custody fixture with current Job Object identity; assert enforcement mapping exists during enrollment and is removed on successful/uncertain closure. Two failures reproduced; 34 graph/publication/custody tests pass. No runtime contract relaxed.
- [x] Complete focused graph/guard technical checks; retain failed and passing evidence: `evidence/px1067-route-fixture-completion-2026-11-05.json`.
- [ ] D7 owner acceptance and real commissioned-host operating evidence remain separate; no acceptance, pin or authority update applied.

## Continued execution after package preparation — 2026-11-05

- [x] Repair two genuine failures in `test_projection_process_custody.py`: the fake custody lacked the current Job Object identity. The fixture now supplies that identity and verifies the enforcement mapping exists during enrollment and is removed on successful/uncertain closure. Runtime behavior was not relaxed.
- [x] Complete graph/publication/custody technical verification: **34 passed**. Failed-before and passing-after evidence retained.
- [x] Complete index CLI/driver admission technical verification: **28 passed**, including missing admission, exact admission forwarding and dependency-stop checks. No index regenerated.
- [x] Complete grant integrity/classification technical verification: **44 passed**.
- [x] Invoke the canonical resolver against both actual stale grant records and current source hashes. Both refuse with `grant_source_drift`; registry bytes remain unchanged. These refusals confirm drift protection, not grant activation.
- [x] Verify all pass-6 package producer snapshots and protected authority inputs still match current product source. Package preparation remains valid.
- [ ] Independent reviewer execution and D1 owner acceptance remain pending the requested review standard/reviewer identity. Separate reviewer-agent authorization was requested asynchronously; no agent spawned without an explicit answer.
- [ ] D2/D7 owner decisions, index reconciliation stage, and the remaining external-artifact/policy decisions remain pending. Technical checks do not substitute for those decisions.

Completion: `evidence/px1067-route-verification-completion-2026-11-05.json`.
Fixture repair: `evidence/px1067-route-fixture-completion-2026-11-05.json`.
Three non-overlapping focused sets total **106 passing tests**. Only the test fixture changed;
no product source, approved fingerprint, custody assignment or registry projection changed.
No new native section/full profile/census/release execution. Existing pass-5 counts remain
historical retained measurements, not new observations. The first logging helper refused
before execution due to script encoding; the corrected helper uses UTF-8. No failed proofs
were overwritten. All owned test process trees closed and workspaces retained.

Next dependent item: obtain D1 review standard and named reviewer. The requirement is explicit
in `PX_OS_1067_DECISIONS_AND_QUESTIONS_2026-11-05.md`, D1: “a yes/no per class, plus the name
of who reviews.” Review the prepared exact packages, record actual review decisions, and
only then activate accepted authority via canonical mechanisms. Do not interpret a pending
reviewer question, this technical verification or a package as an approval.

Latest session `.tmp/px1067-route-verification/session.json`; closure:
`evidence/px1067-route-verification-closure.json`. Fresh admission for further effects.

## Archive audit budget - 2026-11-05

- [x] Enforce per-member and cumulative expanded-byte budgets before reading or hashing payloads. Two compressed-archive failures reproduced; six focused archive tests pass. Limits were tightened, not raised. Evidence: `evidence/px1067-archive-repairs-budget-completion-2026-11-05.json`.

Affected section verification pending final archive source. No authoritative archive, approval, census or generated refresh.

## Archive audit members - 2026-11-05

- [x] Validate original portable archive names and canonical collision identities; refuse duplicate/case-colliding names, links, special files and forbidden directories. Eleven failures reproduced; 84 focused archive tests pass. Ordinary directories and regular source files remain accepted. Evidence: `evidence/px1067-archive-repairs-members-completion-2026-11-05.json`.

Affected section verification pending final archive source. No authoritative archive, approval, census or generated refresh.

## Archive audit count - 2026-11-05

- [x] Bound source archive member count, including zero-byte entries, independently of physical/expanded bytes. Two flood failures reproduced; 86 focused archive tests pass. Ceiling is 100000 members, matching the shared archive API maximum. Evidence: `evidence/px1067-archive-repairs-count-completion-2026-11-05.json`.

Affected section verification pending final archive source. No authoritative archive, approval, census or generated refresh.

## Archive audit malformed - 2026-11-05

- [x] Return an invalid-archive diagnostic for truncated gzip EOF and archive I/O failures instead of escaping the auditor. One EOF failure reproduced; invalid name encoding already refused and remains covered. 88 focused archive tests pass. Evidence: `evidence/px1067-archive-repairs-malformed-completion-2026-11-05.json`.

Affected section verification pending final archive source. No authoritative archive, approval, census or generated refresh.

## Continued implementation — source archive auditor repairs (2026-11-05)

- [x] Enforce per-member/cumulative expanded-byte limits **before** payload reads (2 failures reproduced).
- [x] Validate portable member names and canonical collision identities; refuse traversal, absolute/drive/backslash names, duplicate/case-colliding entries, links, special files and forbidden directories (11 failures reproduced).
- [x] Bound the number of headers/retained names independently of payload bytes, including empty members (2 failures reproduced). Member ceiling 100,000, matching the shared archive API maximum.
- [x] Return invalid-archive diagnostics for truncated gzip EOF and archive I/O errors instead of crashing (1 EOF failure reproduced; existing name-encoding refusal remains covered).
- [x] Verify **88 focused archive tests pass**, with ordinary directories/files accepted and malicious archives confined to disposable fixtures.
- [x] Save a new full-source/diff review overlay for `scripts/audit_source_archive.py`; its old pass-6 image remains historical. Other pass-6 product snapshots were checked unchanged.
- [x] Run the required affected testing-governance section after final source changes, keeping source/docs unchanged during capture. Actual result:

{"passed": false, "execution_valid": false, "failure_nodes": ["diagnostics:attribution-truncated", "tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file"], "reused_chunks": []}

Completion/current source hashes/process proofs:
`evidence/px1067-archive-repairs-completion-2026-11-05.json`.
Updated reviewer input: `evidence/px1067-archive-review-overlay/review.json` plus its full
`current-source.bin` and `pass6-to-current.diff`. This is a review input, not approval.

No fresh census, ownership inference, pin activation, publication, stage advance or actual
archive extraction/deletion. Retained pass-5 numbers remain historical. The four defects were
engineering work inside one unresolved producer; no reduction in unresolved count is claimed.
Next bounded repair identified: benchmark report output can alias its input or the benchmark
policy it reads. Independent reviewer authorization/D1 standard is still pending; no agent
spawned and no approval fabricated. Continue technical repairs under fresh native admission.

Latest session `.tmp/px1067-archive-repairs/session.json`; closure:
`evidence/px1067-archive-repairs-closure.json`. Preserve every failed attempt and dirty source.

## Pass 6: archive/benchmark review, `fromisoformat` provenance - 2026-11-05

### Reviewed prior work (verified present)

- **Archive auditor** — four defects repaired: expanded-byte preflight, unsafe/colliding/
  special member refusal, member-count ceiling, compressed EOF/I-O diagnostics. 88 focused
  archive tests pass. Verified in `scripts/audit_source_archive.py`.
- **`benchmark_model_routes.py`** — input/policy collision guard added before computation,
  covering direct paths and hardlink aliases. Four failures reproduced, 20 focused tests pass.
  Verified at lines 129–136.

### Repair: `fromisoformat` argument provenance

`datetime.fromisoformat(stamp.replace("Z", "+00:00"))` was counted as a filesystem mutation.
`fromisoformat` accepts **only a str**, so the replace is a string operation whatever the
receiver's declared type is. The proof is positional and exact: the call must be the sole
argument, and the callee must be `datetime.fromisoformat` or `datetime.datetime.fromisoformat`.

Also extended `_proven_datetime_receiver` to accept the module-level `datetime.now()` form,
which `from datetime import datetime` makes a classmethod.

**`datetime.min.replace(tzinfo=...)` is NOT this shape** — it is a datetime operation and
stays a candidate. A test pins that.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1644 | **1597** |
| Producer paths | 375 | **365** |
| Mutating producers | 371 | **359** |
| Resolved | 240 | **231** |
| Unresolved | 131 | **128** |
| Gate findings | 315 | **322** |
| Gate valid | false | **false** |

**209 passed, 1 failed** — the gate test that must stay red.

### The delta, fully attributed

**Ten producers left the population**, all from this one fix:

`capability_scheduler.py`, `governed_exception.py`, `gremlin/audit.py`, `iterative_subgraph.py`,
`member_execution.py`, `release_evidence.py`, `remote_member_execution.py`,
`remote_provider_profiles.py`, `semantic_locator.py`, `shared_contributions.py`.

Each was verified individually: **every old effect was a `replace`**, and each current file has
zero effects. No real write was suppressed.

**The resolved drop (240 → 231) is not a regression.** Those producers left the population
entirely, so they cannot be "resolved". Unresolved fell 131 → 128 because three of them were
unresolved. The findings rise (315 → 322) is the stale published entries for the removed
producers.

### Status of the seven blockers

| Blocker | Status |
|---|---|
| 6 stale delegation pins | **Pending approval** |
| 68 stale reviewed pins | **Prepared** — 15 reachable, 53 need fresh review |
| 2 stale output-root grants | **Prepared** — activation pending |
| 53 no-valid-custody producers | **Investigated** — needs the D2 custody decision |
| Test-group index | **Prepared** — admission pending |
| 103 inert fingerprints | **Prepared** — 4 provable, 99 need artifacts |
| Graph route | **Pending approval** |

Evidence: `evidence/px1067-pass6-{baseline-census,final-census,completion}-2026-11-05.json`.

## Pass 7: exhaustion hypothesis tested, two sound recognizer gaps closed - 2026-11-05

### The exhaustion claim was false

The previous pass reported the engineering surface exhausted. I tested that by enumerating
every remaining `replace` effect site in the unresolved population: **25 sites**. Three were
provably string operations that the recognizer did not admit.

### Repairs

**`bytes.decode()`** — `raw.decode('utf-8').replace(...)` was counted as a filesystem
mutation. `bytes.decode` is documented to return `str` for **every** bytes object, whatever
its contents or encoding. The receiver must be bytes, but the *result* is str regardless, so
no receiver-type inference is needed. Added `decode` to `_STR_RETURNING_FOR_ANY_RECEIVER`,
and scoped the keyword guard so `decode`'s `encoding`/`errors` keywords are admitted while
`isoformat`'s still require a proven datetime receiver.

**f-strings** — `f'{a}/{b}'.replace(...)` was counted as a mutation. An f-string is always
`str`, whatever its interpolated parts are. That is grammar, not inference.

### Deliberately NOT admitted

Six shapes remain unresolved because proving them would be **type inference**:

| Shape | Why not |
|---|---|
| `casefold`, `lower`, `strip`, `removeprefix`, `removesuffix`, `upper`, `title` | Return str only when the receiver is str; on an unproven receiver the method could be caller-defined |
| `os.path.relpath` | Returns str only for str arguments |
| slice `x[:-3]` | Could be a list, tuple or bytes |
| `re.Pattern.sub` | Returns str only for a str input |
| imported `-> str` functions | Cross-module; not provable from one file |

Negative tests pin every one.

### Verification

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1597 | **1582** |
| Producer paths | 365 | 365 |
| Mutating producers | 359 | 359 |
| Resolved | 231 | 231 |
| Unresolved | 128 | 128 |
| Gate findings | 322 | 322 |
| Gate valid | false | **false** |

**226 passed, 1 failed** — the gate test that must stay red.

**15 false-positive effect sites removed. Zero producers suppressed, zero classifications
changed, zero genuine mutations lost.** The affected producers have other effects, so they
remain producers.

### Where the engineering boundary actually is

The remaining 22 `replace` sites are all on unproven receivers. Proving them requires
receiver-type inference, which the campaign forbids. **This is the real boundary** — not
"engineering is exhausted" as a blanket claim, but "the remaining recognizer work would
require inference."

Evidence: `evidence/px1067-pass7-{final-census,completion}-2026-11-05.json`.

## Pass 8: review-package reconciliation - 2026-11-05

The pass-6 review packages were built against a census that has since changed. This pass
reconciled every package against the current census and built a freshness-checked index.

### Reconciliation result

| Status | Count |
|---|---:|
| Current | **127** |
| Superseded | **4** |
| Total | 131 |

**Two packages were rebuilt** because their source changed after they were built:

- `scripts/audit_source_archive.py` — the archive-auditor repairs
- `scripts/benchmark_model_routes.py` — the collision-guard repair

Each rebuild records the previous hash as `superseded_sha256`, so the provenance is intact.

**Four packages were marked superseded** because their producer left the census population
when a `str.replace` false positive was repaired:

- `runtime/declared_output_target.py`
- `scripts/reconcile_cohesion_cards.py`
- `runtime/member_execution.py`
- `runtime/remote_provider_profiles.py`

They are **retained, not deleted** — each carries a `superseded_reason`.

### The current review index

`evidence/px1067-pass8-review-index-2026-11-05.json` lists only applicable packages and
records its **baseline census and that census's hash**. A later pass can therefore detect
staleness without re-deriving the whole set.

### Freshness regression test

`tests/test_review_package_freshness.py` — 8 tests. It fails closed when:

- the baseline census is missing or its hash does not match
- a current package names a producer that is no longer mutating
- a current package's recorded hash does not match the live file
- a superseded package was deleted rather than retained
- a producer appears in both lists
- the counts do not reconcile

### Verification

| Metric | Value |
|---|---:|
| Effect records | 1,582 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | 231 |
| Unresolved | 128 |
| Gate findings | 322 |
| Gate valid | **false** |

**234 passed, 1 failed** — the gate test that must stay red.

**The census is unchanged, by design.** This pass touched evidence only, not product source.

Evidence: `evidence/px1067-pass8-{package-reconciliation,review-index,completion,final-census}-2026-11-05.json`.

## Pass 9: discrepancies resolved, closure authority established - 2026-11-06

### The two reported discrepancies are resolved

**Discrepancy 1 — 66 vs 15+53=68.** The correct count is **68**. Two producers are *both*
grant-stale and reviewed-pin-stale:

- `scripts/cleanup_python_caches.py`
- `scripts/inventory/rehash_inventory_partitions.py`

A recount that claimed grant-stale producers first excluded them from the reviewed-pin group,
producing 66. The 15/53 split is still correct.

**Discrepancy 2 — 131 packages vs 128 unresolved.** Not a defect. The index is a **package**
count, not a producer count. It also packages the delegation owner (a *resolved* producer) and
the 3 never-audited producers, and retains 4 superseded packages for provenance.

### The decisive finding: there is no reviewer-identity contract

I inspected every governance contract that could authorize a closure.

| Operation | Governed mechanism? | Verifies a reviewer? |
|---|---|---|
| Delegation pin update | **None** — module-level literal, no updater | No |
| Reviewed custody pin update | **None** — hand-maintained literals, no writer | No |
| Output-root grant | `register` / `revoke` exist and validate the hash | **No** — `granted_by` is free text |
| Registry publication | `publish_registry` exists | No |
| Admission | Ledger events exist | No |

**No contract anywhere verifies a reviewer identity.** `output_roots.register` takes
`granted_by` as a free-text string and validates only that the source hash matches the file.
`mutating_producer_registry` contains no `reviewer`, `authorized_by`, `attest` or `signature`
concept.

**Consequence:** there is no mechanism by which an agent could prove it is an authorized
reviewer, and no mechanism by which a review could be recorded as approved. Any pin update
would be an unverifiable self-assertion.

### The open admission cannot be used

`gap-event:…036651` is valid and guards read/write/execute. But its own `expected_effect`
explicitly excludes **authority creation, fingerprint refresh, pin activation and registry
publication** — the exact transitions the blockers require. Using it would exceed its stated
scope.

### Foundational components: classified, but not resolvable

`runtime/secure_publish.py` and `runtime/confined_output.py` are **publication owners**, not
durable-state custodians:

- Every destination is a caller-supplied parameter, confined through `_target`/`confined_path`.
- `confined_path` refuses escapes, the root itself, and absolute outside paths — verified.
- `_granted_destination` **already returns True** for both; the repository root grant covers them.

They fail only on `_observed_confined`. The sandbox harness runs producers as subprocesses with
a CLI; **both components are libraries with no `__main__` and no `main()`**, so the harness
cannot observe them. That is a structural limit of the observation method, not a missing test.

**I did not add a CLI entry point to satisfy the observer** — that would be manufacturing
evidence.

### Verification

| Metric | Value |
|---|---:|
| Effect records | 1,582 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | 231 |
| Unresolved | 128 |
| Gate findings | 322 |
| Gate valid | **false** |

**No source changed this pass**, so the census is unchanged by design. Tests were not re-run
for the same reason.

### The exact decision required

> **Who is the reviewer of record for PX-OS-1067, and how is that identity recorded so the
> contracts can verify it?**

| Option | Consequence |
|---|---|
| **A.** Designate a reviewer identity and add a contract that verifies it | Unblocks 76 producers |
| **B.** Explicitly accept the repository owner as reviewer and record that acceptance in the ledger | Unblocks 76 producers |
| **C.** Leave the pins stale and disclose them permanently | Gate stays invalid indefinitely |

**This is not "requires owner decision" as a vague statement.** It is a specific missing
contract: the repository has no way to record who approved a pin, so no pin can lawfully be
approved.

Evidence: `evidence/px1067-pass9-{findings,completion}-2026-11-06.json`.
