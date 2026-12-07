# ADR-REV1XX-PREVERDICT-POPULATION-001: a pre-verdict population snapshot

Status: **accepted (ADR-only) by explicit owner instruction on 2026-11-01.**

Accepted as an architecture decision record only. It is **not** registered in
`policies/policy_index.json` and is **not** gate-enforced, following the same precedent as
`ADR-REV1XX-FRESH-VALIDATION-001`. A circular audit population therefore remains an
evidence-integrity concern that must be reported explicitly; it does not fail a gate under this
decision. ADR-only does not license representing invalid population evidence as valid.

Original proposal status retained below for provenance: *proposed — design only*, not implemented
in any module, not evaluated, no classification changed by the document itself.

| | |
|---|---|
| Date | 2026-10-31 |
| Gap | `PX-OS-1067` |
| Predecessors | `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md`, `policies/declared-output-target.json` |
| Triggering evidence | `docs/repair/evidence/day1-batch2-evaluate.py.txt`, `day1-batch2-scripts-predicate-decided.json`, `tests/test_custody_reconciliation.py` |

---

## 1. The defect this exists to fix

A batch audit must state two different things, and today it states only one:

* **what it enumerated** — the live family a batch was run over; and
* **what it judged** — the subset whose verdict that batch is responsible for.

The evaluator derives the second from `DECLARED_OUTPUT_AUDIT_SOURCE`, the reviewed overlay. But the
overlay records a producer's audit **only after that audit's verdict has been accepted**. So on any
re-run:

```
overlay says batch 2 judged P  ->  batch 2's population includes P  ->  overlay says batch 2 judged P
```

The population is a function of the verdicts it is supposed to constrain. The first population stamp
was therefore a tautology (every row stamped with the batch's own identity), and the second attempt —
reading provenance from the overlay "instead of inventing it" — degenerated to *all judged* for
exactly the same reason. This document does not attribute that to carelessness: the boundary it needs
does not exist in the current architecture.

## 2. Where the boundary belongs

| Stage | Owner today | Produces |
|---|---|---|
| Discovery | `runtime/effect_surface.py` | effect records |
| Producer aggregation | `runtime/mutating_producer_registry.discover_mutating_producers` | `{path: effects}` |
| **Population selection** | **nobody** | — |
| Evaluation | `runtime/declared_output_target.evaluate` (per producer) | verdict |
| Review acceptance | the reviewed overlay, by batch | classification |
| Publication | `publish_registry`, guarded projection | registry image |

The missing stage sits between aggregation and evaluation. It must complete **before the first
`evaluate()` call**, and it must be written by something that has no access to verdicts.

## 3. The contract

### 3.1 Snapshot record

```jsonc
{
  "schema_version": "px.producer-population/1.0",
  "audit_id": "day1-batch2-scripts",
  "evaluator": {"id": "declared_output_target/2", "implementation_sha256": "<sha256>"},
  "discovery": {"implementation_sha256": "<sha256>", "version": "effect-surface/1"},
  "family": "scripts/",
  "members": [
    {"path": "scripts/x.py", "effects": "filesystem_mutation", "source_sha256": "<sha256>"}
  ],
  "excluded": [
    {"path": "scripts/y.py", "reason": "prior_audit:day1-batch1-skills-predicate", "evidence": "<sha256>"},
    {"path": "scripts/z.py", "reason": "not_a_producer", "evidence": "<discovery query>"}
  ],
  "population_fingerprint": "<sha256 of canonical members list>",
  "created_utc": "…"
}
```

Required properties, each with the reason it is required rather than conventional:

* **Members carry their own source fingerprint.** A snapshot that names a producer without pinning
  its bytes cannot detect that the producer changed between snapshot and evaluation.
* **Exclusions carry a reason and evidence.** "Not in the population" without a reason is
  indistinguishable from a silent drop. The reason vocabulary is closed:
  `prior_audit:<audit-id>`, `not_a_producer`, `out_of_family`.
* **Evaluator and discovery identity are hashed.** A verdict is only meaningful for the evaluator
  version that produced it; the population is only meaningful for the discovery that found it.
* **`population_fingerprint` covers members only, canonically.** Sorted paths, sorted effects,
  UTF-8, `\n`-terminated, no timestamps — so two runs over identical inputs fingerprint identically
  and a reordering cannot pass as a new population.

### 3.2 Ordering, immutability, replay

1. The snapshot is written by a **seeding step** that takes the aggregated producer map as its only
   input. It must not import the reviewed overlay — not for provenance, not for defaults.
2. Once written for an `audit_id`, the record is **immutable**. A second write with the same
   `audit_id` and a different fingerprint is a **conflict** and fails closed.
3. A re-run with identical inputs recomputes the fingerprint and compares: equal → proceed;
   different → fail closed with both fingerprints named. It must never overwrite.
4. Evaluation iterates **the snapshot's members**, not a freshly discovered map.

### 3.3 Relationship to `audited_by`

`audited_by` is per-row provenance about *who accepted a verdict*. The snapshot is per-audit
membership about *what was eligible*. They answer different questions and must not be derived from
each other:

* a producer may be **in** this audit's snapshot and still be **excluded** by a prior audit — the
  snapshot records it under `excluded`, with the prior audit named;
* a producer may be judged by this audit for the first time — it appears in `members` and its row
  carries this audit's `audited_by`;
* the sidecar (`-decided.json`) becomes **derived**: `members − excluded`. It stops being evidence
  and starts being a view.

### 3.4 Failure behaviour

| Condition | Required behaviour |
|---|---|
| No snapshot for the `audit_id` | refuse to evaluate — not "treat all as judged" |
| Snapshot fingerprint ≠ recomputed | refuse, name both |
| Snapshot names a producer absent from the tree | refuse |
| Snapshot omits a producer the aggregator now finds | refuse, name it |
| Evaluator implementation hash changed | refuse unless the snapshot is re-seeded under a new `audit_id` |
| Two snapshots for one `audit_id` with different fingerprints | refuse |

Every row is a refusal. There is no "best effort" path, because the failure this contract exists to
prevent is precisely a silent best-effort one.

## 4. Alternatives considered

| Alternative | Why rejected |
|---|---|
| Keep deriving population from the overlay | Circular by construction (§1). Any fix is cosmetic. |
| Stamp every enumerated row with the batch identity | This is what failed. It makes the supersession filter inert and lets a carried row outrank the audit that judged it. |
| Store the population inside the audit file | The audit is consumed as a flat `{path: verdict}`; a metadata key is read as a producer path by every consumer that does `body.get("producers", body)`. |
| Record a manifest hash of the audit file | Proves the file did not change; says nothing about whether the population was chosen before or after verdicts. |
| Declare exclusion in prose in the handoff | Not machine-checkable, and it is exactly what drifted. |

## 5. Security and integrity implications

* **Prevents self-serving populations.** The core threat is a batch quietly excluding producers it
  failed to resolve, then reporting a clean population. A pre-verdict snapshot with a closed
  exclusion vocabulary makes that a refusal, not a judgement call.
* **Prevents verdict re-labelling.** Re-running an evaluator cannot move a producer between audits,
  because membership is fixed before any verdict exists.
* **Adds a freeze requirement.** The snapshot must be written under the same admission as the audit;
  an immutable record written by anyone is a denial-of-service surface. Mitigation: it is written
  once per `audit_id`, and a conflict fails loudly rather than silently winning.
* **Does not weaken any existing guard.** It adds a gate before evaluation; it removes none.

## 6. Migration of existing evidence

| Artifact | Treatment |
|---|---|
| `day1-declared-output-target-reconciliation.json` | snapshot cannot be reconstructed: no pre-verdict record was ever made |
| `day1-batch1-skills-predicate.json` | same |
| `day1-batch2-scripts-predicate.json` | same; its `decided` sidecar is **not** asserted on, and §4 of the investigation handoff says why |
| `DECLARED_OUTPUT_AUDIT_SOURCE` | becomes a *view* over accepted verdicts; it must stop being read as population authority |

Existing audits are therefore **grandfathered as unverifiable**, not back-filled. Back-filling would
mean manufacturing the very evidence this contract requires to be genuine.

## 7. Required regression tests (when implementation is authorised)

1. Population identity is established before any verdict exists — snapshot mtime/sequence precedes
   the first evaluation.
2. An accepted verdict cannot redefine the population — after evaluation, the recomputed
   `members − excluded` equals the pre-verdict set.
3. A re-run with unchanged inputs yields an **identical** `population_fingerprint`.
4. A changed producer body invalidates the snapshot (source fingerprint mismatch) and the run
   refuses.
5. A missing or conflicting snapshot fails closed — both refusal paths asserted.
6. A producer present in `members` but excluded by a prior audit is recorded under `excluded` **with
   its reason**, and is not silently absent.
7. Reordering the members list does not change the fingerprint.
8. No classification is promoted because a sidecar exists — a sidecar alone resolves nothing.
9. Exclusion vocabulary is closed: an unknown reason is rejected.
10. A snapshot naming a vanished producer is rejected.

## 8. Open questions for the owner

1. Is the snapshot a new registry artifact under `registry/`, or evidence under
   `docs/repair/evidence/`? (The former is audit-checkable; the latter is already how batch evidence
   is stored.)
2. Should a *corrected* audit ever be allowed to re-seed, or must it take a new `audit_id`? The ADR
   assumes the latter.
3. Does the snapshot belong inside the guarded-registry projection path, or is it written by the
   batch itself and validated by the gate?

None is answered here. Implementing this without an answer would be inventing the contract it is
meant to establish.
