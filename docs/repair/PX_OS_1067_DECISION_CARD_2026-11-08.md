# PX-OS-1067 — owner decision card, 2026-11-08

**One page. Seven decisions. Nothing here can be answered by engineering.**

Campaign state: gate **invalid**, intake **open**, **120** producers unresolved, **323** findings.
No approval, pin, grant or registry activation has been made by any session in this campaign.

Already answered and **not re-asked here**: 29 of 32 resource-group ownership decisions
(`docs/repair/evidence/px-os-1067-b7-owner-decision-register.json`, accepted 2026-11-03 by
"Ben (repository owner)"). Three remain pending and are folded into **D2** below as D2-a/b/c.

---

## What each decision is worth

| Decision | Producers / artifacts unblocked | Engineering already finished | If the answer is "no" |
|---|---:|---|---|
| D1 reviewer identity | **75** producers (69 pins + 6 delegations) | Review packages built, diffs enumerated, call sites verified | Gate stays invalid permanently; disclose |
| D2 custody ownership | **45** producers | Case-by-case classification done; library observations exist | Gate stays invalid permanently; disclose |
| D3 fresh review over unreachable pins | 53 of the 69 pins | 53 fresh-review packages ready | 53 pins stay stale |
| D4 CRLF/LF equivalence policy | 4 inert fingerprints | Proof complete: LF-normalized bytes and AST identical | 4 stay inert (do not affect the 120) |
| D5 index admission | test-group index + 2 named G08 failures | Defect fully attributed 2026-11-08 | Index stays stale, section stays red |
| D6 graph route acceptance | 1 artifact | Routing proof exists and was re-verified | Route stays unregistered |
| D7 intake close authorization | the whole release sequence | — | Nothing can be packaged or certified |

D1 + D2 alone take unresolved **120 → 0**. Nothing else in the campaign has that leverage.

---

## D1 — Who is the reviewer of record?

**The question.** Who reviews a producer's custody claim, and how is that identity recorded so a
contract can verify it rather than trusting free text?

**Why it blocks 75.** `output_roots.register` validates the source hash and nothing else.
`granted_by` is free text. `REVIEWED_DELEGATED_PUBLICATION` and
`mutating_producer_custody_reviewed` have **no writer that verifies a reviewer**. Any pin update
today is an unverifiable self-assertion, which is the mechanical re-pin this campaign forbids.

| Option | What it means | Risk |
|---|---|---|
| **A** | Name a reviewer, write a verifier contract that checks the recorded identity | Requires a real second party; smallest assumed authority |
| **B** | Repository owner is reviewer, **and** a contract is written that reads the record | Ownership and review collapse into one role; the contract is the only real control |
| **C** | Leave pins stale and disclose permanently | Gate stays invalid forever; honest, cheap, terminal |

**Option B is bigger than it looks.** No custody contract reads the ledger at all. A
reviewer-of-record record would be **inert** unless a contract is written to read it — and writing
that contract encodes a policy decision the owner has not made.

**Answer needed:** `A / B / C`, and if A or B: *who is named*, and *what evidence must the record
carry* (source hash? review timestamp? reviewed-bytes availability?).

---

## D2 — Who owns durable state that only its own writers touch?

**The question.** Every remaining custody case is a writer inside the resource's own group.
Registering a writer as owner of what it writes is the inference the campaign forbids.

| Option | What it means | Requires |
|---|---|---|
| **(a)** | Name an explicit custodian outside the group | A real, verified component — cannot be invented |
| **(b)** | Multi-owner group with an ADR'd concurrency contract | An ADR, plus a written concurrency contract |
| **(c)** | Leave unresolved and disclosed | Disclosure only |

**The three resource questions still pending in the register** (do not restate, just resolve):

- **D2-a `configured-durable-state-migration`** — Which production components configure
  `durable_state_paths`? Who owns state versus sidecar history/WAL for each? What policy governs
  history retention and deletion?
- **D2-b `remote-provider-profile-state`** — Which producer, if any, writes `profiles.json`? Is it
  authored configuration or generated state?
- **D2-c `delegated-persistent-mutation`** — Which caller/authority owns each destination? Which
  outputs are append-only evidence versus replaceable output? What cleanup/recovery policy applies
  to partial publication?

**Answer needed:** `(a) / (b) / (c)`, plus the three sub-answers above.

---

## D3 — May a fresh review supersede a pin whose reviewed bytes are unreachable?

53 of the 69 stale reviewed pins name bytes that exist in **no reachable commit**. The original
artifacts are not in this repository.

| Option | Consequence |
|---|---|
| Fresh review of **current** bytes, old pin voided | 53 pins close; the historical claim is replaced, not honoured |
| Supply the original artifacts from outside | Preserves the historical claim; needs the artifacts to exist |
| Leave unresolved | 53 stay stale |

**Answer needed:** one of the three, and if "fresh review", confirm that a review of *current*
bytes may legitimately carry the same authority as a review of the original bytes.

---

## D4 — Is there an authorized CRLF/LF equivalence policy?

4 inert fingerprints are **proved** equivalent: exact reviewed blob recovered, LF-normalized content
byte-identical, AST identical. Only CRLF differs. No normalization policy exists in `policies/`.

| Option | Consequence |
|---|---|
| Authorize a narrowly scoped policy (raw-byte identity remains the default; normalization only under explicit scope; both hashes retained) | 4 close |
| No policy | 4 stay inert forever |

These 4 are **fingerprints, not producers** — they do not affect the 120.

**Answer needed:** authorize or decline, and if authorize, who signs the policy.

---

## D5 — When intake closes, who mints the index admission?

`registry/test_group_index.json` is stale **only** on parser identity; its content digest is valid.
Regenerating it needs an admission covering **all three** write roots:

```
registry
.agentic_engineering_os_px/runtime-core
.agentic_engineering_os_px/resource-lifecycle
```

A registry-only scope is not sufficient. This also closes the two named G08 failures (see below).

**New information from 2026-11-08:** the stored parser blob (`c9b77be4…` of
`runtime/verification_inputs.py`) exists in **no reachable commit** (10 scanned). Regeneration
therefore produces an identity that no retained evidence can be compared against. If a reviewer is
expected to accept the new identity, that acceptance is a **D1-shaped** question, not an
engineering one. Regenerating without that acceptance merely replaces one unverifiable claim with
another.

**Answer needed:** who mints the admission, at which campaign stage, and whether the new parser
identity requires D1-style acceptance.

---

## D6 — Who accepts the dependency-graph publishing route?

`scripts/generated_dependency_graph.py` routes publication through the guarded owner. The routing
proof exists. Acceptance is a review decision; a proof is not an approval.

**Answer needed:** who accepts, and what evidence they need beyond the existing proof.

---

## D7 — Does the operator authorize closing repair intake?

The release sequence is fixed and ordered:

```
freeze → reconcile → profile → validate → package → install → certify
```

No step can begin while intake is open. **This is the only decision that unblocks the release
itself.**

**Answer needed:** yes/no, and if yes, the exact moment (closing intake is a one-way act for this
campaign).

---

## Minimum viable answer set

If you want the maximum movement for the fewest decisions:

1. **D1 = B** (owner as reviewer **plus** a written verifying contract) → +75
2. **D2 = (a) or (b)** with the three sub-answers → +45
3. Everything else can wait.

That is unresolved **120 → 0**, leaving only artifacts (index, 103 fingerprints, graph route) for a
later pass.

If you want the *minimum* defensible answer:

1. **D1 = C** and **D2 = (c)** — disclose permanently, keep the gate invalid.
2. Stop. No further engineering will change the count, because every remaining producer waits on
   one of these two.

---

## What is already done and needs no decision

- **G09 (2026-11-08)** — archive destructive-window custody reproduced and repaired; 139 archive
  tests pass; the reproductions were proved load-bearing by disabling the repair and watching them
  fail. See `PX_OS_1067_HANDOFF_2026-11-08.md` §4.1.
- **G08 (2026-11-08)** — every failing node in `testing-governance` is now named and attributed.
  Three causes, all correctly red: stale index (**D5**), the standing gate test, and one
  host-dependent timing assertion. See `docs/repair/evidence/px1067-g08-attribution-2026-11-08.json`.
