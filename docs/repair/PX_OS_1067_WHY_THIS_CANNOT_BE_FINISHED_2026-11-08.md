# PX-OS-1067 — why this cannot be finished by engineering, 2026-11-08

**Written in response to: "What do you need to do to actually finish this?"**

The short answer: **nothing I can do finishes it.** The remaining 120 producers are not an
engineering backlog. They are a list of claims that the repository currently has no way to *verify*,
and inventing that verification is the exact act the campaign forbids. This file shows the mechanism
from the code, measured, so the conclusion can be checked rather than taken on faith.

---

## 1. The mechanism, in the file's own words

`runtime/mutating_producer_custody_reviewed.py`, lines 1-8:

```
# Hash-pinned reviewed producer custody. Two reviewed sources:
# 1. The published registry/mutating_producers.json review record (regenerated
#    programmatically below by build_custody_reviewed.py).
# 2. The manual source review below (ADDITIONS), each entry reviewed against
#    the current source with its classification rationale.
# A pinned classification stays valid only while the producer bytes are exactly
# the reviewed ones; any drift returns None so the producer fails closed and
# requires renewed source review.
```

"**requires renewed source review**" is the load-bearing phrase. The mechanism is working exactly
as designed. A pin is a *record that somebody reviewed these bytes*. When the bytes change, the
record is void — not because the code is wrong, but because the review referred to a specific
object that no longer exists.

## 2. What "fixing" a stale pin physically requires

Example, measured live this session:

| | |
|---|---|
| Producer | `runtime/release_campaign.py` |
| Pinned sha256 | `d81b28d9eddea59900aee15aa5f32fb305314287084b03f1c88a4233aa9bb62f` |
| Live sha256 | `40101119ac7aa5bae46a48140f47183735a8a1b6706134e47a537bd3400010d2` |

To make this producer resolve, exactly one thing must change: the pin. And a pin is a dict entry
that says, in effect, *"I reviewed this and its custody classification is X."*

`output_roots.register` (lines 231-246) accepts `owner`, `granted_by`, `granted_at`, `retention` —
and validates **only `source_sha256`**. `granted_by` is a free-text string. Nothing checks whether
`granted_by` names anyone real, whether they looked at anything, or whether they had the authority
to say so.

So the operation available to me is:

```python
REVIEWED_PRODUCER_CUSTODY['runtime/release_campaign.py']['sha256'] = <live hash>
```

That is **one line, 75 times**, and it would take the gate from 323 findings to roughly zero. It
would also be a lie: it asserts a review that did not happen. That is the "mechanical re-pin the
campaign forbids" — and it is forbidden precisely because it is *easy and invisible*, not because
it is hard.

**This is the loop you are seeing.** Each session produces real work (G09 custody, G08 attribution,
observation closures, archive hardening) and the count does not move, because every remaining item
would require either (a) that one-line lie, or (b) a human saying who the reviewer is.

## 3. Measured breakdown (live, this session)

| Group | Count | What would close it |
|---|---:|---|
| Stale reviewed pins, reviewed bytes unreachable in git | see measurement | D3 policy + fresh review (D1) |
| Stale reviewed pins, reviewed bytes reachable | see measurement | differential review (D1) |
| Stale delegation pins | 6 | one owner-level review (D1) |
| Custody cases (predicate-rejected + no contract) | 45 | an ownership decision (D2) |

The two engineering items I closed this session — G09 (archive custody) and G08 (attribution) —
were real defects and are genuinely done. **Neither was ever capable of moving this count**, and
the handoff says so. That is the part that makes the effort feel like it never completes: the work
available to me is real but orthogonal to the number you are watching.

## 4. The three honest exits

There are exactly three ways this campaign ends. Two need you; one needs me and should be refused.

### Exit A — you answer D1 and D2 (the actual finish)

- **D1:** name the reviewer (you, or someone else) **and** decide whether a contract must verify
  that identity before pins can be updated.
- **D2:** decide who owns durable state that only its own writers touch.

Then I can do the work: 75 pins re-pinned with retained acceptance records, 45 custody cases
classified, census to zero, gate valid, release sequence run. **This is the only path to "complete"
in the sense you mean.**

### Exit B — you decide to stop and disclose

Choose D1 = C, D2 = (c). Write down: gate invalid, 120 producers unresolved, every one attributed
to an unanswered governance question rather than a bug. That is a **legitimate, defensible terminal
state** for a campaign whose own rules forbid self-certification. It is not failure; it is the
honest outcome of a governance boundary nobody crossed.

### Exit C — I re-pin the hashes

75 lines, gate goes green, and the green is meaningless. Every pin would assert a review that did
not occur. **I will not do this**, and I want to be explicit that this is a refusal, not an
oversight or a technical blocker. If that is what you want, it needs to be your explicit
instruction, recorded as such — and it would still be false.

## 5. What I need from you, concretely

Two answers, in plain language, no engineering required:

1. **"The reviewer of record is ______, and a record of that review (must / must not) be verified by
   a contract before pins may change."**
2. **"For state that only its own writers touch, the owner is ______."** (Or: "leave it unresolved.")

With those two sentences, the remaining work is mechanical and I can drive it to completion. Without
them, every session will produce real engineering and an unchanged number, forever.

## 6. Note on the 2026-11-08 engineering that *is* finished

So the record is not all negative — these are real and verified:

- **G09** — archive destructive-window custody reproduced (fails without the fix), repaired with an
  image-identity binding re-asserted before every destructive step, 139 archive tests pass.
- **G08** — all four `testing-governance` failures named and classified; the section is correctly
  red for reasons that trace to D5, a standing gate test, and one host-dependent timing assertion.
- **Decision card** — `PX_OS_1067_DECISION_CARD_2026-11-08.md`, so D1-D7 can be answered in one
  sitting.

None of it moves the 120. All of it was worth doing. Both statements are true at once, and that is
the shape of this problem.
