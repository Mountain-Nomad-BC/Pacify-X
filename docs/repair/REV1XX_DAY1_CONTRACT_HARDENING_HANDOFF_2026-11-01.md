# Rev1.xx Day1 — contract hardening — 2026-11-01

Continues `REV1XX_DAY1_CONTRACT_FOUNDATIONS_HANDOFF_2026-11-01.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing staged, committed, pushed, merged or reset |
| Source changed | **one file** — `runtime/effect_surface.py` (discovery false-positive fix) |
| Tests added | 5 in `tests/test_effect_surface.py` |
| Registries | **not republished** |
| Project records | **both retained, untouched** |
| Reviews written | **none** |
| Verdict | **partial / blocked** |

The custody gate stays red (298 findings). Nothing below weakens it.

---

## 1. Baseline

| | Reproduced |
|---|---:|
| HEAD | `a4bddfde` |
| Open admissions at start | none |
| Producers before this session | 378 |
| Resolved / unresolved | 214 / 164 |
| Effect-surface records | 1712 |
| Custody findings | 298 |
| Structural errors | 21 (17 of 21 items failing) |
| Tests | 132 passed, 1 expected gate failure |
| **Producers after the §7 fix** | **377** |
| **Resolved / unresolved after** | **214 / 163** |
| **Records after** | **1709** |

The drop is a **false positive removed**, not a classification granted — see §7.

---

## 2. Review-authority provenance (§2)

`ADR-REV1XX-REVIEW-EVIDENCE-001.md` already separates the six required elements; this session
validated that separation against the live registry and the instruction's list:

| Required separation | ADR element | Validated |
|---|---|---|
| Architectural authority granting permission | `authority {kind: owner, reference}` | ✅ |
| Reviewer identity | `authority.kind: delegated_reviewer` | ⚠️ admissibility unanswered |
| Source-level evidence | `finding.body_sha256` | ✅ |
| Classification decision | `decision` | ✅ |
| Policy version | `policy_version` | ✅ |
| Reviewed body fingerprint | `finding.body_sha256` | ✅ |
| Supersession and retirement history | `supersedes` + additive `retired` | ✅ |

**"Do not allow the reviewing agent to manufacture its own authorization"** is satisfied
structurally: `authority.kind: automated` may not carry `protocol_contract` at all (§2.1).

**Implementation stops at governance.** `docs/adr/` is a status-tracked process whose first entry
records acceptance by explicit owner instruction. No such instruction names this contract, so a
status change would be the fabricated acceptance the instruction forbids. **No reviews written
under the old schema**, and no schema migration run.

**Precise required approval:** an owner instruction accepting
`ADR-REV1XX-REVIEW-EVIDENCE-001.md` including the §2.3 migration option (1 grandfather, 2
re-review, 3 freeze) and the §6.2 answer on delegated reviewers.

---

## 3. D1 inventory reconciled (§3)

The "one + eight + two = eleven" arithmetic was over a wrong grouping. Real inventory from the
live scanner (`docs/repair/evidence/day1-d1-inventory.json`):

| | |
|---|---:|
| Findings | 126 |
| Unreviewed | 12 |
| Previously verified `add_note` guards (not part of the ten) | 2 |
| **Remaining** | **10** |
| Stale reviews | 5 |

Constructs at the ten sites: **9 `pass` inside `except` handlers**, 1 `pass` in a class body (the
exception type), 1 `raise ValueError` in an `if` guard, 1 `pass` method body (fixture). Totals 12
because the two verified guards are counted separately.

### Dispositions

| Site | Construct | Disposition |
|---|---|---|
| `runtime/semantic_powershell_source.py:35` | exception class body | **Implemented** — intentional exception type, raised at a real site |
| `runtime/usage_memory.py:63` | `except BaseException: pass` around `add_note` | **Implemented** |
| `runtime/yaml_subject_files.py:251` | `except OSError: pass` | **Implemented** — idempotent-write probe |
| `scripts/inventory_repair_reconciliation.py:73` | `except UnicodeError: pass` | **Implemented** — undecodable file stays unclassified |
| `tests/test_file_lock_thread_custody.py:43` | `except …: pass` in a contender | **Implemented** — test asserts the timeout |
| `tests/test_gremlin_composition.py:145` | `except FileExistsError: pass` + `else: raise` | **Implemented** — asserts non-overwrite |
| `tests/test_workflow_worker.py:141` | `except OSError: pass` + `else: raise` | **Implemented** — asserts fail-closed |
| `tests/test_gemini_protocol.py:69` | `def close(self): pass` on a fixture | **Implemented** — intentional no-op |
| `runtime/group_provider_adapters.py:115` | `raise ValueError("… not implemented")` in an `if` guard | **Requires owner decision** |
| `tests/test_tie_fusion.py:139` | `except (OSError, NotImplementedError): pytest.skip(…)` | **Implemented** — host-capability skip |

**9 implemented, 1 owner decision.** Two of my previous descriptions were wrong and are corrected
here: `group_provider_adapters.py:115` is **not** `raise NotImplementedError` and **not** an
abstract base; `test_tie_fusion.py:139` is **not** a test double raising — it is a conditional skip.

No review written: nine dispositions rest on the owner's direction **plus** my per-site
verification, and the registry has no field to distinguish them.

---

## 4. Output-root revocation (§4)

Added as §9 of `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md`, covering all ten required points:

granting authority, revoking authority (must name the grant, not the root name), identity binding
by `(root, producer, source_sha256)`, expiry distinct from revocation, **active writes checked at
the point of write rather than at process start**, queued/retrying writes re-checked rather than
re-authorised, transfer as revoke-then-grant, retained outputs never deleted by revocation, replay
resolving `unresolved` from the revocation record, and conflict behaviour (later event does not
silently win).

Eight revocation tests specified. **Not implemented, not registered** — the contract must be
accepted first.

---

## 5. Population provenance (§5)

Governance action required, determined exactly: owner acceptance recorded in the ADR status line,
plus registration in `policies/policy_index.json` for policy-level contracts. **This instruction
approves the direction but does not name the contract as accepted.** Nothing implemented; no
historical population reconstructed from the overwritten overlay; historical sidecars explicitly
not treated as valid snapshots.

---

## 6. Runtime-state ownership (§6)

`ADR-REV1XX-RUNTIME-STATE-OWNERSHIP-001.md` (proposed in the prior session) reviewed. It specifies
state owner, mutation authority, resource identity, lease/concurrency, retention, recovery,
reclamation, delegation, revocation and audit evidence — and establishes from the contract itself
that `named-output-root` does not apply. **No producer classified.**

---

## 7. Delegated-write discovery (§7) — one real defect found and fixed

Synthetic fixtures (`docs/repair/evidence/day1-delegation-fixtures.py.txt`) tested six shapes:

| Fixture | Result | Correct? |
|---|---|---|
| pure delegated | not a producer | ✅ |
| direct write | producer | ✅ |
| **mixed direct + delegated** | **producer** | ✅ — my earlier claim it would be invisible was **wrong** |
| unknown delegation | producer | ✅ conservative |
| failed delegation (`try/except` around it) | not a producer | ✅ |
| delegated then `os.replace` | producer | ✅ |

**The mixed-write case is handled correctly.** Discovery keys on the direct call, which is present
alongside the delegation.

### The actual defect: a read misreported as a mutation

Checking the nine live ledger-delegating scripts showed **four are producers**, which contradicted
my "all nine are pure delegations" claim. Inspecting those four sites:

* three are `str.replace` on loop variables — **not string-proven**, so they stay in the census by
  design (conservative, correct);
* one, `scripts/attest_operational_card_evidence.py:86`, is `ledger.open("r")` where
  `ledger = root / LEDGER` and `root: Path` — a **proven read reported as a mutation**.

Root cause: `mode_of` proved a receiver only when it was a `Path(...)` *constructor call*. A plain
name assigned from a path expression was treated as an unproven receiver, so an explicit `"r"`
mode resolved to `unresolved_open_receiver` and the file counted as a mutator.

**Fix** (`runtime/effect_surface.py`, one function): a receiver name is proven path-shaped only when
it is **single-assignment**, not a parameter, and bound to a path constructor, a `/`-join of one, or
a `joinpath`/`resolve`/`absolute` call over a `Path`-annotated parameter. Anything ambiguous —
reassigned, unannotated, `str`-typed — stays in the census. The rule can only turn a *proven read*
into a read; it never turns a write into a read.

**Effect:** producers 378 → 377, unresolved 164 → 163, records 1712 → 1709. No classification
granted.

Five regression tests added, covering: proven-path read (clean), proven-path **write** (still a
mutation), ambiguous receiver (stays unresolved), reassigned local (not proven), `Path(str_param)`
(still proven). All pass.

---

## 8. Ledger command reliability (§8)

`docs/repair/evidence/day1-ledger_tools.py.txt` — a reusable helper that:

* reads admission IDs **from `read_snapshot`**, never literal-constructed;
* asserts exactly one admission per session;
* runs the ledger under `.venv-repair` explicitly rather than `sys.executable` (the bare launcher
  is broken on this host);
* captures **exit code, stdout and stderr separately**;
* **parses the complete JSON** and asserts `valid is True` — never a text fragment;
* verifies a checkpoint binds an admission.

Both previous failures are reproduced as guards: a guessed admission ID would have been caught by
`admit_for`, and `validate | Select-String` returning exit 1 while the ledger is valid is what the
helper's parse-and-assert removes.

---

## 9. Validation

| Check | Value |
|---|---:|
| Producers | 377 |
| Resolved / unresolved | 214 / 163 |
| Effect-surface records | 1709 |
| Custody findings | 298 |
| Structural errors | 21 |
| Duplicate effect-surface ids | 0 |
| **Tests** | **151 passed, 2 failed, 0 skipped** |

Both failures are pre-existing and documented:

* `test_every_executable_effect_surface_is_owned_and_bounded` — the expected gate failure;
* `test_legacy_evidence_receipts_are_still_discoverable` — a missing
  `.engineering-bootstrap/test-evidence/rev1xx-w1-project-map-bridge-identity/receipt.json`;
  fails identically in isolation, unrelated to this session.

**Newly introduced failures: none.** The 5 new tests pass and no previously passing test regressed.

---

## 10. Remaining blockers

| ID | Blocker | Exact requirement |
|---|---|---|
| **B1** | 9 D1 reviews unwritten | Owner acceptance of the review-evidence ADR + a named authority per review |
| **B2** | `group_provider_adapters.py:115` | Owner decision: deferred or permanently rejected |
| **B3** | Legacy project record | Retention clause does not name this file; removal authority absent |
| **B4** | Review migration | ADR acceptance + migration option + delegated-reviewer answer |
| **B5** | Population provenance | ADR acceptance + `policies/policy_index.json` registration |
| **B6** | Output-root policy | Contract now complete; needs acceptance, then a small representative batch |
| **B7** | Runtime state ownership | No owner contract exists |
| **B8** | 163 unresolved producers | B6 (84 `scripts/`), then discovery/B6 (.px/skills), then B7 |

---

## 11. Corrections to my own prior statements

* **"Nine ledgers-delegating scripts are pure delegation"** — only five are. Four are producers:
  three because `str.replace` on a loop variable is legitimately unproven, one because of the read
  defect fixed above.
* **"A mixed-write producer would be invisible"** — it is not; discovery catches it.
* **"`group_provider_adapters.py:115` raises `NotImplementedError`"** — it raises `ValueError` in a
  configuration validator.
* **"`test_tie_fusion.py:139` is a test double raising"** — it is an `except` clause that skips on
  symlink-less hosts.
