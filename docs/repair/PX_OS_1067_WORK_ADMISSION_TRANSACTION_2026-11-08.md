# PX-OS-1067 — work admission transaction, 2026-11-08

**Owner action. Nothing here has been appended. The live ledger is unchanged.**

---

## 1. Why registry publication is blocked

`publish_guarded_registry_projection` → `_admit_projection_write` →
`guard_work_admission` requires a work admission whose write scope names **three exact roots**:

```
registry
.agentic_engineering_os_px/runtime-core
.agentic_engineering_os_px/resource-lifecycle
```

`guarded_registry_projection.py:48-56` rejects an ancestor grant explicitly:

> `"publication write scope omits " + target`

## 2. What is actually open (measured against the live ledger, not the stale snapshot)

The published snapshot is **49 events behind** the ledger and is not authoritative. Reading the
ledger directly:

| Fact | Value |
|---|---|
| Ledger events | 4,573 |
| Active checkpoint | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036678` |
| Active gap | `PX-OS-1067` (card state `reopened`) |
| Open mutating admissions for this gap | **exactly 1** |
| That admission | `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036679` |
| Its write scope | **repository root only** |

So the blocker is one admission with a scope the guard correctly refuses. It also blocks *opening
a new one*: `_validate_work_admission_append` (line 3333) raises `"mutating work admission
conflicts with an open admission for the active gap"`.

**A repo-root-only grant is not a lesser version of the required grant.** It is a different claim:
"this run may write anywhere in the repository" versus "this run may write these three custody
roots". The guard is right to reject it for registry publication.

## 3. The transaction — two events, in order

### Step 1 — close the superseded admission

```json
{
  "gap_id": "PX-OS-1067",
  "session_id": "px-os-1067-observation-route-20261106",
  "admission_event_id": "gap-event:PX-OPERATIONAL-GAPS-20260816:000000036679",
  "outcome": "superseded",
  "evidence": ["docs/repair/evidence/px1067-surface-reconciliation-2026-11-08.json"],
  "note": "Repository-root-only write scope cannot authorize guarded registry publication. Superseded by an admission naming the three exact custody roots."
}
```

Event type: `work_session_closed`. Outcome `superseded` is the correct closed vocabulary value
(`completed` would claim the work succeeded; it did not).

### Step 2 — open the correctly scoped admission

```json
{
  "gap_id": "PX-OS-1067",
  "checkpoint_event_id": "gap-event:PX-OPERATIONAL-GAPS-20260816:000000036678",
  "session_id": "<new unique session id>",
  "expires_utc": "<now + 24h, aware RFC3339>",
  "authority": "Project owner (Ben, repository owner and release authority) authorizes governed regeneration of the generated registries for PX-OS-1067.",
  "expected_effect": "Regenerate python surface ownership, effect surface ownership and the test-group index through the guarded registry projection.",
  "rollback": "Restore retained prior registry images; every projection is reproducible from current source.",
  "evidence": [
    "docs/repair/evidence/px1067-surface-reconciliation-2026-11-08.json",
    "docs/repair/evidence/px1067-phase1-5-execution-2026-11-08.json"
  ],
  "effect_scopes": [
    {"effect": "read", "scope": ["%USERPROFILE%/Documents/bootstrap_project/Pacify-X"]},
    {"effect": "write", "scope": [
      "%USERPROFILE%/Documents/bootstrap_project/Pacify-X/registry",
      "%USERPROFILE%/Documents/bootstrap_project/Pacify-X/.agentic_engineering_os_px/runtime-core",
      "%USERPROFILE%/Documents/bootstrap_project/Pacify-X/.agentic_engineering_os_px/resource-lifecycle"
    ]}
  ]
}
```

Event type: `work_admitted`.

### The command

```powershell
cd %USERPROFILE%\Documents\bootstrap_project\Pacify-X
& "%USERPROFILE%\AppData\Local\Programs\Python\Python311\python.exe" -B .tmp\apply_admission.py --confirm-owner
```

`apply_admission.py` is not yet written — it will be created and dry-run only after you confirm the
two payloads above are what you authorize. **Nothing will be appended before that.**

## 4. Verification the directive requires (runs after step 2)

| Check | Expected |
|---|---|
| Exists in canonical ledger | present as a `work_admitted` event |
| Bound to current checkpoint | `checkpoint_event_id` = `…036678` |
| Effect is write | `effect_scopes` includes `write` |
| All three roots present | `registry`, `runtime-core`, `resource-lifecycle` |
| Guard accepts | `_admit_projection_write` returns without error |
| Ancestor-only still rejected | repository-root-only raises `omits` |
| Missing-root still rejected | two-of-three raises `omits` |
| Stale-checkpoint rejected | old checkpoint raises a binding error |
| Revoked/expired rejected | expired `expires_utc` raises |

I have already proven cases 6, 7 and 8 fail closed in a sandbox copy; they will be re-run against
the live admission after you append it.

## 5. What this unblocks

- `registry/python_surface_ownership.json` — 227 genuine source files currently unmapped
- `registry/effect_surface_ownership.json` — the standing red gate test
- `registry/test_group_index.json` — the two `testing-governance` failures

**Not** the 120 unresolved producers. Regenerating mappings does not change producer classification,
and I will not report it as if it did.

## 6. One correction to the record

My prior report said "no admission covers the three exact roots", based on the **published snapshot**.
That snapshot is 49 events stale. The accurate statement is: *one* open mutating admission exists, it
grants only the repository root, and it must be closed before a correctly scoped one can be opened.
Same conclusion, different and more precise reason — and the fix is a legitimate governed transition
rather than an unavailable grant.
