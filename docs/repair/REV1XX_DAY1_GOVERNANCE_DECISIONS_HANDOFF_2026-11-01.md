Rev1.xx Day1 — governance decision resolution — 2026-11-01

Continues `REV1XX_DAY1_CONTRACT_HARDENING_HANDOFF_2026-11-01.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing staged, committed, pushed, merged or reset |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036446` |
| Source changed | **none** |
| ADRs accepted | **none** (1 pre-existing, 4 still proposed) |
| Reviews written | **none** |
| Registries | **not republished** |
| Project records | **both retained, untouched** |
| Verdict | **blocked at decision boundaries** |

The deliverable is the decision matrix:
`docs/repair/REV1XX_DAY1_GOVERNANCE_DECISION_MATRIX_2026-11-01.md`.

---

## 1. Accepted findings preserved

Verified in this session, not assumed:

| Finding | Preserved | Evidence |
|---|---|---|
| Single-assignment path provenance fix | ✅ `_path_bound_name` present, 2 references | `runtime/effect_surface.py` |
| Five regression tests | ✅ `test_effect_surface.py` 20 passed | run below |
| Census 377 / 214 / 163 / 1709 | ✅ reproduced | `docs/repair/evidence/day1-governance-evidence.json` |
| 151-pass, 2-failure baseline | ✅ both failures still present and documented | §6 |
| 298 custody / 21 structural | ✅ neither suppressed nor reclassified | same evidence file |
| D1 site findings + ledger helper | ✅ unchanged; helper used for every ID this session | `day1-ledger_tools.py.txt` |

---

## 2. Third evidence correction

While producing B3 evidence I found that a claim I made in the previous handoff is **false**.

I had written that the legacy project record was referenced by nothing and was a "dormant
duplicate". `git grep` finds **9 references**, including
`evidence/release-runs/rel-0.6.2-0a059f670913/product-manifest.json` — a **release evidence
manifest**.

Corrected by append-only annotation `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036447` and
inline in the source handoff. The consequence is material: the legacy record is **referenced
retained evidence**, and retention is the correct default, not an open question about whether any
retention role exists.

That is the third correction of my own statements in this gap. Each came from checking a claim I had
already published rather than from new external information.

---

## 3. Decision matrix summary

Full reasoning, alternatives and consequences: the matrix document. Table form:

| ID | Question | Recommended | Approval needed | Unblocks |
|---|---|---|---|---|
| **B1** | Accept review-evidence contract | **A** — accept as proposed | Owner | 9 D1 reviews, B4 |
| **B2** | Provider path deferred or refused | **B** — refused by design *(product call)* | Product owner | 1 review |
| **B3** | Legacy project record | **A** — retain as referenced evidence | Migration owner | 1 structural finding |
| **B4** | Review migration | **2** — re-review, scoped to the 5 stale | Owner | 5 stale reviews |
| **B5** | Population ADR registration | **A** — ADR only (matches the one accepted precedent) | Owner | Future batch evidence |
| **B6** | Output-root + revocation | **Accept, then a 6-producer batch** | Owner | 84 `scripts/` producers |
| **B7** | Runtime-state ownership | **Answer four questions first** | Owner | 66 `runtime/` producers |
| **B8** | 163 unresolved producers | **No action — it is the remainder** | — | — |

**B8 is not work.** It is `scripts/ 84 + runtime/ 66 + .px/skills 13`, and it resolves only when B6
and B7 do. Chasing a target count here is what produced the original false `0`.

---

## 4. Technical findings vs. architectural decisions

Separated explicitly, because the distinction is what this phase exists to make:

**Technical findings (already settled, no approval needed):**

- the bound-open read defect and its five tests;
- the D1 site-level dispositions (9 implemented, 1 ambiguous);
- the mixed-write discovery behaviour;
- the census and both test failures;
- the nine references to the legacy record.

**Architectural decisions (owner):** B1, B4, B5, B6, B7.
**Product decision:** B2 (does a provider roadmap exist?).
**Ownership decision:** B3 (migration authority).

---

## 5. What I did not do

- **No ADR accepted.** B1/B5/B6 remain `proposed`. An acceptance line I wrote myself would be the
  fabricated approval the instruction forbids.
- **No policy registered.** `policies/policy_index.json` unchanged at 32 entries.
- **No review written.** The authority field still does not exist.
- **No producer classified.** 163 remain unresolved.
- **No project record touched.** Both retained; duplicate detection untouched.
- **No registry published.** Custody gate still 298.
- **Nothing staged, committed, merged, pushed or reset.** HEAD unchanged at `a4bddfde`.

---

## 6. Validation

| Check | Value |
|---|---:|
| Producers | 377 |
| Resolved / unresolved | 214 / 163 |
| Effect-surface records | 1709 |
| Custody findings | 298 |
| Structural errors | 21 (17 of 21 items failing) |
| `test_effect_surface.py` | 20 passed, 1 failed |
| Ledger | `valid: True` |

Both known failures documented separately, as required:

1. `test_every_executable_effect_surface_is_owned_and_bounded` — the expected gate failure: stale
   registry plus 163 unresolved producers. It cannot pass while B6/B7 are undecided.
2. `test_legacy_evidence_receipts_are_still_discoverable` — missing
   `.engineering-bootstrap/test-evidence/rev1xx-w1-project-map-bridge-identity/receipt.json`; fails
   identically in isolation and is unrelated to custody.

**Newly introduced failures: none** — no source or test file changed this session.

---

## 7. Next phase

The next session can proceed **without inventing authority** once four answers exist:

1. **B1 = accept** — unblocks 9 reviews and the structural marker category.
2. **B3 = retain** — settles the duplicate, already the safest default.
3. **B6 = accept + 6-producer batch** — the largest single unlock (84 producers).
4. **B4 = option 2** — makes the five stale reviews resolvable.

B2, B5 and B7 can remain open without blocking anything above.

**Do not** begin B8, republish either registry, or register the output-root policy before its
acceptance is recorded.
