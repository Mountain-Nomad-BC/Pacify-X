# ADR-REV1XX-RUNTIME-STATE-OWNERSHIP-001: ownership of runtime self-owned durable state

Status: **proposed — design only.** Establishes no owner, classifies no producer, creates no
exemption. Not registered in `policies/policy_index.json`.

| | |
|---|---|
| Date | 2026-11-01 |
| Gap | `PX-OS-1067` |
| Scope | ~61 unresolved producers whose first path segment is `runtime/` |
| Predecessors | `ADR-REV1XX-PRODUCER-OUTPUT-ROOT-001.md` (does **not** cover these) |

---

## 1. Why the output-root contract does not apply

`named_output_root/1` requires a root that an **owner** grants to an **enumerated** producer, that
the producer **does not name for itself**, and that it writes **without reading back across
invocations**. Runtime self-owned state fails all three:

| Requirement | Runtime state | Applies? |
|---|---|---|
| Root granted by an owner | The module defines its own constant (`ROOT / "registry"`) | ❌ |
| Caller names the container | No caller is involved | ❌ |
| Producer does not read back | Most modules read the state they wrote on the next run | ❌ |
| Producer holds no cross-invocation authority | It reconciles prior state | ❌ |

Applying `named_output_root` here would grant write authority to any module that writes down a
constant — the specific thing the instruction forbids: *"Do not turn a repository-relative path into
automatic authorization."*

`declared_output_target` does not apply either: the modules' writes are not caller-placed.

## 2. What exists today

| Mechanism | Location | Covers runtime state? |
|---|---|---|
| Scope lease | `runtime/scope_lease.py` | No — bounds a *task*, not a module's durable home |
| Effect intent | `runtime/effect_intent.py` | No — admits an *operation*, not a standing owner |
| Resource lifecycle | `runtime/resource_lifecycle.py` | No — reclaims *allocated* resources |
| Recoverable reclamation | `policies/operational-evidence-retention.json` | No — evidence only |
| Guarded registry projection | `runtime/guarded_registry_projection.py` | Partial — registry *artifacts*, not arbitrary state |

**No contract establishes who owns a module's durable directory.** That is the gap, and it is a
design question, not a labelling one.

## 3. What an owner contribution must specify

For each module that owns durable state, a record answering:

1. **State owner** — the module *is* the owner, or another component is.
2. **Write authority** — under which admission the module may write, and to what paths.
3. **Lease** — how concurrent processes are excluded; today mostly filesystem illusion.
4. **Lifecycle** — created when, migrated how, destroyed under what authority.
5. **Retention** — how long the state must survive, and who decides.
6. **Reclamation** — who may delete, and under which policy (never this contract).
7. **Recovery** — what happens on a partial prior write.

A record failing any of these resolves nothing.

## 4. Deliberately not decided

* No exemption is created for "internal writes".
* No module is classified.
* No lease mechanism is invented.
* `runtime/` and `scripts/` state are treated as the same problem, not privileged differently.

## 5. Open questions for the owner

1. Is durable runtime state **leased per process** or **owned by one reconciling authority**?
2. Does admitting a module's write authority require an admission per run or a standing grant?
3. Should a module's durable root be a **registry entry** (auditable) or a **code constant**
   (invisible)?
4. Which modules are exempt because their state is derived and regenerable?

None is answered here.
