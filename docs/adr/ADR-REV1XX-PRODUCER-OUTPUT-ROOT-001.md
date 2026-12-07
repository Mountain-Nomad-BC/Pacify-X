# ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001: a named output-root contract for producers that resolve their own destinations

Status: **proposed — documentation only.** Not registered in `policies/policy_index.json`, not
implemented in any runtime module, and not evaluated by any gate. Nothing in this document
authorises a write, changes a classification, or unblocks `PX-OS-1067`.

| | |
|---|---|
| Date | 2026-10-31 |
| Gap | `PX-OS-1067` |
| Session | `day1-producer-evidence-batch2-20261030` |
| Predecessors | `policies/declared-output-target.json` (`declared_output_target/2`), `ADR-REV1XX-FRESH-VALIDATION-001.md` |
| Triggering evidence | `docs/repair/evidence/day1-batch2-scripts-predicate.json`, `day1-batch2-scripts-inventory.json`, `day1-producer-evidence-batch2-admission.json` |

---

## 1. Context

`declared_output_target/2` answers exactly one question: *is this producer writing to a
destination its caller named, and nothing else?* It deliberately refuses every producer that
resolves a durable location itself:

> "The producer resolves a durable location itself (a module constant, a package-relative
> path, a fixed application directory) and manages its contents across runs. It remains
> unclassified until it cites a lease/intent owner, a custody owner, or a lifecycle owner."
> — `policies/declared-output-target.json`, `distinction.self_owned_persistent_state`

That refusal is correct, and batch 2 kept it: after auditing all 123 `scripts/` producers,
85 producers under `scripts/` remain unresolved, and every one of them is either
self-resolved, destructive, or delegated in a way the predicate cannot see. The unresolved
population is not noise. It is the evidence that a second contract is missing.

Four distinct gaps produced the same verdict (`unresolved`), and only the first is an
ownership question this ADR can answer.

### 1.1 Self-owned `scripts/` state (in scope)

Producers that resolve their own durable root and manage it across invocations:

| Producer | Resolved root | Containment | Lifecycle owner |
|---|---|---|---|
| `scripts/close_out_gap_dispositions.py` | `WORK = parents[1] / ".agentic_engineering_os_px" / "work"` | none | none |
| `scripts/build_specialty_map.py` | repository `registry/` | none | none |
| `scripts/certify_capability_queries.py` | repository `registry/` | none | none |
| `scripts/quarantine_paths.py` | caller manifest **and** repository output | none | none |

None of them can cite a lease, containment guard, retention rule or lifecycle owner, because
none exists. `declared_output_target` would be false for them (the caller named no
destination for the repository-rooted writes) and would violate the policy's own
`invariants` ("never covers self-owned durable state").

### 1.2 Delegation to the ledger owner is invisible to discovery (in scope as evidence; not fixed here)

At least seven `scripts/` producers publish exclusively through the canonical ledger owner and
are therefore **not discovered as mutating producers at all**:

`apply_typed_control_gap_links.py`, `attest_operational_card_evidence.py`,
`reconcile_live_walk_reports.py`, `reconcile_operational_card_bindings.py`,
`reconcile_operational_card_quality.py`, `reconcile_unverified_operational_controls.py`,
`register_card_control_resolution_review.py`, `split_operational_aggregate_cards.py`,
`bootstrap_operational_gap_ledger.py` — all call `append_events` / `append_chained_event`
from `runtime.operational_gap_ledger`.

These are **correctly** not producers: their custody genuinely lives in the ledger owner. The
defect is that discovery cannot tell "delegates every durable write to an owner" from "does
not write", so a future producer that writes *both* through the ledger and to its own root
would also be invisible. This is a coverage gap in `runtime/effect_surface.py`, and closing it
is a precondition for trusting the custody denominator — not a part of this contract.

### 1.3 Cross-file helper provenance (out of scope)

`scripts/pipeline_common.py` (`write_jsonl`) and
`scripts/build_partition_campaign_report.py` (`build_report`) write to a parameter supplied by
their caller, which may be another `scripts/` module. The predicate accepts the parameter
origin because it cannot see the caller. Whether that caller itself holds authority is not
expressible in a single-file predicate; the ADR records this as a bound on what any
single-file verdict can mean (§5).

### 1.4 Owner-shaped producers (`scripts/run_release_stage_owner.py`)

A release **owner** that happens to write under a caller-named root reaches a
`declared_output_target`-shaped classification. An owner is not an output operation; it needs
an owner contract (lease + retention), not an output contract.

### 1.5 The accepted cost of not having the contract

Every producer in §1.1 stays unresolved, and `registry/mutating_producers.json` cannot be
regenerated or published while any producer is unresolved. The custody gate therefore remains
red for the whole repository for as long as this contract does not exist — not because those
producers are unaudited (they are audited, with per-site evidence) but because there is no
lawful label to give them.

---

## 2. Decision (proposed)

Introduce one policy, `named-output-root/1`, whose predicate is **strictly narrower** than
`declared_output_target/2` and whose every condition yields `unresolved` when it cannot be
established. It classifies at most the family in §1.1, and only after a positive test and a
negative test (see §4).

Sketch — final wording is the owner's decision, not this document's:

```jsonc
{
  "schema_version": "px.policy/1.0",
  "id": "named-output-root",
  "version": "0.0.0-proposed",
  "status": "proposed",           // MUST NOT be "active" until granted
  "applies_to": ["registry/mutating_producers.json",
                 "runtime/mutating_producer_registry.py",
                 "runtime/effect_surface.py"],
  "predicate": {
    "id": "named_output_root/1",
    "all_of": [ /* §3, one object per required fact */ ],
    "on_any_condition_unestablished": "unresolved"
  },
  "non_overrides": [ /* §5 */ ]
}
```

The classification it may produce is **not** `declared_output_target`. Reusing that label
would merge two different authority claims in one registry vocabulary and would make the
existing policy's invariants unenforceable. The proposed reason is
`named_output_root`, added to `EXEMPTION_REASONS` in
`runtime/mutating_producer_registry.py` only if and when the policy is granted.

---

## 3. Contract terms (the required facts)

Every term below must be **source-checkable**. A string the producer writes in a docstring is
not evidence; a constant that exists and is enforced is.

1. **Owner — who is accountable for the root.**
   One named authority per root, recorded in a registry, not inferred from the directory name.
   Proposed registry: `registry/producer_output_roots.json`, mapping an absolute-or-repo-relative
   root to `{owner, granted_by, granted_at, retention, invocation_model, consumers}`.
   "The repository" is not an owner. "The release owner" is an owner, and naming it is how
   §1.4 is meant to be resolved.

2. **Authorized root — what the producer may write and nothing else.**
   A root is named as a *constant with a single definition site* plus the set of sub-paths the
   producer may create. Two producers sharing a root must be listed as co-owners of disjoint
   sub-paths; overlap is a contract error, not a convention.

3. **Who grants authority, and to whom.**
   The granting actor (owner, by instruction, recorded with an event reference) and the
   producer list it covers, explicitly enumerated. A producer is covered by being named, never
   by living under a directory. A new producer under a granted root is **uncovered** until it
   is named — the contract fails closed by recency, not by location.

4. **Containment — enforced, not intended.**
   Before any durable write, the producer must prove the resolved destination is inside the
   authorized root with a component-aware relative check that rejects traversal, sibling-prefix
   confusion and symlink escape, and **raises** on failure. Producing the check and not calling
   it is not containment. The ADR proposes reusing the existing pattern rather than inventing
   one, so the check has one tested implementation.

5. **Retention — who deletes, and when.**
   A stated retention class per root (`ephemeral`, `run-scoped`, `durable-projection`,
   `append-only-evidence`) and the owner of reclamation. A root declared `durable-projection`
   must name its regeneration command; a root declared `ephemeral` must name its single-scope
   removal. **No root may declare deletion rights** — deletion stays with
   `policies/resource-lifecycle-retention.json` and `policies/operational-evidence-retention.json`
   exactly as today (§5).

6. **Cross-invocation state — what survives, and who may assume it.**
   For each root: does the producer read state a previous invocation wrote, does it reconcile
   it, and what happens on a partially written prior run? A producer whose answer is "it reads
   what it wrote, and reconciles on the next run" is a *state owner* and needs a lease; it is
   not covered by this contract. This term is what keeps `declared_output_target`-shaped
   producers (stateless, caller-placed) out of `named_output_root`.

7. **Enforcement location — where the law is executed.**
   The predicate is evaluated by a module analogous to `runtime/declared_output_target.py`, from
   the AST and the live effect surface, and consumed by
   `runtime/mutating_producer_registry.default_classification` **after** the precedence filter.
   It pins a source fingerprint per entry; drift invalidates the entry rather than keeping it.

8. **Audit required — prior publication is not evidence.**
   Every existing producer covered by the root must be re-evaluated, exactly as
   `declared-output-target.json` already requires for its own entries.

---

## 4. Tests the contract must ship with

Positive — a producer covered by the contract resolves **only** from a live, matching entry:

| Test | Asserts |
|---|---|
| covered producer with an enforced containment guard | classified `named_output_root`, `exempt` |
| covered producer whose source changed by one byte | `unresolved` (fingerprint drift, not a silent pass) |

Negative — each must stay unresolved, and each is a real shape already present in the tree:

| Test | Refutes because |
|---|---|
| write inside the root **before** the containment check | containment is not enforced at the write |
| a path built by joining a two-segment literal under a parameter | caller chose a container, the program named the file (the batch-2 scope-selector rule) |
| a root that is a module constant but **no** registry entry | unauthorized root |
| a covered producer that also writes one path outside the root | coverage is per-write, not per-producer |
| any destructive site (`rmtree`, `unlink`, `rmdir`) | deletion is never authorised by an output contract |
| `scripts/pipeline_common.py`-shaped helper | the caller's provenance is unknowable in-file (§1.3) |
| `scripts/run_release_stage_owner.py`-shaped owner | an owner needs owner custody, not output custody (§1.4) |

A predicate that cannot fail these negatives is not this contract; it is a relabelling of the
status quo.

---

## 5. Interaction with existing, non-overridable policy

`named_output_root/1` may add nothing these already forbid, and must cite them as
`non_overrides`:

| Policy | What it keeps | What the new contract may not do |
|---|---|---|
| `policies/declared-output-target.json` | caller-directed output evidence | widen, weaken, or re-label any `declared_output_target` entry; absorb a producer the caller places |
| `policies/resource-lifecycle-retention.json` | deletion and reclamation authority | grant deletion inside a named root |
| `policies/operational-evidence-retention.json` | evidence retention and recoverable reclamation | shorten or extend retention of governed evidence |
| `policies/artifact-preservation.json` | preservation of reviewed artifacts | authorise overwriting a preserved artifact |
| `policies/contained-execution.json` | execution containment | substitute a root check for an execution-containment decision |
| `policies/canonical-owner.json` | one owner per governed surface | let two producers own the same sub-path of a root |

Additional bound on meaning (§1.3): a positive verdict asserts that *this file's* writes are
contained in a granted root. It asserts nothing about a caller that passes such a path onward.
A consumer that needs the stronger claim must review the call path, as
`REVIEWED_DELEGATED_PUBLICATION` already does for the guarded registry projection.

---

## 6. Alternatives considered

| Option | Outcome | Why rejected |
|---|---|---|
| Classify §1.1 as `declared_output_target` | unblocks the gate today | false for the repository-rooted writes; violates the policy's `invariants`; the caller named no destination |
| Classify §1.1 as `generated_projection_producer` | quick | those producers' outputs are read back as input by other tooling; a projection implies regeneration from a source, which most of them do not do |
| Leave §1.1 unresolved and accept a permanently red gate | honest | acceptable **only** if the permanence is recorded as an accepted risk (§7); the gate would then be red for reasons no one is allowed to fix |
| Fix discovery first (§1.2), then decide | safest order | a contract still has to exist afterwards; doing discovery first is a reasonable *sequencing*, not an alternative contract — see §7 |
| Extend `declared_output_target/2` with a root-origin clause | fewer artifacts | it would change the meaning of 76 existing entries and re-open every batch; the cleaner separation is a second predicate |

---

## 7. Consequences and sequencing

**This ADR changes nothing by itself.** Until it is granted and implemented:

- no classification is produced by it;
- `registry/mutating_producers.json` stays unpublished and the custody gate stays red;
- batches 0–2 keep their existing verdicts, including the 76 `declared_output_target` entries
  and the 160 withheld producers.

If it is granted, the proposed order is:

1. **Close the discovery coverage gap (§1.2)** — a discovery contract of its own, with tests,
   because every later count depends on it and the gap is silent.
2. **Register the root registry** (`registry/producer_output_roots.json`) with an owner and an
   authorization event per root. Empty is a valid starting state.
3. **Implement `runtime/named_output_root.py`** with the §4 tests.
4. **Integrate** into `default_classification` behind the precedence filter.
5. **Re-audit** every §1.1 producer, then republish the registry under its own admission.

Steps 2–5 also require a decision about §1.4 that this document deliberately does not make: an
owner-shaped producer should get owner custody (lease + retention), which is a third contract
not specified here.

### Accepted risks if never granted

- The custody gate remains red repository-wide; nobody can regenerate or publish the
  mutating-producer registry.
- Nine ledger-delegating producers stay invisible to the gate; a future mixed producer would
  be invisible too.
- The three precedence-without-audit producers resolved in batch 2 stay resolved by their
  audit, not by a root contract — the evidence is `day1-batch2-scripts-predicate-decided.json`.

---

## 8. Open questions for the owner

1. Should `registry/producer_output_roots.json` be the artifact, or should roots be a section
   of an existing registry?
2. Is "the release owner" a lawful answer to §3.4 for `run_release_stage_owner.py`, or does
   that producer need owner custody before any root contract applies to it?
3. Retention of `scripts/close_out_gap_dispositions.py`'s work root: is it reclamation under
   `operational-evidence-retention.json`, or genuinely ephemeral?
4. May a root be shared by producers, with disjoint sub-paths, or should sharing be a review
   failure by construction?

These are owner decisions. None of them is answered here, and none should be answered by
whichever batch happens to need the answer next.

---

## 9. Revocation

The contract as first written specified grant but not retraction. A root that can be granted and
never revoked accumulates authority without bound — and the producers writing under it never learn
that their authority ended. This section closes that gap. It is part of the proposal, not an
acceptance.

### 9.1 Terms

1. **Who may grant.** The owner of the root, recorded in the root registry with an authorization
   reference (ledger event or instruction). Granting is an owner act; no producer, batch or
   automated process may add itself to a root.

2. **Who may revoke.** The same authority that granted, plus a superseding owner instruction. A
   revocation names the grant it revokes — never a root by name alone, because roots may be
   re-granted later and a name-only revocation would silently cover the successor.

3. **Identity binding.** A grant covers a `(root, producer-path, source_sha256)` triple. Changing
   any element is a new grant. A producer that moves is not "the same producer at a new path"; it
   is uncovered until named again.

4. **Expiry.** A grant carries `expires_utc` or `indefinite`. `indefinite` requires an owner
   reference. Source drift expires a grant implicitly (§3.7): the pinned fingerprint no longer
   matches, so the entry stops resolving. Expiry is not revocation — an expired grant may be
   renewed by its owner, a revoked one may not be renewed by anyone but the revoking authority.

5. **Active writes during revocation.** Revocation takes effect at the grant record, not at the
   producer. A producer already running holds no lease on the grant, so its next write must fail
   the containment check **at the point of write**, not at process start. This is why §3.4 requires
   the guard to execute before every durable write rather than once at import.

6. **Queued and retrying writes.** A queued write admitted under a live grant is not re-authorised
   by the queue; it re-checks the grant when it executes. A retry loop after revocation fails
   closed and is not silently retried — a retry is a new attempt and therefore a new check.

7. **Ownership transfer.** Transfer is revoke-then-grant by the receiving authority, recorded as two
   events. There is no in-place owner rewrite: the history must show that the old owner stopped
   before the new one started.

8. **Retained outputs after revocation.** Revocation ends *write* authority only. Outputs already
   written remain governed by their retention class (§3.5) and by
   `policies/resource-lifecycle-retention.json`. Revocation never implies deletion — §3.5's "no root
   may declare deletion rights" applies unchanged.

9. **Revoked authority in replay.** A replay that encounters a revoked grant resolves as
   `unresolved`, using the *revocation* record as its evidence, never the superseded grant. A replay
   must not resurrect authority by reading an older snapshot of the registry, so the revocation
   record is append-only.

10. **Conflict behaviour.** Two revocations of one grant are idempotent. A grant issued while a
    revocation is pending is a conflict and fails closed — the later event does not silently win.

### 9.2 Required tests

| Scenario | Expected |
|---|---|
| Active operation, grant revoked mid-run | the next write fails containment; nothing is written |
| Stale grant (source drifted) | unresolved with drift evidence, not revocation evidence |
| Changed root for a named producer | new grant required; old grant does not cover the new path |
| Delegated writer whose owner's grant is revoked | delegated publication fails closed; the delegate is not an authority |
| Replay over a revoked grant | unresolved, citing revocation |
| Revoke then re-grant | allowed by the granting authority; both events retained in order |
| Grant issued during pending revocation | conflict, fails closed |
| Two revocations of one grant | idempotent, one effective outcome |

### 9.3 What revocation does not do

It does not delete outputs, does not reclassify the producer's historical entries, and does not
authorise reclamation. Each of those belongs to a policy this contract explicitly may not widen
(§5).
