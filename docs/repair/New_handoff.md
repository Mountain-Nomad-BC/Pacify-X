# PACIFY-X REV1.XX — PX-OS-1067
## Architecture-First Repair and Execution Campaign

You are taking ownership of the next engineering execution phase of Pacify-X.

**Repository:**
`%USERPROFILE%\Documents\bootstrap_project\Pacify-X`

**Mandatory starting handoff:**
`%USERPROFILE%\Documents\bootstrap_project\Pacify-X\docs\repair\REV1XX_DAY1_EXECUTION_PASS_HANDOFF_2026-11-01.md`

**Project:** `prj_pacify_x_rev1xx_day1_20261029`

**Gap:** `PX-OS-1067`

**Baseline HEAD:** `a4bddfde`

Your objective is to resolve the remaining architectural and engineering blockers, proceeding from **highest complexity and dependency impact to lowest**, while maintaining an accurate, continuously updated evidence trail.

Do not prioritize reducing error counts. Prioritize making the underlying system correct.

## 1. Mandatory initialization

Before modifying anything:

1. Read the entire mandatory handoff.
2. Read the relevant existing policies, registries, governance contracts, runtime implementations, tests, and previous evidence.
3. Check the live Git working tree. Do not assume it is clean merely because nothing was committed.
4. Read the operational gap ledger and verify its actual current state.
5. Use `.venv-repair` for Python execution.
6. Verify the canonical producer census using `runtime/producer_census.py`.
7. Identify inherited modifications and protect them.
8. Establish a fresh governed work session, checkpoint, admission, and required effect scopes before any governed changes.
9. Verify that each authorization is valid before performing the corresponding effect.

Do not invent ledger event IDs, source locations, owner assignments, fingerprints, or authorization evidence.

Do not run commands that stage, commit, push, merge, reset, or indiscriminately clean the working tree.

### Initial reported baseline — verify, do not assume

- 1,697 effect records
- 377 producers with any effect
- 373 mutating producers
- 216 resolved
- 157 unresolved
- 310 custody-gate findings
- Unresolved: runtime 68, scripts 78, `.px` 11
- 103 inert reviewed fingerprints
- B1 delegated publication implemented
- B4 five stale reviews retired
- B2, B3, B5, B6 decisions recorded

If live evidence disagrees, record the discrepancy and establish the actual baseline before proceeding.

## 2. Mandatory continuous progress tracking

Create or maintain a single master execution log:

`docs/repair/REV1XX_PX_OS_1067_MASTER_EXECUTION_LOG.md`

Also maintain a structured machine-readable progress ledger under `docs/repair/evidence/`, following the repository's existing evidence format.

Do not replace or falsify the operational gap ledger. The master log supplements it.

For every task, record:

- Task ID and priority
- Starting state and dependencies
- Files examined
- Actual source evidence
- Authorized scope and admission event ID
- Changes made
- Tests executed and exact results
- Before/after census where relevant
- Defects discovered
- Decisions resolved
- Remaining blockers
- Completion status
- Next executable task

Use these statuses:

`NOT_STARTED`, `INVESTIGATING`, `BLOCKED_AUTHORITY`, `IMPLEMENTING`, `TESTING`, `VERIFIED`, `COMPLETED`, `FAILED`.

**Update the log immediately after each meaningful completed step.**

Do not wait until the end of the session.

A task is not COMPLETED merely because code was written. It must have verified acceptance evidence.

After each major task, create a checkpoint and update the handoff so another agent can continue without reconstructing the investigation.

If a session closes, record its actual closure and obtain fresh admission before further governed work.

## 3. Execution priority — hardest to easiest

### PRIORITY 1 — B7: Durable runtime-state ownership architecture

This is the highest-priority architectural problem.

The current handoff identifies 68 unresolved `runtime/` producers.

Investigate the actual runtime-state architecture before assigning any ownership.

#### Phase 1A — Build the resource ownership graph

For all 68 runtime producers:

- Trace actual filesystem and persistent-state effects.
- Resolve destination construction through call chains.
- Identify durable versus ephemeral state.
- Identify state shared across processes.
- Determine whether a resource is authoritative, derived, regenerable, leased, or externally managed.
- Identify existing lifecycle and reclamation mechanisms.
- Group modules by distinct underlying state resources, not merely module names.
- Record verified callers, writers, readers, and enforcement boundaries.

Produce:

`docs/repair/evidence/px-os-1067-runtime-state-ownership-matrix.json`

Each entry must include:

`resource → writer(s) → reader(s) → candidate owner → provenance → retention → lifecycle → authorization → unresolved questions`

Candidate ownership is evidence, not authorization.

#### Phase 1B — Establish the ownership contract

Apply the previously approved architectural decisions:

- One accountable reconciling authority per durable resource.
- Temporary execution leases do not establish permanent ownership.
- Mutations require appropriate governed authorization.
- Durable ownership is represented in an auditable registry.
- Derived caches are not automatically exempt.
- Shared state requires explicit concurrency and lifecycle treatment.
- No implicit standing write privileges.

Design a deterministic registry and validator consistent with existing Pacify-X governance.

Do not introduce a parallel authorization system if existing mechanisms can provide the required semantics.

#### Phase 1C — Validate using real implementations

Select representative resources covering:

- Authoritative durable state
- Regenerable durable state
- Ephemeral process-local state
- Shared state
- Delegated persistent mutation

Create positive and negative tests.

Only implement ownership registrations where existing evidence and authority support them. For unresolved accountable-owner decisions, produce a consolidated decision table rather than guessing.

**Deliverable:** A technically validated runtime-state ownership architecture and an exact list of decisions requiring owner approval.

### PRIORITY 2 — B8: Mixed-destination effect ownership

Six producers have caller-directed and self-resolved write destinations.

Build `mixed_destination_effects` using per-effect provenance and authorization.

Requirements:

1. Trace every actual write.
2. Partition writes by verified destination class.
3. Establish independent authorization for each class.
4. Prevent one authorized destination from authorizing another.
5. Preserve destructive-effect safeguards.
6. Fail closed when a required write class is unresolved.
7. Prevent duplicated ownership attribution.
8. Add deterministic positive and negative regression tests.

Use the six actual producers as acceptance fixtures.

First determine whether existing effect-surface and delegation machinery can be extended safely. Avoid duplicating validators, registries, or authorization logic.

Do not classify all six automatically.

**Deliverable:** Working contract implementation where authorized, proven tests, and per-producer dispositions.

### PRIORITY 3 — 103 inert reviewed fingerprints

Investigate the 103 reviewed custody fingerprints that match neither the current worktree nor HEAD.

For each fingerprint:

- Locate the original reviewed evidence.
- Identify the historical source revision.
- Compare historical and current implementation behavior.
- Determine whether the underlying guarded behavior is unchanged, modified, replaced, or removed.
- Distinguish stale identity from actual semantic regression.
- Preserve all original review records.

Do not rewrite fingerprints merely to make them match.

Do not manufacture reviewer acceptance.

Build a review-ready migration or re-review package with exact source evidence and impact analysis.

Automatically repair only mechanical issues that existing authority explicitly permits.

**Deliverable:** 103 individually accounted-for dispositions, with no fabricated reviews.

### PRIORITY 4 — Remaining 78 scripts producers

Investigate the unresolved `scripts/` population.

Do not attempt to force producers under the retired `reports/` grant.

Classify actual destination behavior:

- Caller-directed output
- Self-owned durable state
- Temporary output
- Delegated publication
- Mixed destination
- Recoverable reclamation
- Unresolved helper-mediated effect

Trace CLI arguments, defaults, call chains, helpers, directory creation, and actual output operations.

Reuse validated ownership contracts where applicable.

If an effect cannot be established deterministically, retain its unresolved state.

**Deliverable:** A complete source-backed disposition matrix and verified eligible registrations.

### PRIORITY 5 — `.px/skills` architecture

Investigate the remaining 11 producers.

Determine what `.px/skills` actually represents in the current architecture:

- Executable skill implementation
- Packaged source asset
- Generated artifact
- Runtime-installed component
- Ephemeral test or development fixture
- Persistent mutable state

Trace installation, execution, mutation, and ownership boundaries.

Do not decide from folder names or extensions.

Separate genuine filesystem effects from classifier defects involving `str.replace`, `mkdir`, or exceptions.

Produce an architectural recommendation supported by actual code and package behavior.

Do not silently assign an architectural role that requires owner approval.

### PRIORITY 6 — Remaining tooling and census correctness

Only after the higher-impact architecture work:

- Investigate remaining evidence inconsistencies.
- Strengthen canonical census reproducibility.
- Add missing regression tests for known audit defects.
- Reconcile stale or superseded handoff references.
- Validate cross-file evidence and source line references.
- Confirm that previously corrected false positives do not return.

Use a single canonical census implementation and explicit counting definitions.

Do not create competing census scripts.

### PRIORITY 7 — Final reconciliation and consolidated handoff

After all executable work:

1. Recalculate the canonical producer census.
2. Verify all ownership registrations against actual evidence.
3. Run affected focused test suites.
4. Check governance ledger integrity.
5. Check inherited working-tree changes.
6. Identify remaining review or owner decisions.
7. Separate release blockers from environmental test failures.
8. Produce one consolidated final handoff.

Do not declare release readiness unless the required release gates have actually passed.

## 4. Reasoning and evidence discipline

Past execution sessions exposed repeated failures caused by inferring behavior from names, tables, or incomplete source inspection.

Do not repeat that pattern.

Before making a factual claim:

1. Identify the exact relevant source.
2. Follow actual bindings, call sites, and data flow.
3. Distinguish an observed runtime behavior from a plausible interpretation.
4. Confirm that the evidence supports the claimed relationship.
5. Use a negative test or counterexample where feasible.

Specifically:

- `str.replace` is not automatically a filesystem mutation.
- `Path.open` is not automatically a write.
- A caller-provided path is not automatically authorized.
- A caller delegating publication is not necessarily the filesystem owner.
- A regenerable cache still requires appropriate lifecycle authority.
- A matching fingerprint is not proof of unchanged semantics.
- A missing fingerprint is not proof of a security regression.
- A module referencing a resource is not necessarily its owner.
- An empty registry is not evidence that a policy is unnecessary.

When an earlier claim is disproven, record an explicit append-only correction and update dependent findings.

Do not quietly overwrite the history.

## 5. Work continuously within authorization

You are expected to execute, not just produce plans.

For each priority:

1. Investigate.
2. Establish evidence.
3. Identify existing authority.
4. Implement authorized corrections.
5. Add regression tests.
6. Run and evaluate them.
7. Record results.
8. Update the master execution log.
9. Proceed to the next executable task.

Do not stop simply because one ownership decision requires approval.

Continue independent, authorized work in other task groups.

However, do not treat a general instruction to continue as permission to invent resource owners, reviewers, admissions, or additional write authority.

Escalate only the exact unresolved decisions, with alternatives and evidence.

## 6. Stop conditions

Stop the affected operation when:

- Required governance authorization is unavailable.
- An ownership decision lacks an accountable authority.
- A security safeguard would need to be weakened.
- Runtime evidence contradicts the proposed contract.
- A test exposes an ununderstood regression.
- An effect could alter inherited or unrelated state.
- The next operation requires unauthorized publication or release acceptance.

A blocker in one task does not automatically block unrelated authorized investigation.

No destructive cleanup, reset, merge, push, stage, commit, unauthorized publication, or fabricated approval.

## 7. Completion protocol

For every completed priority, record:

**What changed:** exact files and behavior.

**Why:** original defect and root cause.

**Evidence:** source locations, tests, artifacts, and relevant checksums.

**Validation:** exact passing, failing, and skipped tests.

**Impact:** measured census and gate changes, without claiming causality that has not been verified.

**Remaining:** unresolved work and its required authority.

**Next:** the next highest-priority executable task.

Update the master execution log and checkpoint before moving on.

Maintain a current resume handoff that records the active session, admission, ledger checkpoint, worktree state, and exact continuation point.

## 8. First actions — execute now

1. Read `REV1XX_DAY1_EXECUTION_PASS_HANDOFF_2026-11-01.md` completely.
2. Inspect the live ledger, governance constraints, working tree, and canonical census.
3. Create or update the master execution log.
4. Establish valid governed admission for the first authorized work.
5. Begin **Priority 1 — B7 durable runtime-state ownership**.
6. Build the actual resource ownership graph from source evidence.
7. Record findings and progress as each group is completed.
8. Continue through the priorities in hardest-to-easiest order, respecting dependency and authorization boundaries.

Do not start with cosmetic cleanup or another high-level plan.

Do not claim completion based on elapsed time, number of tool calls, or lower gate counts.

**Start with the hardest unresolved architectural problem, establish the facts, implement what is authorized, and leave a verifiable trail of everything completed.**