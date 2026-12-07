# ADR-REV1XX-REVIEW-EVIDENCE-001: a versioned review-evidence contract

Status: **proposed — design only.** Not registered, not implemented, and the existing review
registry is **not** migrated by this document.

| | |
|---|---|
| Date | 2026-11-01 |
| Gap | `PX-OS-1067` |
| Predecessor | `ADR-REV1XX-PREVERDICT-POPULATION-001.md` |
| Triggering evidence | `docs/repair/evidence/day1-stale-table.py.txt`, `day1-stale-sites.py.txt` |

---

## 1. Why this exists

`registry/incomplete_finding_reviews.json` stores a review as `{id, path, line, rule, classification, rationale}`.
The `id` is **content-derived**: it hashes the path, rule and a semantic excerpt of the body.

That design detects staleness well — change the body and the ID changes, so the old review no
longer matches any finding and is reported as `stale_reviews`. **Five such reviews exist right
now.** But it cannot *explain* staleness, because it stores no fingerprint of the body that was
reviewed. The consequences are concrete:

* a reviewer cannot tell whether the site was removed, moved, or rewritten;
* a review cannot be safely rebound to a new site, because there is no evidence of what it judged;
* retiring a stale review is an irreversible act on review history with no auditable basis.

The five current stale reviews are therefore **blocked**, not because the right answer is
unclear, but because the evidence needed to justify retiring them was never recorded.

## 2. Contract

### 2.1 Record

```jsonc
{
  "schema_version": "px.review-evidence/1.0",
  "review_id": "<deterministic: sha256(canonical body of the fields below)>",
  "finding": {
    "path": "runtime/example.py",
    "rule": "python-pass",
    "identity_sha256": "<the finding id as produced by the scanner>",
    "body_sha256": "<sha256 of the exact reviewed region>",
    "line": 63
  },
  "decision": "protocol_contract",
  "rationale": "…",
  "authority": {
    "kind": "owner|delegated_reviewer|automated",
    "reference": "<ledger event id, admission id, or instruction reference>"
  },
  "policy_version": "policies/…@version",
  "recorded": {"utc": "…", "event_id": "<ledger event, if any>"},
  "supersedes": "<review_id|null>",
  "retired": {"reason": "…", "utc": "…", "authority": "…"}   // present only when retired
}
```

Required properties:

* **`body_sha256` is mandatory and exclusive.** A review asserts a decision about specific
  bytes. Without the bytes, the decision is unattributable — which is the current failure.
* **`authority` is not free text.** A review must name who decided. An `automated` authority
  cannot carry a `protocol_contract` decision: that classification is a claim about intent, and
  intent is only knowable from whoever owns the interface.
* **`supersedes` forms a chain, not an edit.** A re-review creates a new record; the old one
  gains `retired` and keeps its content forever.
* **Retirement is an event, not a deletion.** `retired` is additive. Removing a record is
  forbidden, because the history *is* the evidence that staleness was detected and handled.
* **Deterministic `review_id`.** Canonical JSON of the record without `review_id`, `retired`,
  `recorded`; sorted keys, UTF-8, no timestamps. Two identical reviews produce one ID.

### 2.2 Staleness

| State | Test | Required behaviour |
|---|---|---|
| current | a finding exists whose `identity_sha256` matches | review applies |
| superseded | `supersedes` names it and the successor is current | inert, retained |
| stale | no finding matches the identity | **fail closed for the site**: the finding appears unreviewed |
| orphaned | the path no longer exists | stale + recorded as `path_missing` |

Never: rebind by similar text, by line proximity, or by matching rule name alone. Those are
exactly the heuristics that would silently transfer a decision to a body it never judged.

### 2.3 Migration of existing records

Existing records have **no `body_sha256`**, so they cannot be converted into this format
truthfully. Three options, and the document takes no decision between them:

1. **Grandfather** — keep legacy records as-is, mark them `authority.kind: "unattributed"`, and
   accept that they cannot be retired with evidence.
2. **Re-review** — treat every legacy finding as unreviewed and require fresh decisions. Highest
   integrity, highest cost.
3. **Freeze** — accept the legacy set as immutable history and require the new format only for
   new reviews.

The current five stale reviews are affected identically under all three: none can be retired
with evidence from the existing registry.

## 3. Alternatives considered

| Alternative | Rejected because |
|---|---|
| Add `body_sha256` to the current flat registry | It has no `supersedes`/`retired` and no authority field; staleness would remain unexplainable. |
| Store the reviewed body text in the review | Duplicates source, and a review of a 200-line body would bloat the registry without improving attribution over a hash. |
| Recompute the ID at review time from the current body | That is what happens now — it proves the review matches *something*, not that the reviewer saw it. |
| Retire stale reviews by hand with a rationale | The rationale would be unverifiable; this is what the contract exists to prevent. |

## 4. Security implications

* **Prevents silent decision transfer.** The main threat is a stale `protocol_contract`
  classification silently applying to a rewritten body. `body_sha256` makes that a hard mismatch.
* **Prevents self-certification.** `authority` must name an owner or admission; an automated
  review cannot approve an intent claim.
* **Adds a retention obligation.** Retired reviews are never deleted, so the registry grows
  monotonically. That is intentional: it is evidence, not configuration.
* **Does not approve anything.** This contract governs *how a review is recorded*, not what may
  be reviewed.

## 5. Required regression tests (when implementation is authorised)

1. A review whose body changed stops matching and the site reports unreviewed.
2. A review with `body_sha256` matching the current body applies.
3. Retiring adds `retired` and preserves every other field byte-for-byte.
4. A re-review creates a new `review_id` and sets `supersedes` on the successor.
5. An `automated` authority cannot carry `protocol_contract`.
6. Two identical reviews produce one `review_id`.
7. A missing `body_sha256` is rejected, not defaulted.
8. A path that no longer exists reports `path_missing`, not a silent match.
9. Rebinding a review to a same-named but different body fails.
10. Legacy records without `body_sha256` load without being treated as current.

## 6. Open questions for the owner

1. Migration option 1, 2 or 3 (§2.3).
2. Is `authority.kind: delegated_reviewer` admissible, and recorded how?
3. Does retirement require a ledger event, or is the record's own `retired` block sufficient?

No answer is assumed. Implementing this without one would invent the ownership rules the
contract is meant to encode.
