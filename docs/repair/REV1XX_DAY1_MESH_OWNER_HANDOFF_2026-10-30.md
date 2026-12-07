# Day1 continuation: mesh owner fence and custody provenance

Read this before `REV1XX_DAY1_HANDOFF_2026-10-30.md`; that document remains the
baseline for the inherited repairs and remaining campaign work.

## Completed implementation

`HarnessController.sendMeshTurn` now refuses any active owner of the same task
before it creates or selects a run. This mirrors `sendTurn`. A cancelled mesh run
can remain active while its adapter has not returned, even after interrupt
acknowledgement. Previously a replacement mesh run could dispatch during that
interval. Two real held-open mesh regressions reproduced that replay; both now
refuse before provider invocation. Four cases cover new and explicit run requests
with prior mesh and single owners; rejected requests create no additional run.

This is one new source line in an already dirty controller and four tests in the
already dirty model-selection suite. Preserve the inherited changes. Nothing was
staged or committed. HEAD remains `a4bddfdeec0e0d47a95546ebf1aba443e58be96b`.

Focused result: **39 passed, no failures or skips**. All six affected native
sections passed with execution_valid=true and **zero reused chunks**:

| Section | Tests | Result |
|---|---:|---|
| ui-event-integrity | 31 | passed; fresh |
| agent-task-lifecycle | 43 | passed; fresh |
| billing-settlement | 22 | passed; fresh |
| agent-gateway-integration | 59 | passed; fresh |
| agent-tool-authority | 67 | passed; fresh |
| billing-accounting | 36 | passed; fresh |

Proof family: `evidence/resume10-day1-mesh-owner-fence-*` (.json process proof and
.log raw output). `day1-mesh-owner-fence-verification.json` verifies every log hash,
exit status and owned process tree closure. Outer retained workspaces remain
registered; inner native test workspaces report reclamation receipts.

The initial red proof had an invalid explicit-single setup: single cancellation
does not terminalize its run before adapter settlement, so creating a replacement
run there was refused by TaskStore first. The corrected red proof uses the existing
single run in that case. Both are retained; the genuine mesh replay cases failed
with missing expected rejection before the one-line source fix.

## Custody provenance diagnosis completed

The predecessor's 114 review-byte mismatches were independently traced without
refreshing any fingerprint. Across all reachable Git refs and exact original
paths, 604 historical blobs (27,191,661 bytes) were inspected under explicit bounds.
**25 of 114** have matching historical blob bytes (including separately labeled LF
normalization matches). **Five** also match current bytes after CRLF-to-LF conversion.
**89 have no match in that search.** These counts cover the entire reviewed table,
not just the 104 discovered-producer stale-evidence errors.

The review table history includes `9e4f7d2b2b85b46c3db666d837f0a959ad3b237b`
and `f7e8fd940215a1f61b72e47d2ddcadf933d2e10b`. The per-file exact blob IDs and
current/reviewed SHA256 values are in `evidence/day1-custody-provenance.json`.
Finding bytes establishes reachability, **not review authenticity**, and does not
authorize their current classification. No review record was renewed.
Unreachable objects, renamed paths, retained archives and alternate repositories
were not searched. Mirror byte similarity alone does not establish retirement or
generation ownership. Do not delete `px/py_cert` based on resemblance.

## What remains and how to continue

1. Persisted mesh recovery is still open. `_load` fences only worker-selected live
   runs; mesh has no durable equivalent marker. Implement a persisted dispatch or
   ownership state acknowledged before branch invocation, immutable across modes;
   conservatively handle legacy snapshots and cancellation that precedes settlement.
   Fence recovered runs in both controller entry points. Prove a cold process
   restart with the real DurableTaskState owner, including legacy and cancelled
   unsettled images; a mocked recovery flag does not close this gap.
2. Continue provenance with the 89 unmatched rows, and examine the matching historical
   blobs against their review's originating revision. Alternatively conduct bounded
   per-file source reviews with real rationale. Do not rebuild approvals mechanically.
3. Secure-publish prepared failure-image custody remains open. The prior model added
   an effect-surface classification, which alone does not implement registered failure
   image ownership or verified reclamation. Avoid mistaking a whitelist for custody.
4. Carry forward the 99 missing custody classifications, 11 unclassified producers,
   pipeline effect-denominator mismatch, broader packaging/provider/host commissioning
   and missing evidence. Prior testing-governance receipt still failed one test node;
   it was not rerun here and is not a current pass. No claim of full-project completion.
5. Intake remains open, 112 findings and 0/105 independent closures. Follow AGENTS.md
   repair order; no broad projection refresh, full profile, package, install or
   certification before the registered prerequisite stages. Preserve inherited dirty
   files, relocation mappings, private keys and mutable native state. No git add -A,
   reset, clean, merge or push.

## Native sessions and resumption

Provenance session: checkpoint ...036369/admission ...036370, closed ...036372.
Mesh fence session: checkpoint ...036373/admission ...036374, closed in
`evidence/day1-mesh-owner-fence-closure.json` after this handoff was written.
Both used separate native read/write/execute guards and the repository plus existing
external owned-temp root; no network/install/service/destructive effects admitted.
Mint a fresh predecessor-bound admission before further scoped work. Do not replay
closed admissions or auto-renew fingerprints. Helper `.tmp/resume10/admit_mesh_owner_fence.py`
illustrates session construction; change its purpose and IDs for new work.

Use `.venv-repair/Scripts/python.exe` (dev Python 3.11.9, not release-certified).
The existing owned runner `.tmp/resume10/run_governance_external.py` works for
repository/external-temp write scopes; `--section` must be immediately after run name.
Set PX_GOVERNANCE_ADMISSION to the fresh admission. Run sections sequentially with
sources fixed, retain .json/.log proofs, and inspect `chunks[].reused` explicitly.
All six section commands completed through exec session polling in this continuation;
no detached launcher or terminal timeout was needed here.


## Subsequent persisted mesh repair

See `REV1XX_DAY1_MESH_RECOVERY_HANDOFF_2026-10-30.md`: dispatch mode and pending
custody persist before invocation; unresolved running/cancelled images are fenced
across genuine cold-process restarts. Focused51pass and six fresh governed gates
passed. Remote-provider reconciliation and installed recovery commissioning remain open.
