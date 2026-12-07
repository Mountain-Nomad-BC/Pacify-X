# Rev1.xx Day1 — `declared_output_target` policy authored — 2026-10-30

Continues `REV1XX_DAY1_REGISTRY_RECONCILE_HANDOFF_2026-10-30.md` and
`HELP_AND_RESOLUTIONS.md`. Gap `PX-OS-1067`. Read §0 first.

---

## 0. The one result that matters

**Of the 151 producers the generated table already labelled `declared_output_target`,
only 25 satisfy the new predicate. 126 do not.**

Prior publication is not evidence. If those 126 had been grandfathered, the campaign
would have carried 126 unverified ownership claims into certification. They are now
recorded as rejected by predicate, with the failing condition cited per file.

| Population | Total | Qualified | Unresolved |
|---|---:|---:|---:|
| A — the 88 reconciliation ambiguities | 88 | **13** | **75** |
| B — existing generated labels (audited) | 151 | **25** | **126** |

---

## 1. What was authored

**`policies/declared-output-target.json`** — predicate `declared_output_target/2`, seven
`all_of` conditions, each machine-checkable:

| Condition | Meaning |
|---|---|
| `target_provenance` | every durable write resolves to a caller parameter, a **validated** self root, or a governed temporary region |
| `authorization` | the producer makes no authorization decision; a caller path is not itself authorization |
| `ownership` | no durable state or cross-invocation lifecycle the producer controls |
| `containment` | canonical containment where the producer resolves a root itself |
| `mutation_coverage` | every mutation accounted for, including helper delegation |
| `destructive_effects` | deletion/reclamation never covered — stays with reclamation/lifecycle owners |
| `evidence` | target origin + authorization boundary + enforcement mechanism all recorded |

It explicitly declares `non_overrides` for `artifact-preservation`, `contained-execution`,
`resource-lifecycle-retention` and `canonical-owner`. Registered in `policy_index.json`
(the structural gate requires index/body parity — verified: `_policy_errors → []`).

**`runtime/declared_output_target.py`** — the deterministic evaluator. It assigns **no**
classification; it returns `qualified` with evidence, or `unresolved` with the precise
failing condition. No filename, suffix or directory heuristics; no inference beyond
explicit annotations; whole-token name matching so `path` never matches `some_paths`.

---

## 2. Cases the predicate correctly refuses

Each is a regression test in `tests/test_declared_output_target.py` (10 passed):

- self-owned module path (`STATE = Path('registry/state.json')`) — durable state, not output
- literal destination (`open('/var/tmp/report.json')`)
- destructive site present, even where outputs qualify
- **partial coverage** — one self-resolved write beside a caller write refutes the whole producer
- unknown helper origin (`location = compute_location()`)
- unguarded self root — `self.root = root` with no containment check

And two that must qualify: a `Path` parameter, and a `TemporaryDirectory` handle.

**The label cannot be assigned.** No code path produces `qualified` except the predicate.

---

## 3. Corrections I made to my own evaluator (recorded, not hidden)

1. Initially missed `args.output` — CLI output flags were not traced. Added
   `_cli_output_options`, limited to genuine output destinations (`--out`, `--output*`,
   `--dest`, `--report`); `--root` is **not** treated as output.
2. Counted `mkdir` as a durable write. It is a precondition, now recorded separately.
3. A no-op `_references(x, x)` check I wrote by mistake — removed.
4. Test helper invented callee names that did not match discovery — fixed to mirror the
   discovery contract exactly.

Two of these would have inflated the *rejected* count; one would have inflated
*qualified*. Both are now measured rather than assumed.

---

## 4. Invariants verified

| Invariant | Result |
|---|---|
| 275 previously valid producers still resolve | **275 — unchanged** |
| Structural policy index | **clean (`[]`)** |
| Guards / policies weakened | **none** |
| Classification by assignment | **not possible** |
| Registry publication | **none performed** |
| Fingerprint renewal | **none** |
| Staged / committed | **nothing** |

---

## 5. Remaining blockers (explicit)

1. **75 population-A and 126 population-B producers remain unresolved** — each with a
   cited failing condition, not a judgement call. Resolving them requires either
   evidence that does not yet exist or an architectural change; they are not unlabelled,
   they are *unproven*.
2. **Applying verdicts to the reviewed table is out of scope** for this admission. The
   13 population-A qualifications and 25 revalidations are verified but not published.
3. **`registry/effect_surface_ownership.json` is stale** — adding the evaluator module
   changed discovery. Expected; needs its own authorised republication.
4. **The producer registry remains refused**, correctly, while producers are unresolved.

---

## 6. State

| | |
|---|---|
| HEAD | `a4bddfde` |
| Staged / committed | nothing / nothing |
| Open admissions | **none** — `day1-policy-authoring-20261030` closed |
| Last checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036409` |
| Intake | open, 112 findings, 0/105 closures |

**New files:** `policies/declared-output-target.json`, `runtime/declared_output_target.py`,
`tests/test_declared_output_target.py`, and evidence
`day1-declared-output-target-audit.json` / `-verification.json`.
**Modified:** `policies/policy_index.json` (registration only).

No reset, merge, push, unrelated change, generated-registry publication, broader
reconciliation or certification occurred under this authorisation.

---

## 7. Next

Apply the verified verdicts to `runtime/mutating_producer_custody_reviewed.py` under its
own admission, then republish the effect-surface registry. The 13 + 25 are ready; the
201 unresolved each need real evidence before they can move.
