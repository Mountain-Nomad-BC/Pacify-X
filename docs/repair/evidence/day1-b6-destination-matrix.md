# B6 — destination compatibility audit of the 84 unresolved `scripts/` producers

Read-only audit. No producer registered, no grant activated, no source changed.

| | |
|---|---|
| Population | **84** unresolved `scripts/` producers |
| Accounted for | **84** — no omissions, no duplicates (asserted in the tool) |
| **Compatible with `reports/`** | **0** |
| Conditionally compatible | 7 |
| Different-root | 33 |
| Unresolved | 44 |

Evidence: `docs/repair/evidence/day1-destination-audit.json` (per-producer rows),
`day1-destination-audit.py.txt` (the tool).

---

## 1. Result: the pending grant has no eligible producer

**Zero of the 84 write into a destination that is *guaranteed* beneath `reports/`.**

This is not a near miss. A producer qualifies as compatible only if every content write resolves
under `reports/` for **every** invocation, which requires the destination to be non-configurable.
Nothing in the family does that: they either take a caller path, or they name their own root.

The pending grant (`reports/`, `durable-projection`, release-owner authority, strict descendant)
therefore stays **pending and unactivated**. No registration was created.

---

## 2. Aggregate classification

| Classification | Count | Meaning |
|---|---:|---|
| Compatible | **0** | provably under `reports/` for all invocations |
| Conditionally compatible | 7 | caller-supplied destination; `reports/` possible, never guaranteed |
| Different-root | 33 | producer resolves its own durable root, or has a destructive site |
| Unresolved | 44 | destination not traceable by this audit |

### Why "conditionally compatible" is not authority

The seven take an `--out`-style argument. A caller *may* pass `reports/x.json`, but nothing in the
producer constrains it. Registering one against `reports/` would assert containment that does not
exist — the same failure as the two rejected pilot candidates, in a subtler form.

| Producer | Destination origin |
|---|---|
| `scripts/build_integration_disposition.py` | caller option |
| `scripts/build_operation_health_snapshot.py` | caller option |
| `scripts/build_reclamation_learning_promotion.py` | caller option |
| `scripts/import_adversarial_reaudit.py` | caller option |
| `scripts/inventory/build_file_inventory.py` | caller option |
| `scripts/inventory/rehash_inventory_partitions.py` | caller option |
| `scripts/map_archives.py` | caller option |

**A "could point into `reports/`" producer is not a "guaranteed under `reports/`" producer.** The
instruction asks for the distinction; this is it, and every one of the seven falls on the wrong side.

---

## 3. The 44 unresolved, decomposed

Not one cause — three, each a different missing contract:

| Reason | Count | What it means |
|---|---:|---|
| destination could not be traced | 26 | write passes through a helper or an expression the audit cannot follow |
| no write detected by this audit | 12 | **see §4 — this is the delegation gap, now quantified** |
| mixed caller and self-resolved destinations | 6 | writes to both a caller path and its own root; no single contract covers both |

---

## 4. Newly quantified: nine producers write only through a delegated owner

Cross-checked against `discover_effect_surfaces`. Of the 12 the audit found "no write" in, **9**
record exactly one effect: `publish_guarded_registry_projection`.

```
scripts/build_artifact_reachability.py
scripts/build_cognitive_index.py
scripts/build_historical_external_references.py
scripts/build_provider_route_index.py
scripts/build_python_surface_ownership.py
scripts/build_registry_envelope_inventory.py
scripts/build_test_group_index.py
scripts/extract_structured_text.py          (extract)
scripts/…
```

These **publish registry artifacts through the guarded projection owner**. They are not
output-root producers at all — the projection owns their writes. Registering them under
`reports/` would be wrong in principle: they do not own their destination.

The other three (`bootstrap_operational_gap_ledger`, `reconcile_live_walk_reports`,
`reconcile_unverified_operational_controls`) record only `str.replace`/`card.replace` labels —
additional instances of the discovery false positive already fixed in `effect_surface`, still
present because those producers are not re-evaluated.

---

## 5. Special investigation — `build_partition_campaign_report.py`

**It is not in the 84.** Batch 2 resolved it. Audited anyway, as instructed.

| Fact | Value |
|---|---|
| Option | `--output` |
| Required | **no** |
| Default | **none** (`store_true` style path resolved by the caller, not a fixed `reports/` path) |
| Writes | `build_report(parts_root)` returns a dict; the CLI writes it to the caller's `--output` |
| Containment | none |

**Conclusion: the default does not establish a legitimate `reports/` destination.** There is no
default at all — the omission means the producer produces nothing durable, and any destination it
does write is entirely the caller's. That is the *convenient path callers can override* case, not a
`reports/` convention.

Its existing classification is unchanged. Its defaults and output behaviour were not modified.

---

## 6. Distinctions preserved

The instruction required keeping these three apart; the audit does:

| Concept | Producers here | What it grants |
|---|---|---|
| **Caller-directed output** | the 7 conditional | permission to write where the caller says — no ownership |
| **Durable-projection ownership** | 9 delegated | the projection owner owns the artifact, not the script |
| **Recoverable reclamation** | the 33 with destructive sites | deletion authority under retention policy, never an output contract |

A producer satisfying one does not satisfy the others. Several in this family qualify for
`declared_output_target` (caller-directed) while being entirely incompatible with `reports/`.

---

## 7. What this audit did not do

- Did not activate the pending grant.
- Did not register any producer.
- Did not alter any producer's destination, defaults or behaviour.
- Did not modify `runtime/output_roots.py`, any guard, or any policy.
- Did not publish a registry.

## 8. Policy gaps this exposed

1. **Delegated publication has no output-root representation.** Nine producers correctly delegate
   to the guarded projection, and no contract expresses "this producer's writes belong to that
   owner" in the output-root vocabulary. They appear as unresolved indefinitely.
2. **"Mixed" producers need a second contract.** Six write to both a caller path and their own
   root; neither the output contract nor a root grant covers the combination.
3. **`reports/` is a convention with no producer.** Nothing in the tree names it as a root, so a
   grant over it has nothing to govern until a producer adopts it explicitly.

## 9. Recommendation

The `reports/` grant should stay pending. If it is to become live, the smallest honest path is to
create **one** producer whose destination is provably `reports/<fixed name>` and register that —
rather than retrofitting an existing generator whose real destination is somewhere else.
