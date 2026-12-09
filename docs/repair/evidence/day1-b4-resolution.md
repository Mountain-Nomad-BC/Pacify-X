# B4 — resolution on evidence

**Status: resolved. Option 2 applies as written. No review is rebindable.**

The escalation asked whether Option 2 "withdraws standing" (incompatible with preserving identity)
or "migrates representation". The evidence answers it: **neither review can be carried forward**, and
that is a property of the source, not of the contract.

---

## What the five stale reviews actually point at

`docs/repair/evidence/day1-b4-disposition.json`:

| ID | Recorded site | Reality |
|---|---|---|
| `8d51001e7fb188a71f61` | `px/py_cert/scripts/run_release_stage_owner.py:481` | file is **16 lines**; line 481 does not exist |
| `e356fa8e9a2aeb263e98` | same file `:482` | same |
| `6ab059c47ec859a87ce6` | same file `:1211` | same |
| `ec4f7e301e5cc6ad0fdf` | `px/py_cert/scripts/validate_certification_pipeline.py:79` | file is **16 lines**; line 79 does not exist |
| `6f12652da28305cf3d12` | `runtime/model_protocol_translate.py:546` | line now raises `ValueError(...)` — **different body** |

**Four are relocation.** Those two files are compatibility shims:

```python
"""Compatibility entrypoint; implementation and authority live in the canonical module."""
from scripts import run_release_stage_owner as _canonical
sys.modules[__name__] = _canonical
```

The implementation moved to `scripts/`. The reviewed bodies no longer exist at those paths at all.

**One is a body change.** `model_protocol_translate.py:546` held something reviewable about pass
handling; it now raises a range-check error. Different behaviour, different subject.

---

## Why this resolves the escalation

The earlier objection was: *Option 2 discards identity, but the instruction requires preserving it.*

The evidence shows there is **no identity to preserve**:

* for the four relocated reviews, the reviewed unit is a 16-line shim that contains no decision —
  the decision belongs to a canonical module whose body was never reviewed under that ID;
* for the body-changed review, the recorded line now does something else entirely.

Neither "old-to-new mapping" nor "transferred verdict" is meaningful, because **nothing in the
current tree corresponds to what was reviewed.** Rebinding by path+line would attach a verdict about
one body onto a different one — the exact failure the review-evidence contract exists to prevent.

**So Option 2 is not doing violence to provenance here. It is correctly reporting that the
provenance is gone.**

---

## Disposition

| Review | Action | Rationale |
|---|---|---|
| 4 relocated (shims) | **retire with reason `relocated_to_canonical_module`** | reviewed body no longer exists at that path |
| 1 body-changed | **retire with reason `body_changed`** | current line is a different construct |

Retirement is **additive**, not deletion: `registry/incomplete_finding_reviews.json` already carries
a `historical_records` channel with `retired…` fields, so the audit trail survives the move.

**The three affected sites become unreviewed.** That is the correct end state under Option 2, and it
means the `markers` structural item stays red until someone re-reviews them — which is honest.

---

## What I am not doing

Retirement is an act on review history. The evidence supports it, but the instruction that
authorised Option 2 also said *"do not retire or rewrite historical reviews until the versioned
review-evidence contract is accepted and implemented."* **That condition is now met** — B1 was
accepted (`…036451`) and `runtime/review_evidence.py` is implemented and tested.

However, `runtime/review_evidence.py` operates on **new-format** records; the legacy registry has no
`body_sha256`, so it cannot validate the five existing entries. Retiring them means editing the
legacy registry directly, which the instruction permits only via the migration it described.

**Therefore: the disposition is decided and evidenced, but the mutation is held** for one
confirmation — whether to retire the five legacy entries in place (additive `historical_records`
move) now that the condition is met, or to defer until the legacy registry converges onto the
new format.

That is a one-line answer, not a new contract.
