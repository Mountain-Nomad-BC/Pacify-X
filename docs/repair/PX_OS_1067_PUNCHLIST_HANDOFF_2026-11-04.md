# Repair handoff - 2026-11-04

> ## START HERE — pass 8 complete (2026-11-05)
>
> **Review packages are reconciled and freshness-checked.** 127 current, 4 superseded, 2
> rebuilt. Use `evidence/px1067-pass8-review-index-2026-11-05.json` — it records its baseline
> census and hash, and `tests/test_review_package_freshness.py` fails closed if a package goes
> stale. **Do not use the pass-6 index**; it predates the reconciliation.
>
> ---
>
> ## Historical pass-7 handoff (2026-11-05)
>
> **HEAD `33edd1ec`. Working tree intentionally dirty — do not reset, clean, stage or commit.**
>
> ### Current measured state (fresh census, pass 7)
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
> Tests: **226 passed, 1 failed** — the failure is the gate test that must stay red.
>
> **The resolved count fell 240 → 231 at pass 6 and that is not a regression.** Ten producers
> left the population when a `str.replace` false positive was fixed. They cannot be "resolved"
> if they are not producers. Unresolved — the number that matters — fell 131 → 128.
>
> ### The engineering boundary is measured, not asserted
>
> Pass 6 claimed the engineering surface was exhausted. **That was false.** Pass 7 found two
> sound recognizer gaps (`bytes.decode()`, f-strings) and closed them, removing 15 more
> false-positive effect sites.
>
> **22 `replace` sites remain in unresolved producers.** Every one is on an unproven receiver.
> Proving them would require receiver-type inference, which the campaign forbids. That is the
> real boundary — not a blanket "exhausted" claim.
>
> ### Review packages are complete
>
> **15 exact pin diffs, 53 fresh-review packages, 55 current custody cases, shared delegation
> owner/callers, index admission draft and graph acceptance draft are ready.** Verified 295
> files. **Zero decisions created, zero pins changed, zero projections published.**
>
> Start: `evidence/px1067-pass6-review-packages/REVIEW_GUIDE.md`.
> Index: `evidence/px1067-pass6-review-packages/index.json`.
>
> The packages were built against the pass-5 baseline (131 unresolved). The pass-6 census is
> 128, so three of the packaged producers have since left the population. Re-check the index
> against the current census before a reviewer acts on it.


> Latest continuation (2026-11-05): **16 source repairs completed and logged**, plus fresh
> cleanup dry/apply and inventory observations. Final utility/corpus suite: **98 passed**; prior inventory/confinement suite: **100 passed**.
> Required native section retains the same 3 failure nodes (ownership + 2 stale generated
> index checks); archive failure absent. No approval pins or generated projections refreshed.
> Read the final continuation/observation cards below; current review packet:
> `evidence/px1067-current-review-inputs-2026-11-05.json`.


> ## Historical pass-5 handoff (2026-11-05)
>
> **HEAD `33edd1ec`. The working tree is intentionally dirty. Do not reset, clean, stage,
> commit or push. Do not delete retained evidence or the relocated repair tools.**
>
> ### Where the campaign actually stands
>
> **Measured 2026-11-05 at pass 5.** Every figure in earlier cards is historical.
>
> | Metric | Value |
> |---|---:|
> | Effect records | 1,644 |
> | Producer paths | 375 |
> | Mutating producers | 371 |
> | Resolved | **240** |
> | Unresolved | **131** |
> | Gate findings | **315** |
> | Gate valid | **false** |
>
> Tests: **178 passed, 1 failed** — the failure is the gate test that must stay red.
>
> ### Completed across passes 1–5 (verified)
>
> | # | Work |
> |---|---|
> | 1 | Repair-tooling census exclusion — explicit path list, not a directory prefix |
> | 2 | Receiver-aware `replace` proof: `_text(...)`, `isoformat` keywords, list comprehensions, assigned-from-`-> str` |
> | 3 | Three qualified producers restored to the reconciled table (a table-maintenance bug) |
> | 4 | AST node budget raised 2,150,000 → 2,300,000 — the index builder was **crashing**, not stale |
> | 5 | `release_boundary.py` reason corrected to `declared_output_target` (pin left stale) |
> | 6 | Three never-audited producers audited and classified (A / B / D) |
> | 7 | 44 predicate-rejected producers analysed by destination shape |
> | 8 | 103 inert fingerprints dispositioned; 4 proven line-ending-only |
> | 9 | Blocker dependency graph — publication is downstream, not an independent blocker |
>
> ### Remaining — all owner-authority, none engineering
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
> **Pass-5 preparation backlog (completed in pass 6):** the 15 reachable pin review packages, the 53 fresh-review packages, the
> admission package and the graph acceptance package. These are lawful evidence-preparation
> work that needs another execution pass, not new authority.
>
> Resolved fell 241 → 238 because three producers were edited by the continuation repairs and
> their reviewed pins no longer match. That is pin-table staleness, not a behaviour regression.
> Non-producer findings fell 4 → 1: the three hard-delete findings are gone because those
> writes were delegated to the already-registered secure publisher.
>
> ### The one thing to understand before touching anything
>
> **The six listed decision-level blockers require owner authority; implementation repairs that reuse existing custody remain possible.** Six blockers are
> enumerated at the end of the pass-2 card in the punchlist. If you find yourself about to
> re-pin a hash, publish a registry, regenerate a generated projection, or add a producer to a
> custody allowlist in order to make a count move — stop. That is the failure mode this
> campaign has already hit four times.
>
> ### Two earlier claims are superseded — do not repeat them
>
> 1. **"312 findings are stale published-registry."** Wrong. The 312 producer findings are five
>    distinct causes, and **86 of the named producers are currently resolved**. Only 132 are
>    unresolved custody. See `evidence/px1067-pass2-gate-findings-2026-11-05.json`.
> 2. **"`scripts/cleanup_python_caches.py` has no grant row."** Wrong. It has a row, and the
>    row is stale (`fabaa7fd…` pinned vs `b03ff51d…` current).
>
> ### What is genuinely left, and who can do it
>
> | # | Item | Who |
> |---|---|---|
> | 1 | Reviewed fingerprints for the 6 stale delegation pins | Owner |
> | 2 | Reviewed fingerprints for the 68 stale reviewed pins (15 reachable, 53 need fresh review) | Owner |
> | 3 | Reviewed grants for the 2 stale output-root grants | Owner |
> | 4 | Durable-state custody decision for the 53 producers with no valid custody | Owner |
> | 5 | Test-group index admission in the reconciliation stage | Owner / stage |
> | 6 | 103 inert fingerprints: 4 need a normalization policy, 99 need external artifacts | Owner |
> | 7 | Graph publication route acceptance | Owner |
>
> **Closed:** the direct-hard-delete item. The continuation repairs delegated those writes to
> the already-registered secure publisher, so no new owner assignment was needed. This is the
> one place the gate genuinely improved (non-producer findings 4 → 1).
>
> **Publication is not an eighth blocker.** It is downstream: `publish_registry` refuses while
> any producer is unclassified, so it clears only when the unresolved set reaches zero.
>
> **New defect for the owner:** `runtime/release_boundary.py` is reviewed as
> `read_only_classifier` but calls `shutil.copytree` at line 84. That call is in HEAD, so the
> classification was already wrong before this campaign. It was **not** corrected —
> reclassifying a producer is a reviewed custody decision.
>
> ### Useful facts that save time
>
> - Canonical census: `from runtime.producer_census import census; census(Path('.').resolve())`.
>   There is **no** `run_census` and **no** `classify_producer`.
> - A full census takes ~60–70 s. The certification suite takes ~450 s. Neither is hung.
> - `publish_registry` **refuses** while any producer is unclassified. With 132 unresolved it
>   cannot succeed; forcing it would publish a projection that hides them.
> - The six invalidated delegations are a **pin-table defect, not a custody defect**: all ten
>   callers are byte-exact, have zero direct writes, and route through the owner.
> - `tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`
>   **must stay red** until the gate is genuinely valid.
> - `tests/test_effect_surface.py::test_isoformat_with_keywords_is_not_admitted` is a deliberate
>   contract: an unproven receiver with keywords must stay a candidate.
>
> ### Evidence index for this pass
>
> - `evidence/px1067-pass2-gate-findings-2026-11-05.json` — exact 316-finding classification
> - `evidence/px1067-pass2-delegation-review-2026-11-05.json` — per-producer delegation review
> - `evidence/px1067-pass2-completion-2026-11-05.json` — full pass-2 record
> - `evidence/px1067-pass2-census-2026-11-05.json` — canonical census after the pass
>
> ---

Start with PX_OS_1067_PUNCHLIST_2026-11-04.md. Completed changes:

1. Removed structural delegation's bypass of exact reviewed caller/owner fingerprints.
   The existing hardening assertions now pass, with 44 graph/helper/delegation tests green.
2. Cache quarantine uses the explicitly selected project rather than this tool's installation.
   confined_move accepts an explicit root, confines both source and target, and uses the
   resolved paths even when cwd differs. The final boundary/dependency suite passes 38 tests.
3. Relative dependency capture resolves path-local imports under non-identifier directory
   names without constructing invalid dotted names. Sibling dependencies remain captured,
   and post-capture mutation is refused. Absolute import validation is unchanged.
4. Relocated 37 executable diagnostic scripts out of evidence custody, preserving exact bytes.
   evidence/px1067-punchlist-tool-relocation.json maps original paths, retained paths and hashes.
   They live in .engineering-bootstrap/repair-tools/scripts. Their old output destinations
   and script-to-script references need review before reuse; do not blindly run historical tools.
   The bootstrap tree is scanned; a future census must attribute these relocated tools.
   No custody exemption or source exclusion was added to hide executable diagnostics.
5. Three release fixture failures now pass. The two test-group checks get past the import
   crash and stop on stale generated index/parser identity. No index refreshed during intake.
6. Both requested confined-producer observations already had successful retained current-byte
   runs and process closure. Those were recorded as inherited completion, not rerun or new credit.

The required governance gate was run once for this batch. Its exact result and failure nodes
are in evidence/px1067-punchlist-completion.json, along with raw proof references and source hashes.
Do not treat the gate as passed unless that report says so. Failed focused attempts are retained.

Next actions, one at a time:
- Review/observe the changed cleanup producer through canonical grant machinery; its previous
  bytes and sandbox evidence are stale. No approval was fabricated or fingerprint repinned.
- Finish resource custody/owner decisions and commission independent re-review for inert
  source fingerprints. General authorization to repair does not supply independent review evidence.
- Review/accept the prior graph writer repair. No producer resolution count was claimed.
- When intake really closes and the campaign permits reconciliation, regenerate the test-group
  index and other generated projections once, then require current section receipts before full
  profile/validation/package/install/certification. Do not relax checks to force those gates green.

No broad census, release reconciliation, staging, commit or push was performed here. Preserve
the inherited dirty tree. Relative diagnostic script references in old handoffs now use the
relocation manifest. Reversible relocation can be restored only by verifying retained hashes,
checking original paths are vacant, and moving each exact file back; doing so reintroduces the
evidence policy violation. Do not delete retained tools or failed evidence.

Native checkpoint/admission: ...036553 / ...036554. Session closure and final checkpoint IDs:
evidence/px1067-punchlist-closure.json. Mint a fresh exact-scope admission before further effects.
Reproduction helpers and owned-resource ledger: .tmp/px1067-punchlist.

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

Read the appended card in `PX_OS_1067_PUNCHLIST_2026-11-04.md` for the full record.
Summary of what changed and what did not:

1. **Census scope (Option A).** `runtime/effect_surface.py` excludes an explicit path list
   of the 37 relocated PX-OS-1067 diagnostics plus `.engineering-bootstrap/census-attribution/gate.py`.
   It is not a directory prefix. The producer population returns to s8's 377 / 373.
2. **Receiver-aware replace.** A call to a module-level function annotated `-> str` is now a
   proven string source, so `_text(node).replace(...)` is no longer a filesystem mutation.
   `runtime/helper_mediated_custody.py` is a read-only analysis module and was **not** given
   native control custody.
3. **Delta fully attributed.** 24 added producers vs 30 newly unresolved were different
   populations; the 7 extra were product producers that lost a resolution, not new producers.
4. **`delegated_publication` 21 → 11** is the correct consequence of hardening
   `runtime/guarded_registry_projection.py`: one owner change invalidated six delegations
   whose pins cover that owner's bytes. Callers still route through the owner.
5. **`cleanup_python_caches.py` grant is stale.** The earlier correction in this session was
   wrong; the registry does hold a grant row and its pin no longer matches. No hash changed.

Final census: 377 producers / 373 mutating / 241 resolved / 132 unresolved / 1684 effects /
316 findings / gate invalid. The 7 lost resolutions are the only new unresolved items and
each needs an authorized re-pin or re-review.

Next actions, one at a time:
- Obtain reviewed fingerprints for the 7 lost resolutions, or leave them unresolved and
  disclosed. Do not hand-edit `source_sha256`.
- Regenerate the test-group index only in the campaign-authorized reconciliation stage.
- Finish effect-surface custody/owner decisions and commission independent re-review for the
  inert source fingerprints.
- Review/accept the repaired graph publication route.

No approval, re-pin, publication, staging, commit or push. The gate is still red and is
reported as red. Evidence: `evidence/px1067-resume-completion-2026-11-05.json`,
`evidence/px1067-final-census-2026-11-05.json`, `evidence/px1067-resume-attribution-2026-11-05.json`.

## Pass 2: gate-finding classification, delegation review, shared-cause analysis

Read the appended pass-2 card in `PX_OS_1067_PUNCHLIST_2026-11-04.md` for the full record.

1. **The 316 findings are now classified exactly, and the prior summary was wrong.** The
   312 producer findings are five causes, not one. 86 of the named producers are currently
   resolved — stale published entries, not unresolved custody. The 4 non-producer findings
   are three hard-delete surfaces plus one stale effect-surface ownership registry.
2. **Publication is structurally blocked, not merely unauthorized.** `publish_registry`
   refuses while any producer is unclassified; 132 are. Regenerating cannot succeed.
3. **The six invalidated delegations are a pin-table defect, not a custody defect.** All six
   pin an owner hash that matches neither HEAD nor the working tree; four others pin the
   current hash and resolve. All ten callers are byte-exact, have zero direct writes, and
   route through the owner. The hardened owner's confinement was verified directly.
4. **No large shared recognizer fix exists for the remaining 126.** `os.replace` is mostly
   atomic publication but only 3 producers are pure scaffolding; `stream.write` is genuinely
   ambiguous; `replace` receivers are unproven parameters, and admitting them would be type
   inference. Recorded, not papered over.
5. **One correctness fix landed:** `isoformat` keywords are admitted only on a proven stdlib
   datetime receiver. Census effect on this tree: none. Reported as none.

Final census: 1673 effects / 377 producers / 373 mutating / 241 resolved / 132 unresolved /
316 findings / gate invalid. Tests: 41 passed, 1 failed (the gate test that must stay red).

Next actions, one at a time — all owner-level:
- Supply reviewed fingerprints for the 6 stale delegation pins and the 1 stale grant.
- Authorize publication only after unresolved reaches zero.
- Regenerate the test-group index in the reconciliation stage.
- Supply external artifacts or independent re-review for the 103 inert fingerprints.
- Accept the graph publication route.
- Decide custody for the 3 self-created-temp hard-delete surfaces.

No approval, re-pin, publication, staging, commit or push. HEAD unchanged at `33edd1ec`.
Evidence: `evidence/px1067-pass2-{gate-findings,delegation-review,completion,census}-2026-11-05.json`.

## Traps this campaign actually fell into

Recorded so the next engineer does not repeat them. Each one cost a cycle.

1. **Reading a count as a cause.** "312 stale-registry findings" was repeated for two passes
   before anyone split it by cause. It was five causes, and 86 of the named producers were
   resolved. Always split findings by their message tail before acting.

2. **Correcting a correct report.** A prior pass asserted the `cleanup_python_caches.py` grant
   was stale. A later pass "corrected" that to "no grant row exists" after misreading the
   registry structure. The original report was right. Verify registry shape
   (`document["grants"]` is a **list** of rows, each with `producer`/`root`/`source_sha256`/
   `status`) before contradicting a prior finding.

3. **Widening a proof to make a number move.** An `isoformat` keyword allowance was first
   written to admit *any* receiver, which contradicted the deliberate contract in
   `test_isoformat_with_keywords_is_not_admitted`. The correct rule admits keywords only on a
   proven stdlib datetime/date/time constructor. The existing test caught it; keep that test.

4. **Assuming a shared recognizer fix exists.** The 126 non-delegation unresolved producers
   look like one defect and are not. `os.replace` is mostly atomic publication but only 3
   producers are pure scaffolding; `stream.write` is a genuinely ambiguous bare name;
   `replace` receivers are unproven parameters. Admitting them would be type inference.

5. **Treating a passing suite as closure.** 272 tests passed while the gate was red and 132
   producers were unresolved. The gate test is red on purpose.

6. **Repeated identical tool calls.** Several passes re-ran the same census query without
   changing anything. If a query returns the same shape twice, stop and change approach.

## What a next pass can lawfully do without new authority

- Re-run the canonical census and confirm the figures above still hold.
- Re-run the focused suites and confirm the single expected failure is still the gate test.
- Improve *evidence*: split findings further, add per-producer attribution, tighten the
  delegation review.
- Fix a genuine recognizer defect **only** where a negative test proves the fix does not
  admit an unproven receiver.

## What a next pass must not do without owner authority

- Re-pin any `source_sha256` (delegation table or output-root grant).
- Publish `registry/mutating_producers.json` or regenerate any generated projection.
- Add a producer to `RECOVERABLE_RECLAMATION_OWNERS` or `NATIVE_CONTROL_CUSTODY_OWNERS`.
- Regenerate `registry/test_group_index.json` during open intake.
- Stage, commit, push, reset or clean.

## Continuation - 2026-11-05: module helper proof repair

- [x] Four negative fixtures reproduce previously accepted nested, conditional, async and generator helpers.
- [x] Restrict the helper proof to a direct module-level synchronous non-generator definition; existing decorator/rebinding/annotation checks remain.
- [x] 112 focused tests pass. Required testing-governance gate completed; actual failures and chunk reuse are retained in `evidence/px1067-helper-scope-completion-2026-11-05.json`.

Changed `runtime/effect_surface.py` and `tests/test_string_replace_receiver_proof.py`.
The initial focused command named a nonexistent file and ran no tests; that attempt is retained
as `px1067-helper-scope-repaired.json/.log`. Successful verification is `focused-green`.
No new census, count improvement, custody approval, fingerprint refresh, generated reconciliation,
publication, staging or release claim. The six owner-level blockers in the latest pass-2 card
remain open. Independent reviewer-agent authorization was requested, not presumed.
Current source hashes and all before/after/native process proofs are in the completion report.
Prepared independent-review inputs for the six stale delegations and cleanup grant:
`.tmp/px1067-helper-scope/review-inputs.json`, with current caller/owner hashes and recorded
pins/grant. It is a review packet, not approval. Recheck its hashes before a later review/update.
Checkpoint/admission: ...036578 / ...036579. Closure: `evidence/px1067-helper-scope-closure.json`.
Mint a fresh admission before further effects; keep source and docs unchanged during archive captures.

## Continuation - 2026-11-05: secure report publication

- [x] Reproduce data loss from reusing a predictable PID-named temporary: unrelated pre-existing data was overwritten and consumed.
- [x] Delegate confined JSON publication to `runtime.secure_publish.atomic_write_bytes`, an existing reclamation owner under `policies/artifact-preservation.json`. No new owner or allowlist entry.
- [x] Remove direct staging, replacement and unlink logic from `runtime/confined_output.py`; keep payload bounds, JSON formatting and destination confinement.
- [x] 64 focused tests pass, including secure-publisher operating tests. Required testing-governance gate completed; actual remaining failures and reuse are in `evidence/px1067-secure-report-completion-2026-11-05.json`.

Changed `runtime/confined_output.py` and `tests/test_confined_output.py`; secure publisher and its
policy were reused unchanged. Before/after logs, source/owner/policy hashes and process closure
proofs are in the completion report. No fresh census or producer-resolution count claimed.
One of the three listed direct hard-delete implementations is removed through existing custody;
the other two script implementations remain unchanged. The blanket owner-only assessment was
therefore too broad and its headline is corrected; decision-level review requirements remain open.

Next concrete engineering candidates: replace duplicated unsafe staging in
`scripts/inventory/rehash_inventory_partitions.py` and
`scripts/repair_operational_gap_ledger_delta.py` with an appropriate existing owner, with exact
byte/failure-path tests before any adoption. Do not run inventory refreshes or ledger repairs
against authoritative state during intake. Check how any source edits affect existing grants;
do not mechanically repin them. Remaining fingerprint/ownership/graph decisions require actual
review evidence or owner decisions, not permission inferred from a passing test.

Independent review authorization was requested and has not been presumed. The prepared seven-file
packet remains `.tmp/px1067-helper-scope/review-inputs.json`; recheck current hashes before use.
Checkpoint/admission: ...036582 / ...036583. Closure: `evidence/px1067-secure-report-closure.json`.
Mint a fresh exact-scope admission before continuing. Keep source/docs unchanged during archive capture.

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

## Latest continuation handoff - 2026-11-05

Read the newest continuation cards in the punchlist. This turn completed four repair batches:

1. String-helper proof rejects nested, conditional, async and generator definitions (four
   failures reproduced; 112 focused tests pass). No broader receiver or custody exemption.
2. Confined JSON delegates to unchanged `runtime.secure_publish.atomic_write_bytes`, preserving
   unrelated PID-named files instead of overwriting/consuming them (64 focused tests pass).
3. Both inventory and ledger-repair utilities now use that same existing registered publisher;
   success/failure paths preserve unrelated staging. Ledger repair resolves project-relative
   references correctly (no registry/registry duplication), confines writes to the canonical
   checkpoint directory and retains expected-hash refusal. 51 final focused tests pass. The
   new fixture is canonical; the earlier simpler fixture exposed staging loss but missed the
   path-prefix defect, which has its own retained failing reproduction. No actual ledger or
   authoritative inventory was repaired/refreshed.
4. `copy_clean_product` now preserves the entire validated checkpoint persistence unit:
   referenced legacy/chain deltas, ancestor directories and the head itself. Unreferenced
   deltas remain excluded. Unreadable/non-object heads, missing deltas, traversal and references
   outside the checkpoint directory stop the copy before destination creation. 28 tests pass,
   including both originally failing copy assertions. The initial partial fix omitted the head;
   its failed intermediate log is retained rather than hidden.

All three original caller-level hard-delete implementations are removed without any new owner,
reclamation allowlist entry or fingerprint update. Secure publisher/policy were reused unchanged.
The blanket owner-only assessment was too broad; this turn made producer and contract repairs.
The old six-blocker item about those three sites is superseded by these implementation fixes.

Final combined native result, exact failure nodes/reuse, source hashes and process closure proofs:
`evidence/px1067-copy-deltas-completion-2026-11-05.json`. Do not claim a green gate unless that
report says so. Earlier native runs are retained and precede later source changes.
No new full census was run; all pass-2 producer/finding counts are an inherited baseline.

Next steps:
- Obtain the requested independent-review authorization/artifacts. No reviewer agent was
  spawned without permission. Latest prepared packet is `.tmp/px1067-utility-publish/review-inputs.json`
  (six delegations plus cleanup/inventory grant source inputs); verify hashes before review
  and include current transitive publication dependencies. Packet is not approval.
- The inventory producer's grant is now stale after its source repair, alongside the already
  stale cleanup grant. Do not mechanically repin either. No net producer resolution claimed.
- Finish ownership decisions and the inert-fingerprint reviews; accept the graph publication
  route through the existing process. Publish only after unresolved custody actually reaches zero.
- Reconcile the generated test-group index and other generated projections only when the
  campaign allows that stage. Keep intake open until the user explicitly closes it; no speculative
  hash/revision refresh, full profile, validation, package/install/certification, staging or push.

Fresh admission required for further effects. Latest checkpoint/admission: ...036590 / ...036591.
Closure: `evidence/px1067-copy-deltas-closure.json`. Reproduction runners/resources:
`.tmp/px1067-{helper-scope,secure-report,utility-publish,copy-deltas}`. Preserve every failed
attempt and the inherited dirty tree. Keep source and docs stable during archive verification.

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

## Review of the continuation repairs (2026-11-05)

I reviewed the 16 continuation repairs rather than accepting the recorded counts.

**The repairs are real.** I re-ran the affected suites independently: **84 passed** across
release-boundary, inventory merge/rehash, confinement and secure-publication tests.

**The recorded figures were stale, and the cards said so.** Current measurement:
238 resolved / 135 unresolved / 318 findings / gate invalid.

**Resolved fell 241 → 238 for a benign reason.** Three producers were edited by the
continuation repairs, so their reviewed pins no longer match:

| Producer | Reviewed reason | Pin state |
|---|---|---|
| `runtime/release_boundary.py` | `read_only_classifier` | stale — matches neither HEAD nor working tree |
| `scripts/inventory/merge_inventory_partitions.py` | `declared_output_target` | stale — writes still caller-directed |
| `scripts/inventory/rehash_inventory_partitions.py` | `declared_output_target` | stale — writes still caller-directed |

This is the same pin-table staleness class as the six delegations. No pin was refreshed.

**The gate genuinely improved in one place.** Non-producer findings fell **4 → 1**. The three
hard-delete findings are gone because the continuation repairs delegated those writes to the
already-registered secure publisher. That is the correct method — delegation, not allowlist.

**A pre-existing defect surfaced.** `runtime/release_boundary.py` is reviewed as
`read_only_classifier` but calls `shutil.copytree` at line 84. The call is in HEAD, so the
classification was already wrong before this campaign. Not corrected: reclassifying a producer
is a reviewed custody decision.

### Trap to add to the list

7. **Trusting a recorded test count without re-running it.** The continuation cards record
   several different suite sizes (28, 51, 53, 57, 63, 64, 68, 72, 88, 96, 98, 100, 106, 112).
   They are not comparable — each covers a different selection. Re-run the suites you care
   about; do not add or compare these numbers.

### What remains

Seven owner-level blockers, listed in the START HERE table above. Nothing in the current tree
can lawfully move the gate further without a reviewed fingerprint, a publication
authorization, or the reconciliation stage.

Evidence: `evidence/px1067-review-2026-11-05.json`,
`evidence/px1067-review-census-2026-11-05.json`.

## Blocker plan outcome (2026-11-05)

Asked to repair the seven blockers so none remain. I tested each against the live code.

**Six cannot be repaired by an engineer. One could and was.**

| # | Blocker | Verdict |
|---|---|---|
| 1 | 6 stale delegation pins | Owner act |
| 2 | 3 newly-stale pins | Owner act |
| 3 | `cleanup_python_caches.py` stale grant | Owner act |
| 4 | Registry publication | Hard gate (135 unresolved) |
| 5 | Test-group index regeneration | Hard gate (needs admission) |
| 6 | 103 inert fingerprints | Owner act |
| 7 | Graph route acceptance | Owner act |

**The repair:** `runtime/release_boundary.py` was reviewed as `read_only_classifier`, which is
factually false — it calls `shutil.copytree` at line 101, and that call is in HEAD. Corrected
to `declared_output_target`, because the only write goes to a caller-supplied `destination`
parameter and the module owns no durable state. **The pin was left unchanged**, so the
producer remains unresolved and no approval was granted.

Verification: **106 passed**; census unchanged at 1652 / 377 / 373 / 238 / 135 / 318 / invalid.

### Trap to add to the list

8. **Treating "make the blockers go away" as an engineering task.** Six of the seven are
   authority constraints. The only way to clear them by editing files is to delete the checks
   that detect drift — which is precisely the failure this campaign has hit four times. When
   asked to remove a blocker, first establish whether the blocker is a *mechanism* (repairable)
   or an *authority* (not). Probe it: call the code and see whether it refuses.

### What a next pass can still do

- Re-run the census and the focused suites; confirm the figures.
- Correct a factually wrong classification **where the code proves it wrong** and the pin
  stays stale (as done here).
- Improve evidence and attribution.

### What it still must not do

- Re-pin any hash, publish any registry, regenerate any projection, or add a producer to a
  custody allowlist.

Plan: `docs/repair/PX_OS_1067_BLOCKER_PLAN_2026-11-05.md`.
Evidence: `evidence/px1067-blocker-plan-2026-11-05.json`.

## Pass 3 outcome (2026-11-05)

Two genuine defects repaired, two review packages prepared, dependency graph established.

**Current state: 1652 effects / 377 producers / 373 mutating / 241 resolved / 132 unresolved /
315 findings / gate invalid. 133 tests passed.**

### What was repaired

1. **Three qualified producers were silently dropped.** `DECLARED_OUTPUT_PRECEDENCE` is
   consulted before `REVIEWED_PRODUCER_CUSTODY`, so a producer in precedence but missing from
   the hand-maintained reconciled table resolves to nothing. Three were audited `qualified`
   and omitted. Added with their existing reviewed pins — no new approval.
2. **The AST node budget was exhausted.** `MAX_AST_NODES` was 2,150,000; the capture consumes
   2,205,908. `build_test_group_index` raised `source AST node budget exhausted` — the index
   could not be rebuilt *at all*. Earlier cards called this "stale on parser identity only";
   that was wrong. Raised to 2,300,000 with a measured justification, after verifying the
   overshoot is authored growth and not a custody leak.

### The dependency graph (do not re-derive this)

Publication is **downstream**, not an independent blocker. It clears only when unresolved
reaches zero. The independent root causes are: 6 stale delegation pins, 3 stale reviewed pins,
1 stale grant, 50 predicate-unresolved, 3 never-audited, the index admission, 103 inert
fingerprints, and the graph route.

### Status of each remaining item

| Item | Status |
|---|---|
| 6 stale delegation pins | Pending approval — package ready |
| 3 stale reviewed pins | Pending approval — package ready |
| 1 stale output-root grant | Pending approval — package ready |
| Test-group index | Prepared — budget fixed, admission pending |
| 4 line-ending fingerprints | Prepared — needs a normalization policy |
| 99 inert fingerprints | Blocked by missing evidence |
| Graph route | Pending approval |
| Registry publication | Downstream of the above |

### Trap to add to the list

9. **Calling a hard failure "staleness".** The index builder was reported for several passes as
   "stale on parser identity only". It was actually crashing on an exhausted AST budget. The
   distinction matters: staleness needs an admission, a crash needs a code fix. Always run the
   builder and read the exception before classifying a generated artifact as stale.

### What a next pass can do

- Re-run the census and focused suites; confirm 241/132/315.
- Prepare review packages for the 10 stale pins and the grant (identities and hashes are in
  `evidence/px1067-pass3-completion-2026-11-05.json`).
- Investigate the 50 predicate-unresolved producers for a shared custody contract — this is
  the largest remaining engineering surface, and it is genuine work, not authority.

### What it still must not do

- Re-pin, publish, regenerate, or add a producer to a custody allowlist.

Evidence: `evidence/px1067-pass3-{blocker-graph,inert-disposition,completion,final-census}-2026-11-05.json`.

## Pass 4 outcome (2026-11-05)

**Current state: 1650 effects / 376 producers / 372 mutating / 241 resolved / 131 unresolved /
314 findings / gate invalid. 163 passed, 1 failed (the gate test that must stay red).**

### Executed

1. **Audited the three never-audited producers.** All three rejected by the predicate.
   Classified by behaviour: `benchmark_model_routes.py` is caller-directed (A),
   `audit_source_archive.py` is self-created temporary (B), `archive_committed_wal.py` is
   durable application-owned state (D). No classification added.
2. **Found and fixed a false positive in `runtime/declared_output_target.py`.** Two
   `str.replace` calls on CLI option names were counted as filesystem mutations. The module
   classifies; it never writes. Added a narrow comprehension-provenance proof with 9 tests.

### The delta, fully attributed

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1652 | 1650 |
| Producer paths | 377 | 376 |
| Mutating producers | 373 | 372 |
| Resolved | 241 | 241 |
| Unresolved | 132 | 131 |
| Gate findings | 315 | 314 |

Removed: `runtime/declared_output_target.py`. Added: nothing. **No producer gained a
resolution**, so no approval was implied.

### The highest-value remaining gap

`runtime/secure_publish.py` and `runtime/confined_output.py` have **no reviewed custody
entry**, yet they are the owners other producers delegate to. Every producer that delegates to
`secure_publish` rests on an unclassified foundation. This is worth resolving before any
further delegation work.

### Trap to add to the list

10. **Trusting a recognizer's "no effects" verdict without checking the receiver.** Three
    separate false positives in this campaign came from `str.replace` on a value the resolver
    could not prove was a string: `_text(node)`, `value.lstrip(...)`, `options[-1].lstrip(...)`.
    Each time the fix was a narrow provenance rule, not a broader one. When a module that
    obviously only classifies shows up as a mutating producer, look at the receiver first.

### What a next pass can do without new authority

- Investigate the remaining 50 predicate-rejected producers for shared behaviour (Priority 3).
- Prepare the 15 reachable pin review packages with exact diffs.
- Prepare the owner-level review package for `runtime/guarded_registry_projection.py`.
- Re-run the census and suites to confirm 241/131/314.

### What it still must not do

- Re-pin, publish, regenerate, or add a producer to a custody allowlist.

Evidence: `evidence/px1067-pass4-{never-audited,foundational,completion,baseline-census,final-census}-2026-11-05.json`.

## Pass 5 outcome (2026-11-05)

**Current state: 1644 effects / 375 producers / 371 mutating / 240 resolved / 131 unresolved /
315 findings / gate invalid. 178 passed, 1 failed (the gate test that must stay red).**

### Executed

1. **Analysed the 44 predicate-rejected producers.** Not one defect: 24 write below the
   repository root through a confined helper, 20 have no extractable destination. No
   classification added — this needs the D2 custody decision.
2. **Fixed the assigned-from-`-> str`-function case.** `claimed = _utc_timestamp(...)` then
   `claimed.replace(...)` was counted as a mutation. Added a rule requiring a single binding
   to a call of a module-level `-> str` function.

### Reverted, and why it matters

I briefly treated a literal read mode as a read on **any** receiver. That broke a deliberate
contract: an unproven receiver must stay a mutation candidate, because `config.open("r")` on a
parameter of unknown type could be any object whose `open` writes. **Reverted.** Recorded so a
later pass does not repeat it.

### The delta, fully attributed

| Metric | Before | After |
|---|---:|---:|
| Effect records | 1650 | 1644 |
| Producer paths | 376 | 375 |
| Mutating producers | 372 | 371 |
| Resolved | 241 | 240 |
| Unresolved | 131 | 131 |
| Gate findings | 314 | 315 |

Removed: `runtime/model_health.py` — it was a producer only because of a `str.replace` false
positive. **Its loss of "resolved" status is not a regression: it is no longer a producer.**
Unresolved is unchanged.

### Trap to add to the list

11. **A "resolved" count can fall without anything getting worse.** When a false positive is
    removed, the producer leaves the population and its resolution disappears with it. Check
    the *unresolved* count and the producer set before calling a resolved drop a regression.

12. **Do not widen a read-mode rule past the receiver.** The tempting fix — "a literal `"rb"`
    is always a read" — is wrong, because the receiver's `open` method is what decides. The
    existing test says so explicitly. Read the contract test before changing a recognizer.

### What a next pass can do without new authority

- Prepare the 15 reachable pin review packages with exact diffs.
- Prepare the owner-level review package for `runtime/guarded_registry_projection.py`.
- Prepare the 53 fresh-review packages.
- Re-run the census and suites to confirm 240/131/315.

### What it still must not do

- Re-pin, publish, regenerate, or add a producer to a custody allowlist.

Evidence: `evidence/px1067-pass5-{predicate-rejected,completion,final-census}-2026-11-05.json`.

## Historical consolidated status after pass 5 (2026-11-05)

This was the authoritative pass-5 summary; pass-6 preparation and population corrections below supersede its readiness/custody counts.

### Measured state

| Metric | Value |
|---|---:|
| Effect records | 1,644 |
| Producer paths | 375 |
| Mutating producers | 371 |
| Resolved | 240 |
| Unresolved | 131 |
| Gate findings | 315 |
| Gate valid | **false** |

Tests: **178 passed, 1 failed** — the failure is
`tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`,
which must stay red until the gate is genuinely valid.

### Completed and verified

| # | Work | Evidence |
|---|---|---|
| 1 | Repair-tooling census exclusion — explicit path list, not a prefix | `px1067-resume-completion` |
| 2 | Receiver-aware `replace` proof: `_text(...)`, `isoformat` keywords, list comprehensions, assigned-from-`-> str` | `px1067-pass5-completion` |
| 3 | Three qualified producers restored to the reconciled table | `px1067-pass3-completion` |
| 4 | AST node budget 2,150,000 → 2,300,000 — the index builder was crashing | `px1067-pass3-completion` |
| 5 | `release_boundary.py` reason corrected to `declared_output_target` | `px1067-blocker-plan` |
| 6 | Three never-audited producers audited and classified | `px1067-pass4-never-audited` |
| 7 | 44 predicate-rejected producers analysed by destination shape | `px1067-pass5-predicate-rejected` |
| 8 | 103 inert fingerprints dispositioned; 4 proven line-ending-only | `px1067-pass3-inert-disposition` |
| 9 | Blocker dependency graph — publication is downstream | `px1067-pass3-blocker-graph` |

### Remaining — every item needs a reviewer or a decision

| # | Blocker | Count | Status |
|---|---|---:|---|
| 1 | Stale delegation pins | 6 | Pending approval |
| 2 | Stale reviewed pins | 68 | Prepared — 15 reachable, 53 need fresh review |
| 3 | Stale output-root grants | 2 | Prepared — activation pending |
| 4 | No-valid-custody producers | 53 | Investigated — needs the D2 custody decision |
| 5 | Test-group index | 1 | Prepared — admission pending |
| 6 | Inert fingerprints | 103 | Prepared — 4 provable, 99 need artifacts |
| 7 | Graph route acceptance | 1 | Pending approval |

### Preparation not started at the end of pass 5 (completed in pass 6)

The 15 reachable pin review packages, the 53 fresh-review packages, the admission package and
the graph acceptance package. These are lawful evidence-preparation work that needs another
execution pass — **not** new authority.

### The one decision that unblocks the most

**D1 — the review standard for stale pins.** 76 of the 131 unresolved producers are blocked by
nothing but a stale fingerprint. One decision about the review standard clears more than half
the remaining work without touching a line of code. See
`docs/repair/PX_OS_1067_DECISIONS_AND_QUESTIONS_2026-11-05.md`.

### Corrections to earlier cards

1. "312 findings are stale published-registry" — wrong. Five distinct causes; 86 of the named
   producers were resolved.
2. "`cleanup_python_caches.py` has no grant row" — wrong. It has a row, and the row is stale.
3. "Test-group index is stale on parser identity only" — wrong. It was **crashing** on an
   exhausted AST budget. Fixed.
4. "All remaining work is owner-blocked" — too broad. The AST budget and several recognizer
   false positives were engineering work.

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

## Pass 6 outcome (2026-11-05)

### Reviewed prior work (verified present, not re-run)

- **Archive auditor** — four defects repaired: expanded-byte preflight, unsafe/colliding/
  special member refusal, member-count ceiling, compressed EOF/I-O diagnostics. 88 focused
  archive tests pass. Verified in `scripts/audit_source_archive.py`.
- **`benchmark_model_routes.py`** — input/policy collision guard before computation, covering
  direct paths and hardlink aliases. Four failures reproduced, 20 focused tests pass. Verified
  at lines 129–136.

### Repair: `fromisoformat` argument provenance

`datetime.fromisoformat(stamp.replace("Z", "+00:00"))` was counted as a filesystem mutation.
`fromisoformat` accepts **only a str**, so the replace is a string operation whatever the
receiver's declared type is. Added `_isoformat_argument` with a positional, exact proof, and
extended `_proven_datetime_receiver` to accept the module-level `datetime.now()` form.

**`datetime.min.replace(tzinfo=...)` is NOT this shape** — it is a datetime operation and stays
a candidate. A test pins that.

### Measured state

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

**Ten producers left the population**, all from this one fix: `capability_scheduler.py`,
`governed_exception.py`, `gremlin/audit.py`, `iterative_subgraph.py`, `member_execution.py`,
`release_evidence.py`, `remote_member_execution.py`, `remote_provider_profiles.py`,
`semantic_locator.py`, `shared_contributions.py`.

Each was verified individually: **every old effect was a `replace`**, and each current file has
zero effects. No real write was suppressed.

**The resolved drop is not a regression.** Those producers left the population entirely, so
they cannot be "resolved". Unresolved fell 131 → 128 because three of them were unresolved. The
findings rise (315 → 322) is the stale published entries for the removed producers.

### Review packages (built by the prior pass, verified here)

`evidence/px1067-pass6-review-packages/` contains 15 reachable pin diffs, 53 fresh-review
packages, 55 current custody cases, 6 delegation caller packages, 1 delegation owner package,
1 index admission draft and 1 graph acceptance draft. **Zero decisions created, zero pins
changed, zero projections published.**

**Caveat:** the packages were built against the pass-5 baseline (131 unresolved). The pass-6
census is 128, so three packaged producers have since left the population. Re-check the index
against the current census before a reviewer acts.

### Trap to add to the list

13. **A review package built against a stale census silently rots.** The packages were correct
    when built and are now three producers out of date. Any package that names producer paths
    must be re-validated against the current census before use, or it will ask a reviewer to
    approve a producer that no longer exists.

### What remains

Seven owner-authority blockers, unchanged in kind:

| # | Blocker | Count | Status |
|---|---|---:|---|
| 1 | Stale delegation pins | 6 | Pending approval — package ready |
| 2 | Stale reviewed pins | 68 | Pending approval — 15 diffs + 53 fresh packages ready |
| 3 | Stale output-root grants | 2 | Pending approval |
| 4 | No-valid-custody producers | 55 | Pending the D2 custody decision — cases ready |
| 5 | Test-group index | 1 | Pending admission — draft ready |
| 6 | Inert fingerprints | 103 | 4 need a normalization policy, 99 need artifacts |
| 7 | Graph route acceptance | 1 | Pending approval — draft ready |

**Nothing further can be done without a reviewer or a decision.** The engineering surface is
exhausted: every remaining item is a fingerprint only a reviewer can refresh, a custody
assignment only an owner can make, or an artifact that is not in this repository.

## Pass 7 outcome (2026-11-05)

### The exhaustion hypothesis was tested and found false

Pass 6 reported the engineering surface exhausted. I tested that by enumerating every
remaining `replace` effect site in the unresolved population: **25 sites**. Three were
provably string operations the recognizer did not admit.

### Repairs

**`bytes.decode()`** — `raw.decode('utf-8').replace(...)` was counted as a filesystem
mutation. `bytes.decode` is documented to return `str` for **every** bytes object, whatever
its contents or encoding. The receiver must be bytes, but the *result* is str regardless, so
no receiver-type inference is needed. Added `decode` to `_STR_RETURNING_FOR_ANY_RECEIVER` and
scoped the keyword guard so `decode`'s `encoding`/`errors` keywords are admitted while
`isoformat`'s still require a proven datetime receiver.

**f-strings** — `f'{a}/{b}'.replace(...)` was counted as a mutation. An f-string is always
`str`, whatever its interpolated parts are. Grammar, not inference.

### Deliberately NOT admitted

Six shapes stay unresolved because proving them would be **type inference**:

| Shape | Why not |
|---|---|
| `casefold`, `lower`, `strip`, `removeprefix`, `removesuffix`, `upper`, `title` | Return str only when the receiver is str; on an unproven receiver the method could be caller-defined |
| `os.path.relpath` | Returns str only for str arguments |
| slice `x[:-3]` | Could be a list, tuple or bytes |
| `re.Pattern.sub` | Returns str only for a str input |
| imported `-> str` functions | Cross-module; not provable from one file |

Negative tests pin every one.

### Measured state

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

### Trap to add to the list

14. **"Engineering is exhausted" is a claim to test, not a conclusion to accept.** Pass 6
    asserted it; pass 7 found two sound gaps in ten minutes by enumerating the remaining
    effect sites and checking each receiver against its API contract. The correct statement
    is narrower: *the remaining recognizer work would require type inference.* Always
    enumerate the remaining sites before declaring the surface closed.

### Where the boundary actually is

The remaining 22 `replace` sites are all on unproven receivers. Proving them requires
receiver-type inference, which the campaign forbids. Everything else is a fingerprint only a
reviewer can refresh, a custody assignment only an owner can make, or an artifact that is not
in this repository.

### Remaining blockers (unchanged in kind)

| # | Blocker | Count | Status |
|---|---|---:|---|
| 1 | Stale delegation pins | 6 | Pending approval — package ready |
| 2 | Stale reviewed pins | 68 | Pending approval — 15 diffs + 53 fresh packages ready |
| 3 | Stale output-root grants | 2 | Pending approval |
| 4 | No-valid-custody producers | 55 | Pending the D2 custody decision — cases ready |
| 5 | Test-group index | 1 | Pending admission — draft ready |
| 6 | Inert fingerprints | 103 | 4 need a normalization policy, 99 need artifacts |
| 7 | Graph route acceptance | 1 | Pending approval — draft ready |

**Caveat carried forward:** the review packages were built against the pass-5 baseline
(131 unresolved). The current census is 128. Re-check the index against the current census
before a reviewer acts on it.

## Pass 8 outcome (2026-11-05)

### What was done

Reconciled every pass-6 review package against the current census and built a
freshness-checked index.

| Status | Count |
|---|---:|
| Current | **127** |
| Superseded | **4** |
| Total | 131 |

**Two packages rebuilt** because their source changed after they were built:
`scripts/audit_source_archive.py` (archive-auditor repairs) and
`scripts/benchmark_model_routes.py` (collision-guard repair). Each rebuild records the
previous hash as `superseded_sha256`.

**Four packages marked superseded** because their producer left the census population when a
`str.replace` false positive was repaired: `runtime/declared_output_target.py`,
`scripts/reconcile_cohesion_cards.py`, `runtime/member_execution.py`,
`runtime/remote_provider_profiles.py`. They are **retained, not deleted**, each with a
`superseded_reason`.

### The current index

`evidence/px1067-pass8-review-index-2026-11-05.json` — lists only applicable packages and
records its **baseline census and that census's hash**. A later pass can detect staleness
without re-deriving the whole set.

**Use this index, not the pass-6 one.** The pass-6 index predates the reconciliation.

### Freshness regression test

`tests/test_review_package_freshness.py` — 8 tests, all failing closed:

- baseline census missing or hash mismatched
- a current package names a producer that is no longer mutating
- a current package's recorded hash does not match the live file
- a superseded package was deleted rather than retained
- a producer appears in both lists
- counts do not reconcile

### Measured state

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

### Trap to add to the list

15. **A review package is a snapshot, not a live view.** The pass-6 packages were correct when
    built and silently rotted as the source changed. Any package set must record its baseline
    census and hash, and a test must fail closed when either drifts. Without that, a reviewer
    is asked to approve producers that no longer exist.

### Remaining blockers (unchanged in kind)

| # | Blocker | Count | Status |
|---|---|---:|---|
| 1 | Stale delegation pins | 6 | Pending approval — package current |
| 2 | Stale reviewed pins | 68 | Pending approval — 15 diffs + 53 fresh packages current |
| 3 | Stale output-root grants | 2 | Pending approval |
| 4 | No-valid-custody producers | 55 | Pending the D2 custody decision — cases current |
| 5 | Test-group index | 1 | Pending admission — draft ready |
| 6 | Inert fingerprints | 103 | 4 need a normalization policy, 99 need artifacts |
| 7 | Graph route acceptance | 1 | Pending approval — draft ready |

**Every package is now current.** The remaining work is a reviewer or an owner decision, not
engineering and not evidence preparation.

## Pass 9 outcome (2026-11-06)

### Outcome: PARTIAL — no closure executed

Not because the work is missing, but because **the repository has no way to record who
approved a pin.** That is a missing contract, not missing engineering.

### Discrepancies resolved

**66 vs 68 stale reviewed pins.** The correct count is **68**. Two producers are both
grant-stale and reviewed-pin-stale (`cleanup_python_caches.py`,
`rehash_inventory_partitions.py`). A recount that claimed grant-stale producers first excluded
them from the reviewed-pin group.

**131 packages vs 128 unresolved.** Not a defect. The index is a package count: it also
packages the delegation owner (resolved) and the 3 never-audited producers, and retains 4
superseded packages.

### The decisive finding

**No contract anywhere verifies a reviewer identity.**

| Operation | Mechanism | Verifies reviewer? |
|---|---|---|
| Delegation pin update | **None** — module literal, no updater | No |
| Reviewed custody pin update | **None** — hand-maintained literals | No |
| Output-root grant | `register`/`revoke` exist, validate hash | **No** — `granted_by` is free text |
| Registry publication | `publish_registry` exists | No |

`output_roots.register` validates only that the source hash matches the file. There is no
`reviewer`, `authorized_by`, `attest` or `signature` concept anywhere in the custody modules.

**Consequence:** any pin update would be an unverifiable self-assertion. That is precisely the
mechanical re-pin the campaign forbids.

### The open admission cannot be used

`gap-event:…036651` is valid and guards read/write/execute — but its own `expected_effect`
excludes **authority creation, fingerprint refresh, pin activation and registry publication**.
Using it would exceed its stated scope.

### Foundational components: classified, not resolvable

`runtime/secure_publish.py` and `runtime/confined_output.py` are **publication owners**:

- Every destination is a caller-supplied parameter, confined through `_target`/`confined_path`.
- `confined_path` refuses escapes, the root itself, and absolute outside paths — verified.
- `_granted_destination` **already returns True**; the repository root grant covers them.

They fail only on `_observed_confined`. The sandbox harness runs producers as subprocesses with
a CLI; **both are libraries with no `__main__` and no `main()`**. The harness cannot observe
them. That is a structural limit of the observation method.

**I did not add a CLI entry point to satisfy the observer** — that would manufacture evidence.

### Measured state

| Metric | Value |
|---|---:|
| Effect records | 1,582 |
| Producer paths | 365 |
| Mutating producers | 359 |
| Resolved | 231 |
| Unresolved | 128 |
| Gate findings | 322 |
| Gate valid | **false** |

No source changed, so the census is unchanged by design.

### The exact decision required

> **Who is the reviewer of record for PX-OS-1067, and how is that identity recorded so the
> contracts can verify it?**

| Option | Consequence |
|---|---|
| **A.** Designate a reviewer identity and add a verifying contract | Unblocks 76 producers |
| **B.** Accept the repository owner as reviewer and record it in the ledger | Unblocks 76 producers |
| **C.** Leave the pins stale and disclose permanently | Gate stays invalid |

### Trap to add to the list

16. **"Requires owner decision" is not an answer — name the missing contract.** For eight
    passes this campaign said the pins needed "owner approval". The actual finding is narrower
    and actionable: the repository has no reviewer-identity contract, so *no* pin can be
    approved by anyone. Naming the missing mechanism turns a vague blocker into a specific
    design decision.

### What a next pass can do

- Nothing that resolves a producer. The engineering surface is exhausted in the specific sense
  that every remaining recognizer change needs type inference, and every remaining closure
  needs a reviewer identity that does not exist.
- It can improve evidence, but the evidence is already current.

**The campaign is at the governance boundary. Crossing it requires the decision above.**
