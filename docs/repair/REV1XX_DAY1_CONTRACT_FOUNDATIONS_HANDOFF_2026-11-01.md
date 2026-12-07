# Rev1.xx Day1 — contract foundations — 2026-11-01

Continues `REV1XX_DAY1_ARCHITECTURE_DECISIONS_HANDOFF_2026-11-01.md` and the resolution brief.
Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing committed, staged, pushed, merged or reset |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036444` |
| Source changed | **none** |
| Registries | **not republished** |
| Project records | **both retained**, untouched |
| Verdict | **partial / blocked** |

**The custody gate remains red by decision (D7).** Nothing below weakens it.

---

## 1. Census reconciled — both reported figures were wrong

The instruction said two reports disagree: 379/210/169 versus 378/214/164. Reproduced from the
canonical implementations, **neither is the current value**:

| Source | Producers | Resolved | Unresolved | Records |
|---|---:|---:|---:|---:|
| Architecture handoff (claimed) | 379 | 210 | 169 | 1685 |
| Resolution brief (claimed) | 378 | 214 | 164 | 1712 |
| **Working discovery, measured now** | **378** | **214** | **164** | **1712** |
| HEAD discovery module, same tree | 398 | 225 | 173 | 1814 |
| `build_registry` (canonical classifier) | 378 | 214 | 164 | — |

**The resolution brief is correct and the architecture handoff is not.** The handoff's 379/210/169
was a transient read taken while the working tree was mid-edit; it matches nothing reproducible
today. There is no unrecovered classification to account for: 214 resolved is the correct figure,
and the 20-producer gap between 378 and 398 under HEAD discovery is explained below, not absorbed.

### Identity-level explanation of every difference

`docs/repair/evidence/day1-census-reconciliation.json` — full per-producer evidence.

The 398 → 378 gap is **20 producers that HEAD discovery reports and working discovery does not**,
and every one of them is a false positive of the pre-hardening `str.replace`/`copy` handling:

| Family | Records | Example |
|---|---:|---|
| `replace` / `key.replace` / `Popen([…]).communicate`-adjacent string ops | 96 | `key.replace("-", " ")` in `scripts/split_operational_aggregate_cards.py` |
| `copy` family (`copy`, `digest.copy`, `os.environ.copy`, `appl…copy`) | 9 | `os.environ.copy()` in `runtime/scheduler.py` |
| `open` | **+6** (increased) | path-expression opens now inventoried |
| `stream.write` | +4 (increased) | reused-handle writes now retained |

The increases confirm direction: the hardening **added** real mutation coverage while removing
string operations. No genuine mutation was lost — the 20 producers' only HEAD-recorded calls are
`replace`, `copy`, `open` (read-mode, resolved as read), or `os.environ.copy`.

**Authoritative baseline (D7: not acted on):** 378 producers / 214 resolved / 164 unresolved /
1712 records / 298 gate errors / 21 structural errors / 0 duplicate effect-surface ids.

---

## 2. D1 — one finding qualifies, nine do not

The instruction stated "ordinary empty exception-class bodies are acceptable". I verified each site
rather than applying that rule to the set, and **the set is not what the previous handoff claimed**.
That handoff said "eight exception-class bodies"; that was wrong.

| Finding | Site | What it actually is | Disposition |
|---|---|---|---|
| `2b3d766cefb34752e3e8` | `runtime/semantic_powershell_source.py:35` | `class PowerShellUnavailable(PowerShellSourceError): pass`, **raised at a real call site** | **Intentional exception type — reviewable** |
| `8ea874042bbc02dc69fc` | `runtime/usage_memory.py:63` | `except BaseException: pass` inside `_note_failure` | **Implemented** — same idiom as the two verified guards |
| `ace93f58cde8c0e54528` | `runtime/yaml_subject_files.py:251` | `except OSError: pass` then `write_bytes` — idempotent-write probe | **Implemented** (deliberate degradation) |
| `07f2d74000804befb73c` | `scripts/inventory_repair_reconciliation.py:73` | `except UnicodeError: pass` — undecodable file leaves state unclassified | **Implemented** (deliberate degradation) |
| `5836c6790b28317fd72f` | `tests/test_file_lock_thread_custody.py:43` | `except locks.FileLockTimeout: pass` in a test contender | **Implemented** (test asserts the timeout) |
| `24643f758539402a5df4` | `tests/test_gremlin_composition.py:145` | `except FileExistsError: pass` then `else: raise AssertionError` | **Implemented** (test asserts non-overwrite) |
| `5eeb652f9aafbc7816f8` | `tests/test_workflow_worker.py:141` | `except OSError: pass` then `else: raise AssertionError` | **Implemented** (test asserts fail-closed) |
| `32c47d5ee6c78ff9128d` | `tests/test_gemini_protocol.py:69` | `def close(self): pass` on a recording transport fixture | **Implemented** (intentional no-op fixture) |
| `b161c45343f815d36873` | `runtime/group_provider_adapters.py:115` | `raise NotImplementedError` in a decorator shim | **Requires owner decision** — abstract base or unfinished |
| `8397df4df4a313d916c2` | `tests/test_tie_fusion.py:139` | `raise NotImplementedError` in a test double | **Requires owner decision** — deliberate stub or unfinished test |

**Eight of ten are demonstrably intentional behaviour**, two remain ambiguous. Seven of the eight are
`try/except` guards whose `pass` is the deliberate control-flow decision — several paired with an
`else: raise AssertionError` that proves the test would fail if the guard stopped working.

**No review was written for any of them.** Two impediments, both real:

1. **The review contract has no field for authority provenance.** The eight dispositions above rest
   on the owner's architectural direction *combined with* my source verification of each site. The
   existing registry record holds `{id, path, line, rule, classification, rationale}` — writing one
   would collapse "the owner stated the direction" and "the implementer verified the source" into a
   single unattributed assertion, which the instruction forbids.
2. **`ADR-REV1XX-REVIEW-EVIDENCE-001.md` is not accepted** (`status: proposed`), and D3's decision
   is to migrate to it. Writing eight legacy-format reviews now would create exactly the
   unverifiable records D3 removes.

The one qualifying site can be reviewed the moment the authority field exists. Until then its
evidence is recorded here: `docs/repair/evidence/day1-d1-dispositions.json`.

---

## 3. D2 — both records retained, migration readiness analysed

**Retained. Neither deleted, merged, overwritten nor excluded. Duplicate detection untouched.**

Migration readiness, each condition proven from source:

| Condition | Evidence |
|---|---|
| Canonical writer is authoritative | `project_revision_succession.py:593` — `PROJECT_RECORD_PATH` is a canonical literal; `control_path()` is "the only sanctioned write target"; `policy_snapshot()["legacy_write_allowed"] = False` |
| No supported consumer depends on the legacy file | every `project-record` reference resolves through `control_path`/`resolve_project_management`; **no source names `.engineering-bootstrap/project-record.json`** |
| Migration preserves historical evidence | the file is byte-identical to canonical, so removal loses no unique bytes |
| Removal would not break fallback | `resolve()` returns legacy **only when canonical is absent**; the canonical copy always exists |
| Duplicate detection remains enabled | no exclusion was added anywhere |

**The live duplicate remains an acknowledged structural finding** until a separate migration
admission executes.

> **CORRECTION (2026-11-01, governance phase).** This section stated that "no source reads the legacy
> record" and that "no recorded path references it". **Both are false.** `git grep` finds **9**
> references to `.engineering-bootstrap/project-record.json`, including
> `evidence/release-runs/rel-0.6.2-0a059f670913/product-manifest.json` — a release evidence manifest —
> and `docs/architecture/data/source_exclusions.json`. The legacy record is therefore **referenced
> retained evidence**, not a dormant duplicate, and it plausibly *is* covered by the retention clause.
> It remains undecided only because no contract names it explicitly. Evidence:
> `docs/repair/evidence/day1-governance-evidence.json`. See the governance decision matrix §B3.

Migration behaviour was **not** exercised even in fixtures: doing so would mean writing a deleting
migration, and D2 authorised retention. The analysis above is source-static.

---

## 4. D3 — re-review chosen; contract validated

`ADR-REV1XX-REVIEW-EVIDENCE-001.md` validated against the instruction's six requirements:

| Requirement | ADR section | Status |
|---|---|---|
| Body fingerprints | §2.1 `body_sha256` mandatory | ✅ |
| Named authority | §2.1 `authority {kind, reference}`, `automated` cannot carry `protocol_contract` | ✅ |
| Immutable supersession | §2.1 `supersedes` chain, no edits | ✅ |
| Additive retirement | §2.1 `retired` block, deletion forbidden | ✅ |
| Fail-closed staleness | §2.2 stale/superseded/orphaned table | ✅ |
| Delegated reviewers only with explicit granted authority | §6 open question 2 | ⚠️ **needs the owner answer** |

**Re-review is chosen over grandfathering.** The five stale reviews were **not** retired, rewritten
or transferred — the contract that would make retirement auditable is still `proposed`.

Prepared for re-review without carrying their verdicts: the five original identities, paths, rules
and classifications are listed in the previous handoff; their current sites no longer match, and no
text-similarity or line-proximity rebinding was attempted. `delegated_reviewer` remains an open
question, so a delegated authority cannot yet be recorded.

---

## 5. D4 — governance validated, implementation blocked

Validated against the live evaluator, overlay, governance rules and policy index:

* **All 123** live `scripts/` producers are attributed to batch 2 by the overlay; **zero** to an
  earlier audit. The population cannot be derived from the overlay — the ADR's premise is proven.
* The ADR is compatible with existing governance: it adds a gate before evaluation and removes none.
* **`docs/adr/` is a status-tracked process** (the first ADR records acceptance by explicit owner
  instruction) and `policies/policy_index.json` is the active-contract registry.

The instruction authorises "only the transition that the current authorized governance mechanism
permits". The mechanism is an explicit owner acceptance recorded in the ADR's status line and, for
policy-level contracts, registration in `policies/policy_index.json`. **This session's instruction
approves the architectural direction; it does not name the population contract as an accepted
policy**, and registering it would be the "fabricated acceptance record" the instruction forbids.

**No mechanism was implemented, and no population provenance is claimed repaired.** The verification
requirement — "not repaired until an independent rerun verifies the contract" — cannot be met without
a contract to verify.

---

## 6. D5 — contract validated, one gap found

`ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` checked against all twelve required terms:

| Term | ADR | Status |
|---|---|---|
| Named output-root ownership | §3.1 root registry, one owner, no directory-name inference | ✅ |
| Authorization authority | §3.3 named granting actor + enumerated producers | ✅ |
| Root binding and containment | §3.4 enforced guard that **raises**, reuse of tested implementation | ✅ |
| Producer identity | §3.3 explicit enumeration, never location | ✅ |
| Permitted mutation types | §3.2 sub-path set, disjoint co-ownership | ✅ |
| Lifecycle and retention | §3.5 retention classes, regeneration command | ✅ |
| Reclamation ownership | §3.5 "no root may declare deletion rights" | ✅ |
| Delegated writes | §5 bound on meaning; §1.3 cross-file provenance out of scope | ✅ |
| Source and contract fingerprints | §3.7 pinned source fingerprint, drift invalidates | ✅ |
| Revocation and stale evidence | §3.7 drift → unresolved; **revocation not specified** | ❌ **gap** |
| Conflict behaviour | §4 negative tests (two owners of one sub-path) | ✅ |
| Negative test requirements | §4 seven named negative tests | ✅ |

**One gap: revocation.** The contract says drift invalidates an entry but never says how a granted
root is **withdrawn** — by whom, recorded where, and what happens to producers still writing under it.
That matters more than it looks: a root that can be granted but never revoked accumulates authority.

The guard against "a producer establishing its own authority by declaring its root" is present:
§3.1 requires one named authority per root in a registry, and explicitly says "the repository is not
an owner".

**No acceptance was prepared and no implementation started.** The gap above is a contract defect, and
starting a classification batch against an incomplete contract would be the ownership invention
prohibited throughout.

---

## 7. Runtime self-owned state — design record opened

`docs/adr/ADR-REV1XX-RUNTIME-STATE-OWNERSHIP-001.md` — **proposed**, design only, no classification
authority.

It establishes that `named-output-root` **does not apply** to runtime self-owned state (the root is
not named by a caller, and the state is read back across invocations) and identifies what an owner
contribution would have to specify: state owner, write authority, lease, lifecycle, retention,
reclamation and recovery. It defines no exemption and names no owner.

---

## 8. D6 — delegated-write discovery

Nine `scripts/` producers publish exclusively through `append_events` / `append_chained_event`.
Traced: each writes **only** through the ledger owner, and none performs a direct filesystem write.
They are correctly not producers.

The discovery defect is narrower and real: `discover_effect_surfaces` cannot distinguish
*"delegates every durable write to an owner"* from *"does not write"*. A producer writing through the
ledger **and** to its own root would also be invisible. The required behaviour (five states: pure
delegated / direct / mixed / unknown / none) is designed in the runtime-state ADR §6.

**No implementation.** Demonstrating the defect needs a mixed-write producer, and none exists in the
tree today — so any fix would be untested against a real case. Recorded as a ticket, not a change.

---

## 9. D7 — gate stays red

No partial publication, no registry republish, no suppression. The gate is `298` errors and remains
so. Publication stays behind its own admission.

---

## 10. Validation

| Check | Value |
|---|---|
| Producers (working discovery) | 378 |
| Resolved / unresolved | 214 / 164 |
| Effect-surface records | 1712 |
| Gate errors | 298 |
| Structural errors | 21 (17 of 21 audit items failing) |
| Duplicate effect-surface ids | 0 |
| Focused tests | 51 passed, 1 failed |
| Newly introduced failures | **none — no source or test file changed** |
| Existing failures | the expected `test_every_executable_effect_surface_is_owned_and_bounded` gate failure |

---

## 11. Remaining blockers

| ID | Blocker | Exact missing thing |
|---|---|---|
| **B1** | Eight D1 reviews cannot be written | The review record has no authority-provenance field; the review-evidence contract is not accepted |
| **B2** | Legacy project record | Retention clause does not name this file; no removal authority |
| **B3** | Review migration | `delegated_reviewer` admissibility unanswered |
| **B4** | Population provenance | ADR needs owner acceptance before implementation |
| **B5** | Output-root contract | **Revocation not specified** |
| **B6** | Runtime state ownership | No owner contract exists; design only |
| **B7** | Delegated-write discovery | No mixed-write producer exists to test a fix against |
| **B8** | 164 unresolved producers | Ownership contracts B5/B6 |

---

## 12. Corrections to my own earlier work

Recorded because they matter more than the findings:

* The architecture handoff's census (379/210/169) does not reproduce. The brief's 378/214/164 does.
* My previous handoff claimed "**eight** exception-class bodies" among the ten findings. Verified
  individually, **one** is an exception class; eight are `try/except` guards or fixture no-ops, one
  is an abstract base, one a test double. The grouping was inferred from a shared rule name rather
  than inspected.
