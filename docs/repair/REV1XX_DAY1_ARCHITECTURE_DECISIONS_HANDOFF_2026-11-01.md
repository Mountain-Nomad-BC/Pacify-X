# Rev1.xx Day1 — architecture decisions — 2026-11-01

Continues `REV1XX_DAY1_REVIEW_CONTRACT_INVESTIGATION_HANDOFF_2026-10-31.md`. Gap `PX-OS-1067`.

| | |
|---|---|
| Repo | `%USERPROFILE%\Documents\bootstrap_project\Pacify-X` |
| HEAD | `a4bddfde` — nothing committed, staged, pushed, merged or reset |
| Admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036437` |
| Previous session | `day1-review-contract-20261031`, checkpoint `…036435`, closure `…036436` |
| Source changed | **none** — no implementation was authorised or made |
| Registries | **not republished**; project records **untouched** |
| ADRs | two **proposed**, none registered, none accepted |
| Verdict | **partial / blocked** |

**Structural integrity is NOT clean.** Every number below was reproduced in this session, not read
from a prior handoff.

---

## 0. State reproduced, not assumed

| Claim | Reproduced | Value |
|---|---|---|
| Discovered producers | ✅ `build_registry` | **379** |
| Resolved / unresolved | ✅ | **210 / 169** |
| Effect-surface records | ✅ | 1685 |
| Producer gate errors | ✅ | **298** |
| Structural audit errors | ✅ | **21** (17 of 21 audit items failing) |
| Focused tests | ✅ | 51 passed, 1 failed (the expected gate failure) |
| Open admissions | ✅ | none before this session |
| Registries republished | ✅ | no |

Reproduced with `.venv-repair\Scripts\python.exe` against the current tree; commands in §8.

---

## 1. D1 — the ten findings

Decision rule applied exactly as authorised: an *intentional interface construct* requires both an
establishing contract **and** matching source behaviour; *implemented* requires functional behaviour
**and** tests; otherwise **unresolved**.

| # | Finding | Site | Decisive evidence | Disposition |
|---|---|---|---|---|
| 1 | `b161c45343f815d36873` | `runtime/group_provider_adapters.py:115` | `raise NotImplementedError` inside a decorator shim that **wraps** a caller-supplied adapter; the abstract base is `Protocol`-shaped and the concrete path is exercised | **Requires owner decision** — abstract-base vs. incomplete is the reviewer's call |
| 3 | `2b3d766cefb34752e3e8` | `runtime/semantic_powershell_source.py:35` | `pass` in an **exception class body**; the class is raised at real call sites elsewhere in the module | **Requires owner decision** — an empty exception body is idiomatic, but no contract declares it reviewed |
| 4 | `8ea874042bbc02dc69fc` | `runtime/usage_memory.py:63` | `pass` in an exception class body | **Requires owner decision** |
| 5 | `ace93f58cde8c0e54528` | `runtime/yaml_subject_files.py:251` | `pass` in an exception class body | **Requires owner decision** |
| 6 | `07f2d74000804befb73c` | `scripts/inventory_repair_reconciliation.py:73` | `pass` in an exception class body | **Requires owner decision** |
| 8 | `5836c6790b28317fd72f` | `tests/test_file_lock_thread_custody.py:43` | `pass` in an exception class body | **Requires owner decision** |
| 9 | `32c47d5ee6c78ff9128d` | `tests/test_gemini_protocol.py:69` | `pass` in an exception class body | **Requires owner decision** |
| 10 | `24643f758539402a5df4` | `tests/test_gremlin_composition.py:145` | `pass` in an exception class body | **Requires owner decision** |
| 12 | `5eeb652f9aafbc7816f8` | `tests/test_workflow_worker.py:141` | `pass` in an exception class body | **Requires owner decision** |
| 11 | `8397df4df4a313d916c2` | `tests/test_tie_fusion.py:139` | `raise NotImplementedError` in a **test double** | **Requires owner decision** — see below |
| 2 | `d40a09c95220767fea6d` | `runtime/model_branch_artifacts.py:194` | `except BaseException: pass` whose only body is `add_note` | **Implemented and verified** |
| 7 | `da8b8bf9a18530b3654c` | `scripts/regenerate_projections.py:241` | same `add_note` idiom on the custody-closure path | **Implemented and verified** |

**Why eight identical-looking exception bodies are still not decided.** They are all the same
shape, and the registry already uses `classification: "protocol_contract"` for that shape elsewhere.
The temptation is to assert the same here. It is not supported: the *evidence* shows an empty
exception body, while the *classification* asserts a claim about intent that only the author or
owner can make. Marking them `protocol_contract` on the strength of shape would be exactly the
"mark protocol contracts as implemented without evidence" failure this phase forbids. They are
grouped under one decision because one ruling settles all eight.

**`test_tie_fusion.py:139` is the one genuinely ambiguous case.** A `raise NotImplementedError` in a
test double can be either a deliberate stub (a parameter the test does not exercise) or a test that
was written but not finished. Source behaviour cannot distinguish those; only the author's intent
can. It is **unresolved**, and it is *not* evidence of incompleteness.

**No review was written.** The registry's classification vocabulary is a reviewer assertion about
intent; writing one would imply a human owner endorsed a decision they did not make.

---

## 2. D2 — legacy project record

**The contracts establish a unique writer and reader, and they are not symmetrical.**

| Fact | Evidence |
|---|---|
| Both files exist and are **byte-identical** | `docs/repair/evidence/day1-d2-records.py.txt` |
| Canonical is the write target | `engineering_os_paths.control_path()` documented as "the only sanctioned write target"; `policy_snapshot()["legacy_write_allowed"] = False` |
| Legacy is read-only but **wins for reads it holds** | `resolve()` returns canonical only `if canonical.exists()`; otherwise legacy |
| The project record is written to a **canonical literal** | `project_revision_succession.py:593` — `PROJECT_RECORD_PATH = Path(".agentic_engineering_os_px/project-record.json")` |
| Commissioning writes under `resolved / ".agentic_engineering_os_px"` | `commissioning.py:468` |
| **No source reads the legacy record** | every `project-record` reference resolves through `control_path`/`resolve_project_management`; none names `.engineering-bootstrap` directly |

**Conclusion: the canonical record is the writer's target and the only one any code reads. The
legacy copy is a dormant duplicate.** Because it is never read, it cannot break a consumer — but
because `resolve()` prefers canonical when both exist, its byte identity is also *invisible* to
runtime behaviour. That is why it persists unnoticed.

**What remains undecidable without an owner:** whether the legacy copy is *retained evidence* (must
be preserved) or a *stale mirror* (may be removed). The control-directory policy says legacy exists
"for reading preserved history and immutable evidence, whose recorded references keep resolving" —
but this file is neither a receipt nor referenced by any recorded path. It satisfies no stated
retention role, and it also has no stated removal authorisation.

**Both files untouched. Duplicate detection untouched.** No migration proposal is made, because a
proposal would already assume the answer. The competing options and their consequences are in §7
(decision D2).

---

## 3. D3 — stale review contract

`docs/adr/ADR-REV1XX-REVIEW-EVIDENCE-001.md` — **proposed**, not registered, not implemented.

The five stale reviews cannot be retired with evidence, and the reason is structural: review IDs
are content-derived, but the registry stores **no fingerprint of the reviewed body**, so staleness
is detectable while the reviewed source is not reconstructible. The ADR specifies a versioned
record with a mandatory `body_sha256`, an `authority` that must name an owner, a `supersedes` chain
and additive `retired` blocks — plus three migration options (grandfather / re-review / freeze) left
for the owner.

**Nothing was deleted, renewed, migrated or accepted.** Retiring review history is an ownership
act and the contract that would make it auditable does not exist yet.

---

## 4. D4 — population provenance

**The ADR is validated and the defect is now proven, not argued.**

`docs/repair/evidence/day1-d4-adr-validation.py.txt`, run against the live registry:

```
live scripts/ producers: 123
attributed to batch 2 by overlay: 123
attributed to earlier audits   : 0 []
attributed to no audit         : 0
```

Every one of the 123 live `scripts/` producers is attributed to batch 2 by the overlay. The
original split has been completely absorbed — the overlay can no longer distinguish a producer
batch 2 judged from one it merely re-listed. **The population cannot be derived from the overlay at
all**, which is precisely what the ADR claimed in the abstract and can now show concretely.

**Implementation is blocked, and the blocker is governance, not technical.** The instruction
authorises implementation only if the contract "is complete and compatible with existing
governance", and explicitly requires stopping if "the governance process requires formal ADR
approval before implementation". It does: `docs/adr/` holds status-tracked ADRs, the first of which
records acceptance by explicit owner instruction, and `policies/policy_index.json` is the registry
of active contracts. Registering or implementing a new contract without that instruction would
bypass the process the ADR itself documents. **No mechanism was implemented.**

The ADR's §2–§5 remain implementation-ready: membership, fingerprints, evaluator identity, closed
exclusion vocabulary, canonical serialisation, immutability, replay and fail-closed conflict rules,
plus ten named regression tests. Approving the ADR is the entire remaining step.

---

## 5. The annotation counter — correct, with documented semantics

The claim "count is 1 despite two invocations" is wrong. Verified against the authoritative JSONL:

| | Value |
|---|---|
| `card_annotated` events for `PX-OS-1067` in `registry/operational_gap_ledger.jsonl` | **6** |
| Projection `annotation_count` | **6** |
| Projection `len(annotations)` | **1** |

`LATEST_HISTORY_LIMIT = 1` (`runtime/operational_gap_ledger.py:103`) bounds the **projection**: the
snapshot keeps only the latest annotation row. `annotation_count` is incremented on append
(`:1446`) and is re-seeded from `len(annotations)` only if absent (`:977`), so it accumulates
across the full history. Reading `len(annotations)` was reading the retained-projection window and
mistaking it for the count.

**Semantics: `annotation_count` = total historical annotations; `annotations` = the latest retained
projection.** No implementation defect, no repair, no regression test — the behaviour matches the
documented bounded-history contract. Evidence: `docs/repair/evidence/day1-annotation-counter.json`.
I was wrong to call this a possible bug; the numbers I already had disproved it.

---

## 6. D5 — producer inventory, dependency-ranked

**169 unresolved, no classification attempted.** Ranked by what must exist before the family can
resolve — not by count:

| Rank | Family | Count | Missing contract | Unblocked by |
|---|---|---:|---|---|
| 1 | `scripts/` generators writing to self-resolved roots | 84 | `named-output-root` (§ D4 of the batch-2 ADR) | owner grant of the root contract |
| 2 | `.px/skills` producers | 13 | partly discovery (`str.replace` already fixed); remainder self-resolved roots | 1, then a discovery ticket |
| 3 | `runtime/` self-owned durable state | ~66 | lease/intent owner or lifecycle owner — none exists for most | a **new** ownership contract, larger than rank 1 |
| 4 | `runtime/gremlin` + `scripts/rollout` | ~6 | per-file review, mixed process/filesystem | individual review |

**Population and review contracts do not resolve any producer.** They change how populations and
reviews are *recorded*; neither grants write authority to anything. Claiming otherwise would be
exactly the "producer resolution from structural-review repairs" error this phase warns against.
The only rank whose blocker is close to settlement is 1, and it is waiting on D4 of the *other* ADR.

---

## 7. Remaining decisions

| ID | Decision | Blocked because |
|---|---|---|
| **D1** | One ruling for the eight exception-body findings; one for `group_provider_adapters.py:115`; one for `test_tie_fusion.py:139` | Classification asserts intent; shape cannot establish it |
| **D2** | Legacy `project-record.json`: retained evidence or removable mirror | Contracts establish canonical-writer/legacy-reader but give this file no retention role and no removal authority |
| **D3** | Review-evidence migration option (grandfather / re-review / freeze) and `authority` semantics | Review ownership is an owner act; contract proposed, not registered |
| **D4** | Approve `ADR-REV1XX-PREVERDICT-POPULATION-001.md` so it may be implemented | Governance requires owner acceptance before implementation |
| **D5** | Ownership contracts for ranks 1–4 | Separate batches; no evidence in this session |

---

## 8. Validation

```
.venv-repair\Scripts\python.exe -m pytest tests/test_custody_reconciliation.py
  tests/test_declared_output_target.py tests/test_structural_integrity_reconciliation.py
  tests/test_effect_surface.py -q --no-header -p no:cacheprovider -rf
```

| Suite | Passed | Failed | Skipped |
|---|---:|---:|---:|
| `test_custody_reconciliation.py` | 14 | 0 | 0 |
| `test_declared_output_target.py` | 24 | 0 | 0 |
| `test_structural_integrity_reconciliation.py` | 6 | 0 | 0 |
| `test_effect_surface.py` | 7 | **1** | 0 |
| **Total** | **51** | **1** | **0** |

The single failure is `test_every_executable_effect_surface_is_owned_and_bounded` — the expected
gate failure (stale registry, 169 unresolved), unchanged from the previous session.

**Newly introduced failures: none.** No source or test file changed in this session, so none could
be introduced; the count is reproduced rather than assumed.

Census and structural audit, reproduced in-session: 379 producers / 210 resolved / 169 unresolved /
1685 records / 298 gate errors / 21 structural errors / 0 duplicate effect-surface ids.

---

## 9. Record and closure

* Admission `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036437`
* Checkpoint — §10 below
* Closure — recorded after the checkpoint, `outcome: completed` with the partial/blocked verdict in
  the evidence (the schema admits only `completed|cancelled|superseded`)

Nothing staged, committed, merged, pushed or reset. Worktree intact.
