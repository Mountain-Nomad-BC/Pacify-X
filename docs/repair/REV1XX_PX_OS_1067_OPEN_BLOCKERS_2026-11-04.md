# PX-OS-1067 — Open Blockers and Unresolved Items, 2026-11-04

**Repository:** `%USERPROFILE%\Documents\bootstrap_project\Pacify-X`
**Branch:** `work/px-os-1067-b7-runtime-state`
**Gap:** `PX-OS-1067`
**Status document:** this file supersedes nothing. `REV1XX_PX_OS_1067_HANDOFF_2026-11-04.md` (session 6) remains the status handoff; §6 of `REV1XX_PX_OS_1067_FULL_HANDOFF_2026-11-03.md` (the eight rules) remains in force.

**Purpose:** an ordered, actionable list of everything not resolved, what blocks each item, where it lives, and what a (different) engineer may and may not do about it.

**Implementation continuation:** see `PX_OS_1067_PUNCHLIST_2026-11-04.md` for completed repairs and current verification. Both sandbox observations in section 4.2 already have successful, current-byte retained evidence. Executable diagnostics previously in `docs/repair/evidence/*.py` were relocated byte-for-byte to `.engineering-bootstrap/repair-tools/scripts/`; `evidence/px1067-punchlist-tool-relocation.json` maps historical paths. Commands below that reference those old script paths must use the relocation mapping and review their output destinations before reuse. Historical measurements below have not been refreshed.

---

## 0. Honesty contract for whoever picks this up

Read this before touching anything. Every entry below carries an evidence class. Do not substitute one for another.

- **Observed fact** — measured by a command a reviewer can re-run.
- **Interpretation** — my reading of evidence.
- **Decision** — a governance act by the repository owner. **A decision is never a verification.**
- **Blocked** — no lawful action exists without either owner authority or external artifacts.

Four numbered rules from the campaign's own failure history that this document relies on:

1. **A check may not be loosened to make a number move.** Four times a detector was relaxed to make producers pass; each time the producer was fixed and the check restored. If you are about to edit something in `runtime/effect_surface.py`, `runtime/output_root_classification.py`, `runtime/declared_output_target.py`, or `runtime/mutating_producer_registry.py` to make a producer resolve, **stop**.
2. **Ownership is never inferred** from writing, naming, imports, or directory layout.
3. **No fingerprint rewrite without reviewer evidence.**
4. **A green gate is a consequence of approved architecture, never a target.** The gate must stay red until the causes are gone.

**Never write census output inside the scanned tree.** Output goes to `docs/repair/evidence/*.json`; the census excludes `docs/repair/evidence` from scanning but the rule is absolute anyway.

---

## 1. Current measured position

| Metric | Value | Class |
|---|---:|---|
| Effect records | 1,690 | Observed (`px-os-1067-census-2026-11-04j.json`) |
| Producers with any effect | 377 | Observed |
| Mutating producers | 373 | Observed |
| **Resolved** | **248** | Observed |
| **Unresolved** | **125** | Observed |
| Gate findings | 319 | Observed |
| Gate valid | **False** | Observed |
| Release certification | **Not started, not authorized** | Decision (standing) |

Unresolved by family: **scripts 73**, **runtime 52**, **`.px` 0**.
Resolved by reason (13 authorities): `declared_output_target` 76, `canonical_lease_intent_owner` 41, `read_only_classifier` 36, `owned_durable_resource` 16, `read_only_probe` 16, `generated_projection_producer` 13, `delegated_publication` 21, `canonical_control_custody_owner` 10, `owned_ephemeral_reclamation` 8, `authorized_output_root` 5, `non_runtime_harness` 4, `canonical_control_audit_custody` 1, `protected_identity_custody` 1.

Reproduce (takes **70–110 s**; it is not hung):

```
.venv-repair\Scripts\python.exe docs\repair\evidence\px-os-1067-run-census.py docs\repair\evidence\px-os-1067-census-<date>.json
```

**Session-7 warning (observed this session):** the census appears to hang when other Python processes are running against the same tree. Two of my own diagnostic scans were walking `.engineering-bootstrap/quarantine/` — a **quarantined ~1,600-file copy of the repository** that the canonical scan excludes — and starved the census of CPU for >15 minutes. If the census seems hung, list `python.exe` processes first. **Never walk the whole tree with `Path.rglob("*.py")`; use the canonical scan.**

---

## 2. The single gate: three independent causes

The gate (`validate_effect_surfaces()['errors']`, 319 findings) is **one number with three causes**. Clearing any one of them alone does not make the gate valid.

| # | Cause | Count | What must happen |
|---|---|---:|---|
| 1 | Unclassified mutating producer | 125 | §3, §4, §5 below |
| 2 | Stale published registry | ~194 | `publish_registry` correctly refuses to republish while any producer is unclassified. **Cannot be cleared before cause 1 reaches zero.** |
| 3 | Foreign files with 29 unresolved producers | 29 | §7 — `docs/architecture/tools/*` and `.github/workflows/*`, not authored by this work |

---

## 3. Blockers that require a **decision**, not engineering

### 3.1 The one architectural question (~52 runtime + ~40 scripts producers)

> **Who owns durable state that only its own writers touch?**

These producers write repository state they select themselves. No caller names the destination, so **no output-root grant can ever cover them**. Every candidate custodian is a writer *inside* the resource's own group, and registering a writer as owner of what it writes is the inference the campaign forbids.

**Where:**
- `docs/repair/evidence/px-os-1067-runtime-state-ownership-matrix.json` — 32 resource groups, verified writers/readers.
- `registry/runtime_state_ownership.json` — 12 registered custodians; 17 `pending_registration`; 3 `pending_decision`.
- Classifier: `runtime/runtime_state_ownership.py` (`validate_approved_resource_record`), consumed by `_registry_owned_verdict` in `runtime/mutating_producer_registry.py`.

**Options (unchanged, all three lawful):**
1. **Name an explicit custodian outside the group** — a component that exists, is verified, and is not a writer of that resource. Bring it forward as a real candidate; do not invent one.
2. **Record a multi-owner group with a concurrency contract** — requires an ADR, because it amends principle 1 ("one accountable authority per resource").
3. **Leave them unresolved and disclosed.** Lawful; blocks only the gate.

**What an engineer may do here:** measure, and prepare a decision record. **What they may not do:** register an owner.

**Status note (this session):** I began measuring the 17 `pending_registration` resources against the matrix. The scan reported very few usable *outside readers*, which is consistent with the session-6 finding that the remaining groups have zero or several outside writers — but I did **not** finish or verify that measurement, and `px-os-1067-residual-measure.json` should not be trusted without re-running it. Treat the 17/3 split as inherited from session 6.

### 3.2 Three `pending_decision` resources

These have **no candidate owner at all** in the matrix. They need a named component that does not currently exist in the evidence. **Do not invent one.** Owner decision.

---

## 4. Engineering work that is available now

### 4.1 Helper-mediated state — the "mechanism worth measuring" (handoff §5B)

The session-6 handoff said: *"Several import a module that already holds `canonical_control_custody_owner` — a mechanism worth measuring before any conclusion, but one that cannot be asserted before it is measured."*

**Status: measured this session, not concluded.** I wrote `docs/repair/evidence/px-os-1067-residual-measure.py`, which records, per unresolved producer, the custody owners reachable through its import closure. **An import is not delegation.** A producer resolves by `canonical_control_custody_owner` only if the reached owner actually publishes its durable effect at run time and the producer does no other write. That test has **not** been built.

**Actionable next step:** for each producer whose only direct mutation is a repository-state write reached through an imported custody owner, build the interprocedural proof (which call, which owner function, which effect row) and then a recognizer that re-derives it live — the same shape as the existing `delegated_publication` recognizer. If the proof does not exist, the producer stays unresolved. This is the highest-yield remaining engineering item, because it is the only route that does not need an owner decision.

### 4.2 The two already-confined producers (handoff §5C)

`scripts/build_integration_disposition.py` and `scripts/import_adversarial_reaudit.py` are fully confined; they need only a **successful sandbox observation**.

**A trap the handoff records and I reproduced:** `build_integration_disposition.py` is **not in the 125-producer unresolved list** — re-running `px-os-1067-grant-confined-outputs.py` (which my earlier session did) registers a grant for six producers including this one, and an unmeasured grant changes nothing. Only an observation with a matching `observed_source_sha256` can resolve it.

To finish one: supply a valid input, run `px-os-1067-sandbox-evidence.py`, confirm the case records `observed_confined: true` with the **current** digest, re-census.

`import_adversarial_reaudit.py` needs a Markdown register with exactly 113 findings: severities `BLOCKER 19 / HIGH 45 / MEDIUM 38 / LOW 11`; families `R31 A16 W12 S12 M6 G6 K2 U17 D11`; row form `| R-001 | **HIGH** | finding | evidence | correction |`. The sandbox already generates this (`build_skeleton`).

### 4.3 Output-root confinement — what `authorized_output_root` really requires

A producer resolves on this path only when **both** hold:
1. **Static:** every destination it writes lies strictly below an authorized root (`runtime/output_root_classification.py::produced_destinations`).
2. **Dynamic:** a retained sandbox run observed zero escaping writes **for the exact current bytes** (`_observed_confined`).

Grants live in `registry/producer_output_roots.json` — one root (`REPOSITORY_ROOT`, owner `repository owner (Ben)`, deletion never authorized) and six per-producer grants. **A grant whose pinned `source_sha256` does not match the file's bytes is inert.** After any edit to a granted producer you must regenerate the grant; do **not** hand-edit `source_sha256` (rule 4).

**The re-pin path is safe and idempotent:** `docs/repair/evidence/px-os-1067-repin-sanitize-grant.py` revokes the stale grant through the canonical `output_roots.revoke` (history kept) and registers the exact observed bytes. It now exits cleanly when the grant already matches.

---

## 5. Defects found this session in the analysis layer (fix before trusting any figure)

These are in the *measurement* code, not the product. They change how many producers look resolvable, so they must be settled before anyone re-census's and believes it.

| # | Where | Defect | State |
|---|---|---|---|
| 1 | `scripts/sanitize_tree.py` | Session 6 confined the write in `main()` using `publish_json`, but the import was **local to another function**. Both exercised sandbox modes raised `NameError`. **The session-6 "0 escaping paths" for this producer was not an observation of success.** Fixed by module-level import. | **Fixed, observed.** Sandbox re-run after the fix; grant re-pinned idempotently. |
| 2 | `runtime/effect_surface.py` | `import io as streams` + `streams.open('p','a')` — the alias was indexed like the builtin, so the *file path* was read as the mode and the write vanished. | **Fixed.** |
| 3 | `runtime/effect_surface.py` | `_stream_effect_resolver` returned `handle_write` for every self-consistent handle, contradicting `tests/test_effect_stream_discovery.py` (which expects `unresolved_stream_receiver`), because a `shadowed` set always contains the binding's own name. | **Fixed** (`_bound_only_by_read_open`, plus a scope-local binding walk). |
| 4 | `runtime/effect_surface.py` | `sys.stdout.write` / `sys.stderr.write` counted as filesystem mutation. **This over-counts every producer that prints.** | **Fixed** (`_stdio_stream`, provenance-checked). |
| 5 | `runtime/output_root_classification.py` | Destination extraction treated *importing* `publish_json` as proof the producer routes every destination through it. | **Fixed** (`_binds_confinement_helper`). |
| 6 | `docs/repair/evidence/*` diagnostics | My own scans walked `.engineering-bootstrap/quarantine/`, a full quarantined copy of the repo, and starved the census. | **Diagnostic only; retired.** |

**Not verified:** the canonical census has **not** been successfully re-run since fixes 2–5. It timed out repeatedly at 900 s while my stale diagnostic processes were consuming CPU. **The first action for the next engineer is a clean census on an idle machine**, and if its figures differ from §1, that difference is caused by fixes 2–5 and must be attributed line by line before anything else moves.

---

## 6. Inert fingerprints — blocked on authority (103)

**Blocker class: `BLOCKED_AUTHORITY`. This cannot be fixed by engineering.**

- `docs/repair/evidence/px-os-1067-fingerprint-reachability.json` proves the repository is **not** shallow (309 reachable commits, no `.git/shallow`, no grafts), yet **83 of 103** reviewed sources have no reachable revision holding their reviewed bytes.
- `docs/repair/evidence/px-os-1067-inert-fingerprint-dispositions.json` accounts for all 103 individually (hashes, HEAD comparison, recovery evidence, approval status).

**Only two lawful routes:** (1) supply the external original review artifacts, or (2) commission an accountable independent re-review of the current file content. `0 fingerprints rewritten, 0 approvals created` — keep it that way.

---

## 7. Disclosed, not absorbed — the 29 foreign producers

`docs/architecture/tools/{build_atlas,verify_atlas_browser,verify_obsidian_native}.py` and `.github/workflows/*.yml` appeared mid-session. They contribute **29 unresolved producers and all 29** of the gate-finding rise 289→318.

They were not written, modified, staged, or classified by this campaign. **They are the easiest 29 producers in the repository** — they are standalone tools — but classifying them is a decision to adopt foreign code into the custody model. Someone must decide to adopt them. (Note: session 6 already exempts `docs/architecture/tools/build_atlas.py` under `owned_ephemeral_reclamation` in `runtime/effect_surface.py::RECOVERABLE_RECLAMATION_OWNERS`, so this edge has already bent once.)

---

## 8. Suggested order of work for the next engineer

Pick up **in this order**; each step is independently verifiable.

1. **Idle-machine census.** Confirm §1's figures or explain the delta from fixes 2–5. Nothing else is meaningful until this exists.
2. **Add regression tests for defects 2–5** in `tests/test_effect_stream_discovery.py`. A fix without a test is how defect 3 survived a whole session.
3. **Two sandbox observations** (§4.2) — mechanical, no decision needed.
4. **Helper-mediated proof** (§4.1) — the only high-yield route that needs no owner decision.
5. **Write the owner decision request** for §3.1 with the 17 pending resources and their measured outside-reader/writer sets. Do not resolve them.
6. Leave §3.2, §6, and §7 alone unless the owner acts.

**Tests to keep green (do not weaken the one red test):**

```
.venv-repair\Scripts\python.exe -m pytest -q tests\test_confined_output.py tests\test_output_root_classification.py tests\test_runtime_state_ownership_approved.py tests\test_runtime_state_ownership.py tests\test_output_roots.py tests\test_mixed_destination_effects.py tests\test_producer_census.py tests\test_effect_surface_copy_recognizers.py tests\test_effect_stream_discovery.py
```

`test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded` **must stay RED** until the gate is genuinely green.

---

## 9. What is NOT blocking and should not be touched

- **104 resolved producers are not at risk.** The last measured regression check was a per-producer diff against the baseline: 0 regressions.
- **The published registry (`registry/mutating_producers.json`) is stale by design.** `publish_registry` refuses while any producer is unclassified. Do not "repair" it.
- **~890 inherited paths are protected.** Do not stage, revert, or clean them.
- **No push without separate authorization.** A commit is technical progress, never governance acceptance.
- **`.engineering-bootstrap/quarantine/` is quarantined data, not source.** It is excluded from the canonical scan; leave it excluded.

---

## 10. Session-7 disclosure (what I changed and what I did not finish)

Changed: `scripts/sanitize_tree.py` (defect 1), `runtime/effect_surface.py` (defects 2–4), `runtime/output_root_classification.py` (defect 5), `docs/repair/evidence/px-os-1067-*.py` tooling, `registry/producer_output_roots.json` (idempotent re-pin only).

Not finished: the post-fix census; regression tests for defects 2–5; the helper-mediated proof; the pending-registration measurement.

A session-7 checkpoint and admission were appended to `registry/operational_gap_ledger.jsonl` (`px-os-1067-session7-20261104`) before any edit. **This document changes no classification and claims no release readiness.**

> 248 resolved, 125 unresolved, gate invalid, release not authorized — with the three independent gate causes named, the six analysis defects found this session fixed and disclosed, and every remaining blocker assigned to either an engineering action or an owner decision.
