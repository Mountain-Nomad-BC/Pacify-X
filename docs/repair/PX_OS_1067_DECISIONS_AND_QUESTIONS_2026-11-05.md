# PX-OS-1067 — decisions and questions

**Date:** 2026-11-05
**HEAD:** `33edd1ec` (working tree intentionally dirty; nothing staged)
**Purpose:** collect the exact information needed to make the final push to a valid gate.

Every number below was measured from live code, not copied from an earlier card. Where an
earlier card was wrong, this document says so.

---

## 0. Where the campaign actually is

| Metric | Value |
|---|---:|
| Effect records | 1,652 |
| Producer paths | 377 |
| Mutating producers | 373 |
| Resolved | 241 |
| **Unresolved** | **132** |
| **Gate findings** | **315** |
| **Gate valid** | **false** |

**The single most important fact:** the 132 unresolved producers are **not 132 problems**.
They are 7 root causes, and only one of them is a genuine custody gap. The rest are stale
pins, stale grants, and producers with no custody contract at all.

| Root cause | Count | Type |
|---|---:|---|
| Stale reviewed pins | 68 | Authority |
| Predicate-unresolved (audited and rejected) | 44 | **Engineering + decision** |
| No custody contract at all | 9 | **Engineering + decision** |
| Stale delegation pins | 6 | Authority |
| Never-audited producers | 3 | Engineering |
| Stale output-root grants | 2 | Authority |
| **Total** | **132** | |

Registry publication is **downstream** of all of these. It is not an eighth blocker.

> **Note on the two stale grants:** `scripts/cleanup_python_caches.py` and
> `scripts/inventory/rehash_inventory_partitions.py`. The second became stale when the
> continuation repairs edited it; it was not in the earlier count of one.

---

## 1. The decision that unblocks the most

### D1 — What is the review standard for a stale pin?

**Why this is first:** 76 of the 132 unresolved producers (68 reviewed pins + 6 delegation
pins + 2 grants) are blocked by nothing but a stale fingerprint. If this decision is made, the
unresolved count drops from 132 to roughly 56 in one step.

**The measured situation:**

| Pin class | Count | Pinned bytes reachable in git history? |
|---|---:|---|
| Stale reviewed pins | 68 | **15 reachable, 53 unreachable** |
| Stale delegation pins | 6 | 0 reachable (owner hash matches neither HEAD nor working tree) |
| Stale output-root grants | 2 | 0 reachable |

**This is the crux.** For 15 producers, the reviewed bytes exist in a real revision — a
reviewer can diff them against current and decide. For 53, **no revision in the repository
holds the reviewed bytes at all**. They were reviewed against content that was never
committed, or was committed and then rewritten.

The 15 reachable ones (verified by searching every revision of each path):

```
runtime/capability_routing.py          runtime/release_boundary.py
runtime/coverage_assurance.py          runtime/studio_worker_launch.py
runtime/evidence_custody.py            runtime/test_runner.py
runtime/librarian_answer.py            runtime/tool_intake.py
runtime/operational_gap_ledger.py      scripts/build_cognitive_index.py
runtime/recovery.py                    scripts/clean_source_export.py
                                       scripts/generated_dependency_graph.py
                                       scripts/inventory/build_file_inventory.py
                                       scripts/inventory/merge_inventory_partitions.py
```

**Questions for the owner:**

1. **For the 15 reachable pins:** is a reviewer diffing *reviewed revision → current bytes*
   sufficient to re-pin, or is a fresh full review of the current file required?
2. **For the 53 unreachable pins:** what is the lawful path? Options:
   - (a) Commission a fresh review of current bytes (treats the old pin as void).
   - (b) Supply the original review artifacts from outside the repository.
   - (c) Leave them unresolved and disclosed.
3. **For the 6 delegation pins:** the *callers* are byte-exact and unchanged; only the
   *owner* (`runtime/guarded_registry_projection.py`) changed, because it was hardened. Is a
   review of the owner's hardening sufficient to re-pin all six at once, or does each caller
   need its own re-review?
4. **For the 2 grants** (`scripts/cleanup_python_caches.py` and
   `scripts/inventory/rehash_inventory_partitions.py`): both implementations were verified
   confined and non-destructive. Is that verification sufficient, or is a fresh review
   required?

**What I need to proceed:** a yes/no per class, plus the name of who reviews.

---

## 2. The largest genuine engineering surface

### D2 — What custody contract applies to the 53 producers with no valid custody?

This is **44 predicate-unresolved + 9 with no custody contract at all** = 53 producers.

- The **44** were audited by the declared-output-target predicate and **rejected**. They are
  not stale — the predicate looked at current bytes and said "this is not a caller-directed
  output."
- The **9** have no reviewed entry of any kind. They were never classified.

**Measured failing conditions (the 44):**

| Condition | Count |
|---|---:|
| `target_provenance` | 44 |
| `evidence` | 31 |

**What that means:** the predicate could not prove that every destination is caller-supplied.
These producers select their own destinations.

**By family:** 40 `scripts/`, 4 `runtime/` (of the 44).

**The 9 with no custody contract at all:**

```
runtime/confined_output.py                    scripts/inventory_repair_reconciliation.py
runtime/declared_output_target.py             scripts/probe_native_job_containment.py
runtime/gremlin/recovery_verifier_console.py  scripts/repair_operational_gap_ledger_delta.py
runtime/model_protocol_translate.py           scripts/resolve_operational_gap_ledger_orphan.py
runtime/secure_publish.py
```

> **Worth noting:** two of these — `runtime/secure_publish.py` and
> `runtime/confined_output.py` — are the *owners other producers delegate to*. The
> continuation repairs routed several producers' writes through `secure_publish`, yet
> `secure_publish` itself has no reviewed custody entry. That is a gap in the custody model,
> not a defect in those producers, and it is worth resolving first: if the shared publisher
> is not itself classified, every producer that delegates to it rests on an unclassified
> foundation.

**Effect shapes:** `path.write_text` (10), `replace` (7), `os.replace` (7),
`target.parent.mkdir` (6), `stream.write` (5), `write_text` (5), `path.open` (4),
`target.write_bytes` (4), `prepared.write_text` (4), `prepared.replace` (4).

**The architectural question** (this is the one the campaign has deferred since session 6):

> **Who owns durable state that only its own writers touch?**

Every candidate custodian is a writer *inside* the resource's own group, and registering a
writer as owner of what it writes is the inference the campaign forbids.

**Questions for the owner:**

1. Which of the three lawful options applies?
   - (a) Name an explicit custodian outside the group (must be a real, verified component).
   - (b) Record a multi-owner group with a concurrency contract (requires an ADR).
   - (c) Leave them unresolved and disclosed.
2. If (a): **which component?** I cannot invent one.
3. If (b): **who writes the ADR, and what does the concurrency contract say?**
4. Is there a subset of the 44 that is *not* durable state — for example producers that write
   only to a temp file they then publish? If so, a shared recognizer could resolve them
   without an ownership decision. **I can investigate this if you want it scoped.**

**What I need to proceed:** the option, and for (a) the component name.

---

## 3. Smaller, well-defined items

### D3 — The 3 never-audited producers

`scripts/archive_committed_wal.py`, `scripts/audit_source_archive.py`,
`scripts/benchmark_model_routes.py`.

These were never run through the declared-output-target predicate. **This is pure engineering
work** — I can run the predicate against them and report the verdict. No decision needed
unless the verdict is "rejected," in which case D2 applies.

**Question:** should I run the predicate on these three now? (Default: yes, it is read-only.)

### D4 — The 4 line-ending-only inert fingerprints

Verified independently: exact reviewed blob recovered, LF-normalized content byte-identical,
AST identical, bytes differ only by CRLF.

**Question:** does an authorized line-ending normalization policy exist, or should one be
written? **No such policy exists in `policies/` today.** Without it, these four cannot be
closed even though they are provably identical.

### D5 — The 99 remaining inert fingerprints

No recoverable reviewed source. **Blocked by missing evidence** — external artifacts or
independent re-review. No engineering action is available.

**Question:** are the original review artifacts available anywhere outside this repository?

### D6 — Test-group index regeneration

The AST budget defect that made regeneration *impossible* is fixed (2,150,000 → 2,300,000;
the capture needed 2,205,908). The remaining blocker is parser-identity staleness, which
requires a governed admission event.

**Question:** when repair intake closes, who mints the admission, and what scope does it need?
(It must cover `registry` for write.)

### D7 — Graph route acceptance

Routing proof exists; reviewed-authority registration does not.

**Question:** who accepts the route, and what evidence do they need beyond the existing
routing proof?

---

## 4. What I can do without any decision

If you want progress while the decisions are pending, these are lawful and useful:

1. **Run the predicate on the 3 never-audited producers** (D3) — read-only, may resolve up to 3.
2. **Scope the 44 predicate-unresolved producers** for a shared recognizer — identify which
   write only to self-created temporaries, which would shrink D2's scope.
3. **Prepare review packages** for the 15 reachable stale pins — exact diffs, so a reviewer
   can act without re-deriving anything.
4. **Re-run the census and suites** to confirm 241/132/315 still hold.

Say the word and I will do all four.

---

## 5. The honest bottom line

**Zero blockers is not reachable by engineering alone.** 76 of the 132 unresolved producers
are blocked by a fingerprint that only a reviewer can refresh. 53 need an architectural
decision about durable-state ownership. 99 inert fingerprints need artifacts that are not in
this repository.

What *is* reachable by engineering: the 3 never-audited producers, and possibly a subset of
the 53 if a shared recognizer applies. That is roughly 3–15 producers, not 132.

**The fastest path to a valid gate is D1.** One decision about the review standard unblocks
76 producers — more than half the remaining work — without touching a single line of code.

---

## 6. Corrections to earlier cards

Recorded so the next reader does not inherit a wrong premise:

1. **"312 findings are stale published-registry"** — wrong. Five distinct causes; 86 of the
   named producers were resolved.
2. **"`cleanup_python_caches.py` has no grant row"** — wrong. It has a row, and the row is stale.
3. **"Test-group index is stale on parser identity only"** — wrong. It was *crashing* on an
   exhausted AST budget. Fixed this pass.
4. **"All remaining work is owner-blocked"** — too broad. The 3 never-audited producers and
   the AST budget were engineering work, and the budget is now fixed.

---

## 7. Evidence index

| Artifact | Contents |
|---|---|
| `evidence/px1067-pass3-blocker-graph-2026-11-05.json` | Root-cause groups, dependency graph |
| `evidence/px1067-pass3-inert-disposition-2026-11-05.json` | Per-fingerprint disposition |
| `evidence/px1067-pass3-completion-2026-11-05.json` | Repairs, tests, before/after |
| `evidence/px1067-pass3-final-census-2026-11-05.json` | Canonical census |
| `evidence/px-os-1067-inert-fingerprint-dispositions.json` | The 103-row source |
| `evidence/day1-declared-output-target-reconciliation.json` | The predicate audit |
