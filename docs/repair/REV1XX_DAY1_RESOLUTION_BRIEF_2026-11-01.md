# PX-OS-1067 — Resolution brief

**What remains, what must be decided, and what order will actually unblock it.**

| | |
|---|---|
| Generated | 2026-11-01, from a live census (not from a prior handoff) |
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — **nothing committed, staged or pushed** |
| Session chain | batch 1 → batch 2 → structural correction → review contract → architecture decisions |
| Verdict | **blocked on decisions, not on defects** |

---

## 1. Where the gap actually stands

Measured now, on this tree:

| | Value |
|---|---:|
| Effect-surface records | 1712 |
| Discovered producers | 378 |
| Resolved | 214 |
| **Unresolved** | **164** |
| Gate errors (custody) | 298 |
| Structural audit errors | **21** (17 of 21 audit items failing) |
| Focused tests | 51 passed, 1 failed |
| Registries republished | **no** |
| ADRs accepted | **0 of 3** |

The one failing test is `test_every_executable_effect_surface_is_owned_and_bounded`. It cannot pass
until the 164 unresolved producers are resolved **and** the registry is republished. Both are
explicitly out of scope for every session so far. **That failure is the gap, not a symptom of it.**

---

## 2. Decisions you need to make

Seven decisions block the gap. Six need one sentence each from you; one needs a contract approval.

### D1 — Classify ten incomplete-implementation findings *(structural gate)*

Twelve findings are unreviewed. Two are already proven implemented (the `add_note` failure-recording
guards). The other ten fall into three groups, and **one ruling per group settles them**:

| Group | Count | Sites | The question |
|---|---:|---|---|
| Empty exception-class bodies | 8 | `semantic_powershell_source.py:35`, `usage_memory.py:63`, `yaml_subject_files.py:251`, `inventory_repair_reconciliation.py:73`, `test_file_lock_thread_custody.py:43`, `test_gemini_protocol.py:69`, `test_gremlin_composition.py:145`, `test_workflow_worker.py:141` | Is `class Foo(Exception): pass` an accepted construct, or does every one need a body? |
| Abstract adapter base | 1 | `group_provider_adapters.py:115` | Is `raise NotImplementedError` in a decorator shim an interface contract, or unfinished? |
| Test double | 1 | `test_tie_fusion.py:139` | Is a `NotImplementedError` in a test double a deliberate unexercised stub, or an unfinished test? |

**Why I cannot answer these:** the classification asserts *intent*. The source shows an empty body
— that is a shape, not a decision. Marking them `protocol_contract` because they look like other
`protocol_contract` entries would be manufacturing the endorsement.

**What I need:** for each group, the classification to record (`protocol_contract` /
`safe_degradation` / `expected_control_flow`) **and who is asserting it**, so the review record names
a real authority.

---

### D2 — Legacy `project-record.json`: retained or removable?

Two byte-identical files exist:

```
.agentic_engineering_os_px/project-record.json   ← written here, read here
.engineering-bootstrap/project-record.json       ← read by nothing
```

Established from source:

* writes go to a **canonical literal** (`project_revision_succession.py:593`);
* `control_path()` is "the only sanctioned write target" (`legacy_write_allowed: False`);
* **no code reads the legacy copy** — every reference resolves canonically first;
* therefore the legacy file is a **dormant duplicate**.

Not established: whether the control-directory policy's "retained history and immutable evidence"
clause covers *this* file. It is not a receipt and no recorded path references it.

**Options**

| Option | Consequence | Risk |
|---|---|---|
| **Retain** (declare it accepted history) | Duplicate stays; the structural audit keeps flagging it until an audit rule accepts it | Two sources of truth for a project record |
| **Remove** (migration, not deletion-by-me) | Duplicate group disappears; one canonical file | If any consumer resolves it by absolute path, that consumer breaks |
| **Exclude from duplicate detection** | Gate goes quiet | **Weakens the gate — not recommended** |

**What I need:** retain or remove. If remove, who owns the migration and under which admission.

---

### D3 — Review-evidence migration: grandfather, re-review, or freeze?

Five reviews are stale because review IDs are content-derived but the registry **stores no
fingerprint of the reviewed body**. Staleness is detectable; the reviewed source is not
reconstructible. The proposed contract (`ADR-REV1XX-REVIEW-EVIDENCE-001.md`) fixes this going
forward but cannot repair the past.

| Option | Meaning | Cost |
|---|---|---|
| **Grandfather** | Legacy reviews stay as-is, marked unattributed; they can never be retired with evidence | Low cost, permanent ambiguity |
| **Re-review** | Every legacy finding becomes unreviewed again | Highest integrity, highest effort |
| **Freeze** | Legacy set immutable; new format only for new reviews | Middle ground, mixed-format registry |

**What I need:** the option, plus whether `authority.kind: delegated_reviewer` is admissible.

---

### D4 — Approve `ADR-REV1XX-PREVERDICT-POPULATION-001.md`

The batch-audit population is circular: the evaluator derives what a batch judged from the overlay,
and the overlay only records an audit *after* its verdict is accepted. Proven against the live
registry — **all 123** live `scripts/` producers are attributed to batch 2, **zero** to an earlier
audit. The original split is unrecoverable.

The ADR is implementation-ready (membership snapshot, fingerprints, evaluator identity, closed
exclusion vocabulary, canonical serialisation, immutability, replay rules, 10 named regression tests).
I stopped short of implementing it because `docs/adr/` is a status-tracked process and
`policies/policy_index.json` is the active-contract registry — implementing unapproved would bypass
the process the ADR itself documents.

**What I need:** approval to implement. Nothing else is missing.

---

### D5 — Producer ownership contracts (the largest item)

164 unresolved producers, ranked by what must exist before any can resolve:

| Rank | Family | Count | Missing contract | Can unblock? |
|---|---|---:|---|---|
| 1 | `scripts/` generators writing to self-resolved roots | 84 | `named-output-root` (see `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md`, proposed) | **Yes** — needs the ADR approved |
| 2 | `.px/skills` producers | 13 | partly discovery, remainder self-resolved roots | After rank 1 |
| 3 | `runtime/` self-owned durable state | ~61 | lease / intent / lifecycle owner — **does not exist for most** | **Not yet** — needs a new ownership contract |
| 4 | `gremlin` + `rollout` | ~6 | per-file review | Individually |

**Rank 3 is the real architectural hole.** Those modules *are* the system's state writers, and no
lease or lifecycle owner exists to cite. Declaring them `declared_output_target` would be false;
`exempt` requires an owner that has never been created. Resolving them is a design decision, not a
labelling pass.

**What I need:** approve `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` for rank 1; decide whether rank 3
gets an owner contract this cycle or is formally deferred.

---

### D6 — Discovery coverage: ledger delegation is invisible

Nine `scripts/` files publish exclusively through `append_events` / `append_chained_event` and are
**not discovered as producers at all**. They are correctly not producers — the ledger owns them —
but discovery cannot distinguish "delegates every write to an owner" from "does not write". A future
producer writing *both* through the ledger and to its own root would also be invisible.

**What I need:** whether to open a discovery-contract ticket now or accept the gap explicitly.

---

### D7 — Is the custody gate allowed to stay red?

The custody gate cannot pass until unresolved reaches **zero** and the registry is republished. With
ranks 1–4 above, that is not reachable in one cycle.

**What I need:** either
- **(a)** accept a red custody gate as the documented state until rank 3 is contracted, or
- **(b)** authorise a bounded republish policy (e.g. publish resolved subsets under their own
  admission) — which would be a new contract, not a workaround.

Doing neither leaves the repository permanently un-publishable.

---

## 3. What is already done and will not need repeating

| Work | State |
|---|---|
| `scripts/` family audited (123 producers) | 34 qualified, 89 unresolved with exact failing conditions |
| `.px/skills` family audited | 29 qualified, 13 unresolved |
| 10 discovery/evaluator defects fixed | path-expression opens, read-mode opens, bare `copy`, reused handles, `str.replace`, silent non-write skips, `_local_origin`, scope selectors, order-dependence, precedence ordering |
| False evidence corrected | two correction events; structural integrity is **not** clean and is recorded as such |
| Producer census verified | HEAD vs working discovery, every delta attributed by name |
| Annotation counter | proven correct (bounded projection, not a bug) |

---

## 4. Suggested order

1. **D1 + D2** — cheapest, and they unblock the largest share of the structural gate.
2. **D4** — approving the population ADR lets one isolated mechanism land with 10 tests.
3. **D5 rank 1** — approving the output-root ADR makes up to 84 producers resolvable.
4. **D3 + D6** — contracts, not blockers for anything above.
5. **D7** — only matters once unresolved approaches zero.
6. **Registry republication** — its own admission, last.

---

## 5. Constraints still in force

Not done, and not to be done without explicit instruction:

- no producer classified without ownership evidence;
- no review written on your behalf;
- no ADR registered or accepted;
- no registry republished;
- no project record deleted, merged or excluded;
- nothing staged, committed, pushed, merged or reset;
- no certification.

---

## 6. If you want the shortest path to green

The custody gate is red for **two independent reasons**: unresolved producers (164) and a stale
registry. Neither is a bug. The minimum set that changes the verdict is:

> **D1** (structural item) + **D4 approval** + **D5 rank 1 approval** + a bounded republish decision
> from **D7**.

Everything else — D2, D3, D6, ranks 2–4 — improves integrity but does not change the gate.
