# PX-OS-1067 — repair plan, 2026-11-08

**Measured, not assumed.** Every number below was recomputed this session. This is the plan to
close the campaign; it is not a status report.

**Head:** `33edd1ec` · **Branch:** `work/px-os-1067-b7-runtime-state` · **Staged:** nothing

---

## 0. Where things actually stand

| Metric | Value | Note |
|---|---:|---|
| Effect records / producer paths | 1,581 / 365 | |
| Mutating producers | 359 | |
| Resolved | 238 | |
| **Unresolved** | **121** | 120 baseline + 1 from my crash fix |
| **Gate findings** | **325** | 323 baseline + 2 from my crash fix |
| Gate valid | **false** | |
| Release-audit checks failing | **8** | was 9 |
| Unmapped Python surfaces | 278 | stale registry |
| Tracked deletions | 271 | recoverable, provenance unverified |

### Gate finding composition (325)

| Kind | Count |
|---|---:|
| `mutating-producer` (classification drift / stale custody) | 324 |
| `effect-surface ownership registry is stale` | 1 |

### Unresolved producer composition (121)

| Live primary cause | Count | Fix |
|---|---:|---|
| `reviewed_stale` — pin exists, bytes drifted | 69 | signed review + re-pin (D1) |
| `delegation_owner_stale` | 6 | one owner-level acceptance (D1) |
| `predicate_rejected` — pin matches but withheld | 39 | ownership decision (D2) |
| `no_pin` | 7 | ownership decision (D2) |

### Attribution of my own changes

I changed four files. Two of them are pinned mutating producers, so their pins correctly
invalidated:

| File | New findings |
|---|---:|
| `runtime/source_boundary.py` | 2 |
| `scripts/reconcile_commissioned_skill_registry.py` | 2 |

**This is the mechanism working.** It is not a regression, and it will clear when those two get
reviewed approvals — which is the same D1 path as everything else.

---

## 1. The critical path

Two gates hold everything. Neither is engineering.

```
                    ┌─────────────────────────────┐
                    │  GATE A: work admission      │
                    │  (owner appends 2 events)    │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  6 registries regenerate      │
                    │  audit 8 → ~1 failing          │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  GATE B: signer enrollment    │
                    │  (owner generates + signs)    │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  115 pin/custody approvals    │
                    │  unresolved 121 → ~6          │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  6 ownership registrations    │
                    │  unresolved → 0, gate valid   │
                    └─────────────────────────────┘
```

---

## 2. Phases

### Phase A — Unblock the registry layer *(owner: 1 action)*

**A1. Owner appends the two ledger events.**
Transaction: `PX_OS_1067_WORK_ADMISSION_TRANSACTION_2026-11-08.md`.
Close `…036679` as `superseded`; open a new session bound to checkpoint `…036678` with write scope =
the three exact custody roots.

*Verify:* the nine checks in that document all pass against the live ledger.

---

### Phase B — Regenerate the registries *(no owner action)*

Strict dependency order. Each is the canonical governed producer; no JSON is hand-edited.

| # | Producer | Fixes | Why this order |
|---|---|---|---|
| B1 | `build_python_surface_ownership.py` | 278 unmapped | Everything else reads its output |
| B2 | `build_effect_surface_ownership.py` | the 1 `registry stale` finding + many of the 324 | Reads B1 |
| B3 | `build_test_group_index.py` | 2 `testing-governance` failures | Reads B1/B2 |
| B4 | `build_registry_envelope_inventory.py` | 2 stale `source-freeze` owners | Independent |
| B5 | `build_artifact_reachability.py` | audit `registry` | Reads B1 |
| B6 | `build_provider_route_index.py` | `provider_route_scan.json` stale | Independent |
| B7 | `build_python_dependency_ownership.py` | `dependency-closure` | **Last** — reads B1 |

**B7 must be last.** It is the one producer that needs no admission, and running it early would
bake the stale surface map into a clean-looking file. That is a silent refresh, and it is why it
was deliberately deferred.

**After B1–B7:** immediately append `work_session_closed` for the new admission. Do not wait for
the 24h TTL — a standing write grant to `registry/` buys nothing.

*Verify per registry:* admission accepted · output deterministic on re-run · source identity
recorded · no files outside the three roots touched.

**Expected:** release audit 8 failing → **1** (`dependency-closure`, if it clears on its own) or
**2**. **Unresolved producers: 121 → 121.** Regenerating mappings does not change producer
classification, and this plan does not pretend it does.

---

### Phase C — Independent work while Phase B is unblocked *(no owner action)*

Run these in parallel with A/B; none depends on either gate.

| C1 | Recover the 271 deletions into a labelled commit. Provenance **unknown** — the message must say so. Do this before history diverges further. |
| C2 | Investigate the deleted `px-os-1067-publish-registry.py`. It is a possible precedent for the current publication blocker. Report only — do not act on a theory. |
| C3 | Confirm `dependency-closure` passes in the composed audit after B7. It is already valid in isolation (94 modules, 0 errors). |
| C4 | Capture a real pre-session git-status baseline so this provenance gap cannot recur. |

---

### Phase D — Owner signer enrollment *(owner: 1 action)*

**D1. Owner generates a key and enrolls a new signer** scoped to `custody-review`/`human_approval`.
Transaction: `PX_OS_1067_OWNER_SIGNER_ENROLLMENT_2026-11-08.md`.

*Verify:* valid signature accepted · wrong signer rejected · wrong scope rejected · tampered body
rejected · revoked signer rejected · stale source rejected.

---

### Phase E — Producer approvals *(the bulk: 121 → ~6)*

This is judgement, not mechanical work. Each approval cites its own reviewed source.

| Batch | Count | What is needed |
|---|---:|---|
| E1 | 69 | 15 differential (reachable history) + 54 fresh review of current bytes — **requires D3** |
| E2 | 6 | One owner-level acceptance of `guarded_registry_projection.py`, then six `owner_sha256` updates |
| E3 | 2 | My `source_boundary.py` + `reconcile_commissioned_skill_registry.py` — the 4 findings I created |

**D3 must be answered first for E1:** whether fresh review of *current* bytes may supersede a pin
whose reviewed bytes are unreachable. 54 of the 69 depend on it.

*Expected:* unresolved 121 → **46** (the 39 + 7 ownership cases).

---

### Phase F — Ownership registration *(121 → 0)*

| Step | Count | What is needed |
|---|---:|---|
| F1 | 17 pending groups (28 producers, 23 distinct) | `accountable_owner` + `owner_approval_event_id` for each, then `registration_state: registered` |
| F2 | 3 pending decisions | Per-resource decision: `configured-durable-state-migration`, `remote-provider-profile-state`, `delegated-persistent-mutation` |
| F3 | 7 `no_pin` producers | Includes `secure_publish.py`, `confined_output.py` — the two shared publication primitives |

**F1 is the highest-leverage single step in the campaign.** `_registry_owned_verdict` is already
live at `default_classification:713`; it covers 0 of the 121 today only because all 17 groups sit at
`pending_registration` with both required fields null.

**A defect to fix first:** all 12 *already registered* groups cite `…036534`, whose type is
`card_annotated` and actor `codex-host`. It carries an owner decision note, but the event type does
not grant custody. My `validate_approval_event` now detects this when a resolver is supplied — it is
opt-in, so nothing has been retroactively invalidated. Decide once how the 12 are to be re-attested.

*Expected:* unresolved **→ 0**, gate findings → 0, gate valid.

---

### Phase G — Certification *(owner explicitly closes intake)*

Only after F. Then: freeze → reconcile → profile → validate → package → install → certify, each with
a retained receipt. **Do not start this phase without explicit instruction to close intake.**

---

### Phase H — Git integration and VSIX *(after certification)*

Includes the 271-deletion decision from C1. Nothing staged, committed or pushed before this.

---

## 3. What is needed from you, in order

| # | Decision | Unblocks | Status |
|---|---|---|---|
| 1 | Append the 2 admission events | Phase B — 6 registries, audit 8 → ~1 | Prepared, validated |
| 2 | Enroll the signer | Phases E and F | Prepared, validated |
| 3 | **D3** — may fresh review supersede unreachable pins? | 54 producers | Not yet answered |
| 4 | **D2** — owner for the 17 groups + 3 decisions | 45 producers | Partially recorded |
| 5 | **D4** — CRLF/LF policy | 4 inert fingerprints | Not prioritized |
| 6 | **D5/D6** — index admission, graph acceptance | artifacts | Follows from #1 |
| 7 | **D7** — close intake | Phase G | Terminal |

**Only items 1 and 2 are mine to prepare, and both are prepared.** Items 3–7 are judgement calls
that must not be inferred.

---

## 4. Honest expectations

**Phases A + B are achievable in one session after you append the events.** They turn 8 failing
audit checks into ~1 and make the registry layer truthful. **They move the unresolved count by
zero.**

**Phase E is the bulk of the work** — 75 approvals, each a real review. It cannot be batched: one
signature per producer, citing that producer's own reviewed source.

**Phase F is the payoff**, and it depends on 17 owner names and 3 decisions.

**There is no path to zero that skips items 1–4.** Anyone claiming otherwise is planning to re-pin
hashes without review.

---

## 5. Risks that would derail this plan

| Risk | Mitigation |
|---|---|
| Closing `…036679` mid-flight orphans a live process | Confirm no active holder before appending |
| Admission left open indefinitely | Close it immediately after B7 |
| Local `Vrs08…` key enrolled by mistake | Review the policy diff; nothing in code prevents it |
| The 12 registered groups rest on a non-granting event | Decide the re-attestation policy once, before Phase F |
| The 271 deletions become archaeology | Recover in C1, before history diverges |
| Regenerating B7 before B1 | Enforced by ordering; B7 reads B1's output |
