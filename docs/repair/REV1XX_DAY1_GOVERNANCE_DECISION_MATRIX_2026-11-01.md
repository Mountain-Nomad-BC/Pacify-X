# PX-OS-1067 — Governance decision matrix

**Eight blockers, their evidence, the decision required, and what happens after each is made.**

| | |
|---|---|
| Generated | 2026-11-01, from `docs/repair/evidence/day1-governance-evidence.json` |
| HEAD | `a4bddfde` — nothing staged, committed or pushed |
| Census | 377 producers · 214 resolved · **163 unresolved** · 1709 records · 298 gate findings · 21 structural |
| ADRs | 1 accepted (2026-10-03), **4 proposed** |
| Policies registered | 32 |

This document **makes no decision**. It converts each blocker into a reviewable question with a
recommendation, so the next phase can proceed without anyone inventing authority.

---

## Dependency graph

```
B1 review authority ──┐
                      ├──> B4 migration option ──> 9 D1 reviews writable
B2 provider decision ─┘                              │
                                                     v
B6 output-root acceptance ──────────────> 84 scripts/ producers resolvable
                                                     │
B7 runtime-state ownership ─────────────> 66 runtime/ producers resolvable
                                                     │
B3 legacy record ──> (structural duplicate finding cleared)
                                                     v
B5 population registration ─────────────> B8 = 163 unresolved producers
```

**B8 is last by construction.** It is the remainder after B6 and B7, not a task of its own. Nothing
in this document classifies a producer.

---

## B1 — Review-authority acceptance

| | |
|---|---|
| **Dependency** | Blocks B4 and the 9 writable D1 reviews |
| **Authority** | Owner only. The contract asserts architectural intent. |
| **Evidence** | `ADR-REV1XX-REVIEW-EVIDENCE-001.md` (proposed). Registry `registry/incomplete_finding_reviews.json` has 32+ records with `{id, path, line, rule, classification, rationale}` and **no authority field, no body fingerprint**. |

**The defect, precisely.** A review currently records *what was decided* and *why*, but not *who
decided* or *which bytes were judged*. The finding ID is content-derived, so a review can only ever
match a body it did not fingerprint. That is why 5 reviews are stale and unrecoverable.

**Alternatives**

| Option | Provenance | Audit history | Reversible | Cost |
|---|---|---|---|---|
| **A. Accept as proposed** — `body_sha256`, named `authority`, `supersedes` chain, additive `retired` | Full: each review names who and which bytes | Complete; nothing deleted | Yes — retirement is additive | Write contract module + 10 tests |
| **B. Accept with advisory authority** — `authority.reference` may be a handoff line rather than an event | Partial: a prose reference is not verifiable | Complete | Yes | Same |
| **C. Reject; extend the existing flat schema** with `body_sha256` only | Partial: still no authority field | Complete | Yes | Smallest change, leaves intent unverifiable |

**Recommendation: A.** B re-introduces unattributable review; C leaves the exact gap that makes the
five stale reviews unrecoverable.

**Required approval:** an owner instruction accepting `ADR-REV1XX-REVIEW-EVIDENCE-001.md`, naming
the §2.3 migration option and answering §6.2 (`delegated_reviewer` admissibility).

**Acceptance tests:** the 10 in ADR §5 — body change stops matching; `automated` cannot carry
`protocol_contract`; retirement is additive; missing `body_sha256` is rejected, not defaulted.

**Remaining uncertainty:** whether `delegated_reviewer` exists as a role at all.

---

## B2 — Provider-path product decision

| | |
|---|---|
| **Dependency** | Blocks one D1 review (`b161c45343f815d36873`) |
| **Authority** | Product/owner. This is a capability question, not an engineering one. |
| **Evidence** | `runtime/group_provider_adapters.py:113-115`, reproduced this session. |

```python
if not ((row["kind"] == "llama_cpp_router" and row["adapter_id"] == "llama-cpp-stream") or
        (remote and (row['kind'] == 'remote_provider' or row['adapter_id'] == 'custom-openai-chat'))):
    raise ValueError("configured group provider path is not implemented")
```

**Verified runtime consequences.** The validator accepts exactly two provider shapes and raises for
everything else, *after* the schema check at `:111` has already confirmed the row is structurally
valid. So a configuration can pass shape validation and still be refused. The message says "not
implemented", not "invalid" — the code knows the shape and declines the capability.

**Alternatives**

| Option | Meaning | Consequence |
|---|---|---|
| **A. Deferred** — more provider kinds are planned | Record `classification: incomplete`, keep the raise | The finding stays open until the kinds land |
| **B. Refused by design** — only these two kinds are supported | Record a deliberate restriction; rewrite the message to say so | Finding closes with evidence |
| **C. Unify** — support arbitrary `kind` via a registry | Implementation work, new surface | Out of scope for a review |

**Recommendation: B.** The validator bounds the schema to a closed set (`fields` at `:108-110`), and
an unsupported kind cannot be expressed with the required fields anyway. But **this is a product
question I cannot answer from source** — if a roadmap exists for more providers, A is correct.

**Required approval:** one of "deferred" or "refused by design".

**Acceptance tests:** if B, one test asserting an unsupported kind raises a *restriction* message and
that the supported kinds still validate.

**Remaining uncertainty:** whether a provider roadmap exists.

---

## B3 — Legacy-record retention authority

| | |
|---|---|
| **Dependency** | Clearable independently; clears one structural duplicate finding |
| **Authority** | Control-directory migration owner |
| **Evidence** | `docs/repair/evidence/day1-governance-evidence.json` — and it **corrects an earlier claim of mine**. |

| Fact | Value |
|---|---|
| `.agentic_engineering_os_px/project-record.json` | exists, **untracked** |
| `.engineering-bootstrap/project-record.json` | exists, **tracked** |
| Byte-identical | **yes** |
| Sources referencing the legacy path | **9** — including `evidence/release-runs/rel-0.6.2-…/product-manifest.json` and `docs/architecture/data/source_exclusions.json` |

**This overturns what I reported previously.** I stated "no source reads the legacy record" and "it
satisfies no stated retention role". Both are wrong: the legacy path is referenced by nine files, at
least one of which is a **release product manifest** — a recorded evidence path. That makes the
legacy file *referenced retained evidence*, not a dormant duplicate.

**Alternatives**

| Option | Requires | Consequence |
|---|---|---|
| **A. Retain as evidence (recommended default)** | The retention clause already covers referenced evidence | Duplicate finding persists by design until an audit rule accepts it as a reviewed pair |
| **B. Archive then remove** | Migration owner + a recorded evidence-reference rewrite | Duplicate clears; every referencing manifest must be regenerated, which is a publication act |
| **C. Exclude from duplicate detection** | Nothing — and forbidden | Weakens the gate |

**Recommendation: A.** The legacy record is referenced by a release manifest. Under the existing
contract it qualifies as retained evidence, and "default to preservation until authorized" is the
stated instruction.

**Required approval:** confirm A (retention), or authorise B with a named migration owner.

**Acceptance tests:** if A, add a reviewed duplicate-group classification for the pair recording why
the byte identity is expected — **which requires B1's authority field**.

**Remaining uncertainty:** whether the release manifest's reference is live or historical.

---

## B4 — Review migration option

| | |
|---|---|
| **Dependency** | B1 (contract) and the 5 stale reviews |
| **Authority** | Owner |

| Option | Provenance of legacy reviews | Audit history | Reversible | Effect |
|---|---|---|---|---|
| **1. Grandfather** | None — legacy records keep no `body_sha256` | Full | Yes | 5 stale reviews remain permanently unretirable; the gate can never clear them |
| **2. Re-review** | New records with full provenance | Full + new | Yes | Every legacy finding becomes unreviewed until re-decided |
| **3. Freeze** | Legacy immutable, new format only going forward | Full | Yes | Mixed-format registry; stale entries remain unexplained |

**Evidence for the choice:** the 5 stale reviews exist *because* legacy records carry no body
fingerprint. Option 1 leaves that condition permanent; option 3 leaves the 5 entries unexplained
forever. Only option 2 makes the stale set resolvable.

**Recommendation: 2, scoped.** Re-review the five stale sites only, not all 32 legacy records.
Re-reviewing the whole registry would discard verdicts that still match their bytes — the 27 current
records are not stale and their IDs still resolve.

**Required approval:** migration option 2, scoped to the stale set.

**Acceptance tests:** the five stale IDs are absent from the new set and their sites appear
unreviewed; re-reviewing one restores a matching record; the historical entries remain loadable.

**Remaining uncertainty:** whether retiring a legacy record requires a ledger event (ADR §6.3).

---

## B5 — Population ADR registration

| | |
|---|---|
| **Dependency** | Independent; enables correct future batch evidence |
| **Authority** | Owner acceptance + `policies/policy_index.json` entry |
| **Evidence** | ADR §1 premise proven live: **123 of 123** live `scripts/` producers attributed to batch 2, **zero** to an earlier audit — the population is underivable from the overlay. |

**Validation against actual behaviour.** The ADR claims the population is circular. Confirmed:
`day1-batch2-evaluate.py.txt` reads `DECLARED_OUTPUT_AUDIT_SOURCE` to decide what it judged, and that
table is only written after verdict acceptance. No mechanism exists to snapshot before evaluation.

**Registration requirements.** `policies/policy_index.json` (32 entries) indexes **policies**, each a
`policies/*.json` with `id`, `version`, `status`, and `applies_to`. The population ADR is an
**architecture** contract, not a policy — the accepted ADR (`FRESH-VALIDATION-001`) is a `.md` in
`docs/adr/` and is **not** in the policy index.

**So there are two possible readings, and they differ in consequence:**

| Option | Registration | Consequence |
|---|---|---|
| **A. ADR only** — status line changes to accepted | `docs/adr/` | Consistent with `FRESH-VALIDATION-001`; no gate enforces it |
| **B. ADR + policy** — also a `policies/*.json` in the index | `policies/policy_index.json` | Gate-enforceable, but invents a policy where the precedent is an ADR |

**Recommendation: A**, matching the only accepted precedent. B is only correct if the owner wants the
gate to enforce population provenance, which is a larger decision.

**Required approval:** ADR acceptance (option A), or A+B with an explicit policy definition.

**Acceptance tests:** the 10 in ADR §7. None can run until the status is accepted.

**Remaining uncertainty:** whether a recurrence of the circular population should *fail the gate* or
merely be recorded. That is the A/B question.

---

## B6 — Output-root acceptance

| | |
|---|---|
| **Dependency** | Blocks 84 `scripts/` producers |
| **Authority** | Owner acceptance; then a representative batch |

**Revocation contract — all ten points now specified** (ADR §9):

| # | Point | Where |
|---|---|---|
| 1 | Who can grant | §9.1.1 |
| 2 | Who can revoke (names the grant, not the root) | §9.1.2 |
| 3 | Identity binding `(root, producer, source_sha256)` | §9.1.3 |
| 4 | Expiry vs. revocation | §9.1.4 |
| 5 | Active writes during revocation — checked at write, not process start | §9.1.5 |
| 6 | Queued / retrying writes re-check | §9.1.6 |
| 7 | Ownership transfer as revoke-then-grant | §9.1.7 |
| 8 | Retained outputs never deleted by revocation | §9.1.8 |
| 9 | Replay resolves `unresolved` from the revocation record | §9.1.9 |
| 10 | Conflicts fail closed | §9.1.10 |

Eight revocation tests specified (§9.2).

**Remaining acceptance conditions**, beyond signing off:

1. **The root registry artifact does not exist.** `registry/producer_output_roots.json` is proposed,
   not defined. An empty registry is a valid starting state and must be created under its own
   admission.
2. **A representative batch is required before scale.** The instruction says start small; I recommend
   the 6 `scripts/` generators from batch 2 that the predicate already qualified, because their
   correct outcome is *known* — that makes the contract testable rather than open-ended.
3. **No producer may be reclassified as a side effect.** Acceptance grants the contract, not any
   classification.

**Recommendation:** accept the contract; create the empty registry; run the representative batch;
only then consider the remaining 78.

**Required approval:** acceptance of `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` including §9.

**Acceptance tests:** §4 negatives (7) + §9.2 revocation (8) = 15.

---

## B7 — Runtime-state ownership

| | |
|---|---|
| **Dependency** | Blocks 66 `runtime/` producers |
| **Authority** | Owner — no contract exists |
| **Evidence** | `ADR-REV1XX-RUNTIME-STATE-OWNERSHIP-001.md`; 66 unresolved `runtime/` producers |

**Why it cannot reuse B6.** Established from source in the ADR: a runtime module names its own root
(`ROOT / "registry"`), no caller names the container, and most modules read back the state they wrote
on the next run. `named_output_root` requires the opposite of all three.

**What runtime evidence shows.** The five existing mechanisms (scope lease, effect intent, resource
lifecycle, recoverable reclamation, guarded projection) each bound a *task*, *operation*, *allocation*
or *artifact* — none establishes who owns a module's durable directory.

**The four questions that must be answered before any producer here can be classified:**

1. Is durable runtime state leased per process, or owned by one reconciling authority?
2. Does write authority require an admission per run, or a standing grant?
3. Is a module's durable root a registry entry (auditable) or a code constant (invisible)?
4. Which modules are exempt because their state is derived and regenerable?

**Recommendation:** answer 1–4 before designing further. Question 4 is likely to shrink the 66
substantially — several are caches whose state is regenerable, and those may not need an owner at all.

**Required approval:** answers to the four questions; then a design pass.

**Remaining uncertainty:** the size of the genuinely-owning population.

---

## B8 — The 163 unresolved producers

| | |
|---|---|
| **Dependency** | B6 (84 `scripts/`) and B7 (66 `runtime/`) and discovery (13 `.px/skills`) |
| **Authority** | Derived — no separate decision |

Reproduced: `scripts/` 84 · `runtime/` 66 · `.px/` 13.

**This is not a task.** It is the arithmetic remainder once B6, B7 and the `.px/skills` discovery
question are resolved. Forcing resolution before those contracts exist is exactly what produced the
first false `0` in this gap.

**The 13 `.px/skills`** are partly already understood: one discovery false positive was fixed last
session, one is a deliberate exception class, and the remainder are self-resolved roots that B6 may
cover once granted.

**Recommendation:** do nothing here. Re-evaluate after B6 and B7.

---

## Decision summary

| ID | Decision | Recommended | Approver |
|---|---|---|---|
| B1 | Review-evidence contract | **Accept A** | Owner |
| B2 | Provider path | **B (refused)** unless a roadmap exists | Product owner |
| B3 | Legacy project record | **A (retain)** | Migration owner |
| B4 | Review migration | **2, scoped to the 5 stale** | Owner |
| B5 | Population ADR | **A (ADR only)** | Owner |
| B6 | Output-root + revocation | **Accept, then 6-producer batch** | Owner |
| B7 | Runtime-state ownership | **Answer 4 questions first** | Owner |
| B8 | 163 producers | **No action — derived** | — |

**If you answer only four things:** B1=A, B3=A, B6=accept, B4=option 2. Those four unblock the
structural gate and 84 producers; the rest improve integrity without changing any gate.

---

## What this document does not do

No ADR was accepted, no policy registered, no review written, no producer classified, no registry
published, no project record touched, nothing staged or committed. The three previously accepted
findings (path-provenance fix, census, test baseline) are preserved unchanged.
