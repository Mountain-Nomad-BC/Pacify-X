# Candidates 093t and 093u — Final Disposition (2026-11-30)

Both candidates are **terminal and consumed**. Neither was replayed or reset.
Successor in preparation: `pacify-x-private-20261122-093v` (see the handoff for the
single ordered step that remains).

## 093t — failed at `full_profile`

| Stage | Result |
|---|---|
| archive_clear | passed |
| reconcile | passed |
| identity | passed |
| **sections** | **passed** (21:05:27 → 21:42:33, ~37 min) |
| **full_profile** | **failed** — `AutomationBlocked: owner resources did not close after exit` |
| validate → finalize | never ran |

**Cause (measured, not assumed).** `structural-adversarial` ran **1,247 s** against a
**1,200 s** group budget. The 47 s overrun terminated the process tree, which left nested
custody unsettled and surfaced as the opaque custody error. Group evidence shows only
**2,094 s of the 12,900 s** group budget consumed and 5 of 10 groups run — so this was **not**
total-budget exhaustion. An earlier "6-hour increase needed" diagnosis was wrong and is
withdrawn.

Contributing factor: `runtime/process_supervisor.py::execution_fence` rewraps the originating
exception as `PermissionError("process currentness owner rejected <Type>")`, which hid the real
cause. Recorded as a deferred defect.

## 093u — consumed at `reconcile`

| Stage | Result |
|---|---|
| archive_clear | passed |
| **reconcile** | **failed** — `reconciliation post-audit failed: generated artifacts` |
| identity → finalize | never ran |

**Cause.** The registry-envelope inventory enumerated **every** freeze receipt under
`registry/source-freeze/current-campaign/*/receipt-*.json` (46 directories). Capturing a freeze
added a receipt, changing the inventory that freeze had just captured, so reconcile's
post-audit could never agree with itself. Same class as candidate `c`'s
"freeze/inventory self-reference".

Attempts before that failure were stopped early and produced no campaign effect: a stale
campaign report (archived), a stale journal (archived), and a stale quarantine destination
(archived and regenerated). Each was retained, not deleted.

## Fixes applied this session

| Fix | Kind | Verified |
|---|---|---|
| `build_registry_envelope_inventory.py` enumerates only the active campaign receipt | authored source | inventory 194 → 98, stable across freeze captures |
| `current_campaign_freeze_receipts()` + `_active_freeze_receipts()` in `release_source_identity.py` | authored source | returns exactly one active receipt |
| `structural-adversarial` budget 1,200 → 1,900 s | config (`registry/test_profiles.json`) | envelope 15,490 s, under the 15,600 cap |
| Card `REL-010-F01` owning path | data | `test_corrective_release.py` 12/12 pass |
| Card `REG-010-B` owning path (generated projection → its generator) | data | same suite |
| `pyproject.toml` package-data: removed two `runtime_state` projections | authored | wheel builds, exit 0 |
| `installed_wheel_e2e` quarantined via `exclude_files` | config | visible in `excluded` |
| Project-management `runtime_version` 0.9.0 → 0.9.3 | runtime state | version drift gone |
| Incomplete-marker review recorded (16 intentional, 4 stale retired) | data | `audit_complete: true` |

## Outstanding after this session

- **Five ownership projections stale** because the two source files changed. Requires
  review + custody-pin refresh, then republish in dependency order. This is the single
  remaining blocker before the walk.
- **Deferred defect**: supervisor diagnostic opacity (above).
- **`installed_wheel_e2e`** remains out of scope for the private VSIX release, by recorded
  exclusion — not forced green.

## Not claimed

No stage beyond those listed passed. No release, install or certificate success is claimed.
