# Rev1.xx Day1 — delegation and mixed-destination contract design — 2026-11-01

Design only. No producer classified, no policy registered, no registry published.

Every count below was re-derived in this session; four of the instructed premises were corrected by
that derivation and are flagged as such.

---

## 1. Summary of corrections

| Premise | Verified |
|---|---|
| "nine delegated-publication producers" | **seven** use `publish_guarded_registry_projection`; two do not |
| "the remaining three no-write cases" | they are **not** no-write — they record `str.replace` false positives |
| "26 helper-mediated producers" | **17** are genuinely untraced; **9** write to plain function parameters the audit missed |
| "six mixed-destination producers" | **confirmed, six** |

Evidence: `day1-destination-audit.json`, `day1-helper-mediated.json`, `day1-helper-or-param.json`.

---

## 2. B6-D1 — delegated publication

### The seven, verified individually

| Producer | Call site | Publication |
|---|---|---|
| `scripts/build_artifact_reachability.py` | `publish_guarded_registry_projection(...)` | guarded projection |
| `scripts/build_cognitive_index.py` | same | guarded projection |
| `scripts/build_historical_external_references.py` | same | guarded projection |
| `scripts/build_provider_route_index.py` | same | guarded projection |
| `scripts/build_python_surface_ownership.py` | same | guarded projection |
| `scripts/build_registry_envelope_inventory.py` | same | guarded projection |
| `scripts/build_test_group_index.py` | same | guarded projection |

**Verified: none of these seven performs any direct filesystem write.** Their entire durable effect
is the projection call.

### The other two are not delegations

| Producer | Discovery record | Reality |
|---|---|---|
| `scripts/extract_structured_text.py:49` | `extract` | archive extraction to a caller path — an ordinary output effect, not publication |
| `scripts/reconcile_cohesion_cards.py` | `card.replace(...)` @1171, @1303 | **`str`/record replacement**, a discovery false positive |

`reconcile_cohesion_cards` is a further instance of the `str.replace` class already fixed in
`effect_surface`; it persists only because the producer was never re-evaluated. It should not receive
any ownership classification — it should be re-evaluated.

### Publication ownership, as it actually is

`runtime/guarded_registry_projection.publish_guarded_registry_projection` is the owner. Its
guarantees are already implemented and tested (`tests/test_publication_custody_guard.py` exercises
the real guard, not a mock):

- requires a bound admission;
- enforces the custody chain;
- rejects path links;
- writes through a guarded projection rather than a raw path.

**So the delegating callers inherit no write permission at all.** They never touch the filesystem;
the projection does. The nine were never "unresolved producers with an unknown destination" — seven
are correct callers and two are not publication at all.

### Proposed classification `delegated_publication`

| Property | Definition |
|---|---|
| Owner | the publication implementation (`guarded_registry_projection`) |
| Caller authority | none over the filesystem; authority is the bound admission |
| Inherited write permission | **none** — the caller has no path parameter at all |
| Revocation | revoking the admission stops publication at the next call, because the guard checks per publication |
| Audit evidence | the admission reference and the projection's own custody record |

**Positive acceptance tests**

1. A caller with a valid admission publishes successfully.
2. The classification resolves only while the caller's source fingerprint matches.
3. The caller's effect surface contains exactly the projection call and no direct write.

**Negative acceptance tests**

1. A caller with **no** bound admission is refused at publication (already enforced by the guard).
2. A caller that also writes directly to a path **must not** qualify — it is a mixed producer (B6-D2).
3. A drift in the caller's source invalidates the entry.
4. A producer whose only "write" is `str.replace` does not qualify.
5. A caller cannot name a destination: there is no parameter that would let it.

**Risk of double counting:** if `delegated_publication` were also credited to the projection owner,
the effect would count twice. The classification must therefore assert *the caller has no filesystem
effect*, and the projection's own entry remains the sole owner of the write.

---

## 3. B6-D2 — mixed destinations

### The six, verified

Each writes to a caller-supplied path **and** to a self-resolved location. Every write carries its
own provenance; the contract must map each independently.

| Requirement | Design |
|---|---|
| Distinguish caller vs self-resolved | per-write `origin` already recorded; the contract consumes it per write |
| Map each write to a rule | a mixed producer holds **two** entries, one per destination class |
| Authorization per class | caller class: caller authority; self class: a root grant |
| One destination must not authorize another | each write is resolved independently; no shared token |
| Preserve destructive / reclamation | a destructive site disqualifies the producer from **both** classes |
| Reject partially authorized mutations | if either class is unresolved, the **whole** producer is unresolved |
| Helper-mediated effects | resolved where observable; otherwise the producer stays unresolved |

**Positive tests**

1. A producer whose caller-class write is authorized and whose self-class root is granted resolves.
2. Each class cites its own authority reference.
3. Revoking one class leaves the other effective but the producer **unresolved** (partial authority
   is a refusal, not a downgrade).

**Negative tests**

1. A producer with an authorized caller write and an **unauthorized** self root is unresolved.
2. A producer that writes the same path from both classes is rejected as ambiguous.
3. A destructive site refutes both classes.
4. A single grant must not satisfy two different destination classes.
5. A producer with three destination classes is rejected as unsupported rather than partially handled.

**No blanket exemption.** The contract exists precisely so that "this producer does two things"
cannot be waved through by one of them.

---

## 4. B6-D3 — helper-mediated destinations

### The 26 are not what they were called

`day1-helper-or-param.json` resolves every destination expression:

| Kind | Count |
|---|---:|
| Plain function parameter | 7 |
| Derived from a parameter | 9 |
| **Genuinely untraced** | 32 |

Fully untraced producers: **17**, not 26.

**Sixteen destinations are plain function parameters** (`root: Path`, `out: Path`) that my earlier
audit missed because it only consulted module-level assignments. That is an **audit defect**, not a
missing interprocedural resolver — and it means those producers are much closer to analysable than
their classification implied.

### Recommendation on a general resolver

**Not justified yet, and not justified by these numbers.** The 17 genuinely untraced producers write
through a small set of local helpers, but building interprocedural provenance is a substantial
capability with a real risk of false confidence.

A cheaper, deterministic step comes first: **fixture-based resolution** — before declaring a
destination untraceable, execute the producer's destination computation in a sandbox with known
arguments and observe where it resolves. That is deterministic, requires no inference, and directly
answers "what path does this produce?".

**Do not** introduce filename heuristics or inferred ownership.

**Risk of missing effects:** an untraced write is indistinguishable from no write. That is why the
17 must stay unresolved rather than being treated as clean.

---

## 5. The three remaining no-write cases

Verified individually — **none is a no-write producer**:

| Producer | Discovery record | Reality |
|---|---|---|
| `scripts/bootstrap_operational_gap_ledger.py:94` | `replace` | `str` replacement, false positive |
| `scripts/reconcile_live_walk_reports.py` | `replace` | `str` replacement, false positive |
| `scripts/reconcile_unverified_operational_controls.py` | `replace` | `str` replacement, false positive |

All three are instances of the same `str.replace` class. They need **re-evaluation under the corrected
discovery**, not a new contract. If they then show no write, they are correctly not producers.

---

## 6. Does existing policy already express either classification?

| Proposed | Closest existing mechanism | Gap |
|---|---|---|
| `delegated_publication` | `REVIEWED_DELEGATED_PUBLICATION` in `mutating_producer_registry` | Already binds a caller to an owner by source fingerprint — **the mechanism exists**, only the vocabulary is absent |
| `mixed_destination_effects` | none | No existing contract expresses per-write-class authority |

**So `delegated_publication` is mostly a naming and evaluation question, not new machinery.**
`mixed_destination_effects` is genuinely new.

---

## 7. Recommended implementation order

1. **Re-evaluate the four `str.replace` producers** under corrected discovery — removes four false
   entries before any new contract lands. Cheapest, highest certainty.
2. **`delegated_publication`** — reuses `REVIEWED_DELEGATED_PUBLICATION`; seven producers, all with
   verifiable call sites.
3. **Helper-mediated parameter resolution** — closes the 16 audit misses; pure analysis, no policy.
4. **`mixed_destination_effects`** — the six, most complex, must not be rushed.
5. **`reports/` grant** — remains dormant. **Recommend retiring the definition**: no producer adopts
   the root and none can without changing destinations, which the instruction forbids.

---

## 8. What remains unimplementable without further authority

| Item | Requires |
|---|---|
| `delegated_publication` implementation | acceptance of this design as a contract |
| `mixed_destination_effects` implementation | acceptance of this design as a contract |
| Any producer classified under either | the accepted contract **and** individual evidence |
| `reports/` grant activation | a producer that actually adopts the root, or retirement |

Census preserved: 378 producers / 214 resolved / 164 unresolved. Nothing reclassified.
