# Rev1.xx Day1 persisted mesh recovery handoff — 2026-10-30

This supersedes the recovery todo in `REV1XX_DAY1_MESH_OWNER_HANDOFF_2026-10-30.md`.
Read that file and `REV1XX_DAY1_HANDOFF_2026-10-30.md` for the other inherited work.

## Completed repair

Mesh calls now persist `dispatchMode=mesh` and `dispatchPending=true` through
TaskStore before any branch invocation, and await the persistence acknowledgement.
Cancellation retains the pending marker, even when run.status is cancelled. The
marker clears only after every branch promise has returned. A failure before that
join leaves it set; persistence errors continue to fail closed.

Restored pending runs require recovery regardless of status. Both controller entry
points and TaskStore.createRun block the entire task while that custody is unresolved,
so a new run or switching to single mode cannot bypass it. Dispatch kind is immutable;
ordinary updateRun cannot edit the pending marker. Mesh waiting runs require explicit
resume. A known new-format pre-dispatch image with no selected worker or pending
dispatch may explicitly resume safely.

Legacy images retain their original absence of the two fields. Running, waiting,
blocked, and cancelled legacy runs are conservatively quarantined because their
bytes cannot distinguish lost mesh ownership from a safe state. This intentionally
can block old settled cancellations until independently reconciled. No automatic
recovery clearance or data deletion was added. Worker-selected live runs remain
quarantined, including blocked ones. Partial field pairs fail snapshot parsing before
any save; both fields absent is the supported legacy form.

Compatibility: the existing local px.agent-run/1.0 contract accepts the pair as an
optional extension; new runs always emit both fields. Older strict readers reject
the extension. No generated schema or release version was refreshed during intake.
Do not assume an old extension can load newly authored snapshots; preserve exact
images and plan the release compatibility review before rollout.

Product changes are in contracts.js, taskStore.js and harnessController.js under
extension/src/agentHarness. Tests extend task-state-custody.test.js and
agent-service-model-selection.test.js. The controller and model-selection suite
already contained inherited dirty changes; retain them. HEAD `a4bddfdeec0e0d47a95546ebf1aba443e58be96b`;
nothing staged, committed, pushed, merged or deleted in this continuation.

## Verification

Focused tests: **51 passed, zero failures/skips**. This includes acknowledgement
ordering, refused persistence, immutable dispatch kind, cancellation settlement,
legacy repeated loads, partial malformed markers, safe pre-dispatch explicit resume,
and the prior task-wide owner fence.

Real cold-process proof uses DurableTaskState disk snapshots and registered
ProcessSupervisor-owned Node processes: one seed exits inside an invoked adapter;
two successive fresh processes reopen the same image (epochs 2 and 3). Both active
and cancelled-but-unreturned mesh cases are exercised. All four replayers reject
both entry modes with and without explicit runId, make zero provider calls, retain
one run and preserve quarantine across the second restart. Six separate processes
were observed, all supervised trees closed. The seed exits deliberately before
controller completion; this is a controlled host restart reproduction, not live
remote-provider or installed-system commissioning.

The corrected red proof against the old code fails both recovery assertions after
successful seed invocation. The initial first attempt failed only because its test
worker omitted bridge.lane; it is retained as an invalid fixture attempt, not causal
evidence. The first focused post-repair run also exposed the preceding fence test's
now-obsolete attempt to allocate a replacement mesh run: TaskStore now correctly
refuses that allocation. The test separately asserts the store refusal and then
checks explicit/current and new controller requests remain blocked. No safety
assertion was removed.

All six affected governed gates passed with execution_valid=true and **no reused
chunks** on fixed final source:

| Section | Fresh tests |
|---|---:|
| ui-event-integrity | 31 |
| agent-task-lifecycle | 49 |
| billing-settlement | 22 |
| agent-gateway-integration | 64 |
| agent-tool-authority | 67 |
| billing-accounting | 36 |

Evidence under docs/repair/evidence:
- day1-mesh-recovery-verification.json: exact source hashes, section receipts,
  verified raw-log hashes, owned closure and scope/compatibility limitations.
- resume10-day1-mesh-recovery-focused-sealed.json/.log: 51 passing focused tests.
- resume10-day1-mesh-recovery-<section>.json/.log: six governed section results.
- day1-mesh-cold-red-valid.json and resume10-day1-mesh-cold-red-valid.json/.log:
  the genuine red cold-process reproduction.
- day1-mesh-cold-sealed.json and resume10-day1-mesh-cold-sealed.json/.log:
  six final successful native cold processes with retained project images.
- day1-mesh_cold_phase.js.txt and day1-run_mesh_cold_proof.py.txt: inert exact
  reproduction helpers; executable originals are in .tmp/resume10.

Owned inner section workspaces were reclaimed through native receipts. Retention
required outer proof workspaces and nested cold-image workspaces remain registered;
do not delete them. No process was left running by these proofs.

## Remaining work and next steps

1. Provider/host recovery commissioning and explicit independently verified custody
   resolution remain open. This patch quarantines unresolved dispatch; it does not
   prove remote termination or add an operator resume/reconcile workflow. Inspect
   registerAgentConsole.js persistence adoption and legacyTaskMigration.js integration
   before treating the extension as using the durable owner on every installed path.
   Keep the recovered task blocked until a real scoped reconciliation owner exists.
2. Secure-publish failure-image custody remains open. An effect-surface classification
   added earlier is not a registered ownership/reclamation implementation. Review
   runtime/secure_publish.py, failure-path retention, bootstrap recursion and actual
   Windows sharing before changes. Preserve failed images; do not whitelist deletion.
3. Custody provenance remains unchanged: 25 of 114 fingerprints have reachable
   historical same-path bytes; 89 unmatched. See day1-custody-provenance.json and
   the predecessor handoff. Matching bytes are not renewed source approval. Do not
   regenerate fingerprints mechanically. Missing classifications, 11 discovery
   classifications and pipeline effect-denominator work remain.
4. The prior failed testing-governance section was not rerun here. These six section
   passes are not a full-profile pass. Intake remains open, inherited 112 findings
   and 0/105 independently reviewed closures; no cards were closed by this patch.
5. Preserve inherited Git dirt and custody relocation mappings. Do not add -A, reset,
   clean, merge, push, stage .tmp, native mutable state, or signing keys. Eventual
   commit review must separate these repairs from inherited changes. No generated
   hash, version, registry, full profile, validate, package, install or certification
   action was performed here. Follow AGENTS.md registered downstream order.

## Resumption mechanics

Session day1-mesh-recovery-20261029 used checkpoint ...036377 / admission ...036378
with separately guarded read/write/execute, repository and existing external-owned
temp scopes. Final checkpoint and closed session IDs are in
evidence/day1-mesh-recovery-closure.json. Mint a fresh predecessor-bound admission
before further PX effects. Helpers in .tmp/resume10 illustrate the shape; do not
replay a closed admission. .venv-repair/Scripts/python.exe is dev Python 3.11.9,
not the pinned release environment.

The owned runner accepts `NAME --section -m runtime.cli test-section run SECTION`;
set PX_GOVERNANCE_ADMISSION to the fresh admission. Run sections sequentially,
hold source fixed, and inspect chunks[].reused rather than assuming fresh execution.
The cold-proof helper can run under that runner as a focused Python command, but
give it a new evidence suffix to avoid overwriting retained red/green proofs.
