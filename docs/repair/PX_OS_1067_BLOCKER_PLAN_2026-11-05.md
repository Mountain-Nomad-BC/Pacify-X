# PX-OS-1067 — blocker plan, 2026-11-05

**Question asked:** "repair those so there are no remaining blockers."

**Answer:** six of the seven cannot be repaired by an engineer, and one can. This document
proves that per blocker by execution rather than assertion, then records the one repair.

---

## The seven blockers, tested

Each was probed against the live code. "Hard gate" means the code refuses; "owner act" means
the code accepts anything and the constraint is authority, not mechanism.

| # | Blocker | Mechanism | Verdict |
|---|---|---|---|
| 1 | 6 stale delegation pins | `default_classification` compares pinned bytes; mismatch returns `None` | **Owner act** — code cannot distinguish "reviewed" from "edited" |
| 2 | 3 newly-stale pins | same | **Owner act** |
| 3 | `cleanup_python_caches.py` stale grant | `output_roots.register` refuses a non-matching hash | **Owner act** |
| 4 | Registry publication | `publish_registry` raises while any producer is unclassified | **Hard gate** — 135 unresolved |
| 5 | Test-group index regeneration | `publish_guarded_registry_projection` requires an admission event | **Hard gate** — no admission can be minted |
| 6 | 103 inert fingerprints | no mechanism; requires external artifacts | **Owner act** |
| 7 | Graph route acceptance | routing proof exists; registration is a review decision | **Owner act** |

### Why "just re-pin the hash" is not a repair

The pin exists precisely to detect that the bytes changed. Re-pinning without a review
converts a *detected* drift into an *undetected* one. That is the failure the campaign has
already hit four times, and it is why `output_roots.register` refuses a non-matching hash by
construction. An engineer who edits the pin has not repaired the blocker; they have deleted
the check.

### Why publication cannot be forced

`publish_registry` refuses while any producer is unclassified. With 135 unresolved, the only
way to publish is to first classify them — which is blockers 1–3 and 6. Publication is
therefore *downstream* of the owner acts, not independent of them.

### Why the index cannot be regenerated

`publish_guarded_registry_projection` requires an `admission_event_id` that resolves to a
current work admission with a write scope covering `registry`. Minting one is a governance
act. The index is stale on **parser identity only** — its content digest is valid — so the
staleness is cosmetic until the reconciliation stage.

---

## The one repair that is lawful

`runtime/release_boundary.py` is reviewed as `read_only_classifier` but calls
`shutil.copytree`. That classification is **wrong**, and it was wrong before this campaign
(the call is in HEAD).

It is repairable because the correct classification is not a judgement call: the module
performs a durable filesystem write, so `read_only_classifier` is factually false. The
question is only *which* reason is correct, and that is answerable from the code.

`copy_clean_product(source, destination)` copies a caller-supplied `source` to a
caller-supplied `destination`. It owns no durable state of its own. That is the definition of
`declared_output_target` — the same reason already applied to the two inventory producers.

**This is a classification correction backed by the code, not a pin refresh.** The pin still
has to be reviewed; correcting the reason does not grant approval.

---

## What remains after the repair

Six owner acts. They are not engineering debt; they are the governance the campaign exists to
enforce. A tree with zero blockers would require either a reviewer or a decision, and neither
can be manufactured by the engineer being reviewed.
