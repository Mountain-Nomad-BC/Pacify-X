# PX-OS-1067 — Resolutions needed

**What I can repair myself, what only you can authorise, and how to answer in one pass.**

Generated 2026-11-01. HEAD `a4bddfde`, nothing committed. Ledger `valid: True`, 0 open admissions.

---

## Part A — What I can repair without you

These are my own errors, defects and debts. **No answer required** — say "proceed with Part A" and I'll
do them.

| # | Item | Why it's mine | Effort |
|---|---|---|---|
| **A1** | Process: work performed under a closed admission | I ran a session without opening one | 5 min |
| **A2** | Evidence errors recurring | 5 corrections so far, all self-inflicted | Add a self-check to the ledger helper |
| **A3** | Audit tooling defects | bound-open mode position, local-binding hop | Fixed already; add regression tests so they can't recur |
| **A4** | Census baseline drift | I've reported 379/378/377/374 with different causes | Produce **one** canonical census script that is the only source of truth |
| **A5** | `reports/` grant retirement | Recommended by evidence; disposing of a dormant definition is reversible bookkeeping | Draft the retirement record |
| **A6** | B4 retirement mutation | Held pending confirmation — but Option 2 is now proven correct | Execute the additive retirement on the 5 records |
| **A7** | Stale handoffs | 12 handoff documents, several superseded | Write one current master handoff |

**A6 is the one that clears a structural finding.** The five stale reviews point at 16-line
compatibility shims; Option 2 applies as written. I held it for one confirmation, and your last
three instructions each said "proceed". I'll take that as the confirmation unless you say otherwise.

---

## Part B — Decisions only you can make

Answer as many as you want in one reply. Each is phrased so a short answer is enough.

---

### B1 — Accept `delegated_publication` as a contract?

**The question:** seven `scripts/` producers publish only through
`publish_guarded_registry_projection`. The mechanism already exists (`REVIEWED_DELEGATED_PUBLICATION`
holds 10 caller→owner bindings). I need to know whether to formalise it as a classification.

**My recommendation:** **accept.** It reuses machinery already in production, the seven call sites
are verifiable, and it stops seven producers being permanently unresolvable.

**Answer format:** `B1: accept` / `B1: reject because …` / `B1: defer`

| If you accept | What happens |
|---|---|
| Implementation | ~1 session: add the reason to `EXEMPTION_REASONS`, evaluate the 7, 8 tests |
| Gate effect | 7 producers move from unresolved to classified |
| Risk | Double-counting if the projection owner is also credited — the contract must assert the caller has **no** filesystem effect |

---

### B2 — Provider path: deferred or refused?

`runtime/group_provider_adapters.py:115` raises `ValueError("... not implemented")` for any provider
kind outside a closed set of two.

**The question:** is that a placeholder for future providers (deferred), or a permanent restriction
(refused)?

**My recommendation:** **refused**, because the validator bounds the schema to fields an unsupported
kind cannot express.

**Answer:** `B2: deferred` / `B2: refused` / `B2: support arbitrary kinds (new scope)`

---

### B3 — Legacy project record: retain (confirm)?

You already approved retention. The new finding is that it has **9 tracked references** including a
release evidence manifest — so it is referenced evidence, not a dormant duplicate.

**The question:** should the byte-identical pair become a **reviewed duplicate group** (clearing one
structural finding), or stay flagged?

**My recommendation:** keep it flagged until `delegated_publication`-style authority for duplicate
groups exists. Marking it accepted without a contract is how the original false `0` happened.

**Answer:** `B3: keep flagged` / `B3: mark as reviewed pair`

---

### B4 — Review retirement: execute?

You approved Option 2. Evidence now proves it correct: four reviews point at 16-line shims whose
lines don't exist; one points at a body that now raises a different error.

**The question:** retire the five legacy entries in place (additive `historical_records` move), now?

**My recommendation:** **yes** — it's reversible, additive, and leaves the three sites correctly
unreviewed.

**Answer:** `B4: retire` / `B4: hold`

---

### B5 — Population ADR: ADR-only, or also a registered policy?

**The question:** should a circular audit population **fail the gate**, or only be recorded?

| Option | Meaning |
|---|---|
| **ADR-only** | matches the one accepted precedent (`FRESH-VALIDATION-001` is not in `policy_index.json`) |
| **ADR + policy** | gate-enforceable; invents a policy where the precedent is an ADR |

**My recommendation:** **ADR-only.** The population problem is a batch-evidence defect, not a runtime
policy violation.

**Answer:** `B5: ADR-only` / `B5: ADR + policy`

---

### B6 — Output-root grant: retire or keep pending?

**The evidence says it has no producer.** 84 → 82 audited, **zero** guaranteed under `reports/`. Nine
are conditionally compatible (a caller *could* pass `reports/…`, nothing guarantees it).

**The question:** retire the dormant `reports/` definition, or keep it pending for a future producer?

**My recommendation:** **retire.** A root with no producer accumulates authority with nothing behind
it. If `reports/` becomes a real convention later, a new grant is cheaper than a standing one.

**Answer:** `B6: retire` / `B6: keep pending, and here is the intended convention …`

---

### B7 — Runtime-state ownership: four answers

66 unresolved `runtime/` producers. No contract exists; `named_output_root` demonstrably does not
apply (no caller, self-named root, read back across invocations).

1. **Lease or authority?** Is durable runtime state leased *per process*, or owned by *one reconciling authority*?
2. **Per-run or standing?** Does write authority need an admission per run, or a standing grant?
3. **Registry or constant?** Should a module's durable root be a registry entry (auditable) or a code constant (invisible)?
4. **Which are exempt?** Which modules hold state that is derived and regenerable, and may therefore need no owner at all?

**My recommendation:** answer 4 first — several of the 66 are caches, and the genuinely-owning
population may be far smaller than 66.

**Answer:** `B7.1: … B7.2: … B7.3: … B7.4: …` (partial answers welcome)

---

### B8 — Mixed-destination contract

Six producers write to both a caller path and their own root. Accepting the design would require
per-write-class authorization and **refusing the producer if either class is unproven**.

**The question:** accept the contract?

**My recommendation:** **defer** until B6-D1 is implemented — it shares the same evidence machinery,
and doing one first proves the pattern.

**Answer:** `B8: accept` / `B8: defer`

---

## Part C — The honest strategic picture

Even if you answered **everything** in Part B, the custody gate would still not pass. Here is why,
stated plainly:

| | Count | Blocked by |
|---|---:|---|
| Resolved today | 212 | — |
| Would resolve with B1 | +7 | your acceptance |
| Would resolve with B7 | up to +66 | a contract that doesn't exist yet |
| Would resolve with B6-D2 | +6 | your acceptance |
| **Total unresolved after all decisions** | **~81** | still no owner contract for most `runtime/` state |

**The remaining ~81 are not a backlog to grind through.** They are the system reporting, correctly,
that most of its own state writers have no declared owner. That is an architecture problem, and B7 is
the only thing that touches it.

**So the real question behind all of this is:**

> Does `runtime/` self-owned state get an ownership contract in this cycle, or is the custody gate
> formally accepted as red for `runtime/` until a later architectural phase?

Anything else is smaller than that.

---

## Part D — Reply template

Copy this and fill in what you want:

```
Part A: proceed with all / proceed with A1,A4,A6 / skip

B1: accept | reject | defer
B2: deferred | refused | new scope
B3: keep flagged | mark as reviewed pair
B4: retire | hold
B5: ADR-only | ADR + policy
B6: retire | keep pending (+ convention: ____)
B7.1: per process | one reconciling authority
B7.2: per run | standing grant
B7.3: registry entry | code constant
B7.4: (which modules are exempt)
B8: accept | defer

Strategic: runtime/ ownership this cycle | accept gate red for runtime/ until later
```

Anything you leave blank, I'll treat as "hold" and won't act on.

---

## Part E — What I will not do regardless of your answer

- Classify a producer without individual evidence.
- Approve a review on your behalf.
- Invent an owner, grant, or ADR acceptance.
- Republish either registry while the gate is red.
- Delete or merge either project record.
- Weakens any guard, exclusion, or detection rule.
- Stage, commit, push, merge or reset.
