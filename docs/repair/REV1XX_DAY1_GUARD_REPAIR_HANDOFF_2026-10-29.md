# Rev1.xx Day1 — publication custody guard repair, 2026-10-29

Supersedes the work-state portion of `REV1XX_DAY1_PROVENANCE_RECONCILE_HANDOFF_2026-10-29.md` and the blocked-publication note. Repair checkpoint, not release acceptance.

## Campaign and authority

Signed Day1 successor active. Project `prj_pacify_x_rev1xx_day1_20261029`, phase repair, intake open, unresolved 112, reviewed closures 0/105. Gap `PX-OS-1067`.

Sessions closed this turn: `day1-v2-compat-publish-20261029` (`...36339`, superseded — blocked publication), `day1-guard-repair-20261029` (`...36342`, completed). Checkpoints `...36340` (defect + correction recorded) and `...36343`; closure `...36344`. **Fresh admission required for further work.**

Git: HEAD `a4bddfde`, nothing staged, nothing pushed, no reset or merge.

## Root cause

`runtime/guarded_registry_projection.py:_admit_projection_write` required three **repository-relative literals** (`registry`, `.agentic_engineering_os_px/runtime-core`, `.agentic_engineering_os_px/resource-lifecycle`) and compared them with string-prefix logic against admission scopes, which the ledger normalises to **absolute** paths. No absolute path can equal or start with `"registry"`, so any admission that also declared the repository root made publication impossible. Two attempts, zero writes.

## Correction (minimal, security-preserving)

Confined to `_admit_projection_write` plus a private helper `_canonical_scopes`:

- absolute **and** repository-relative scope entries resolve against the canonical root (`Path.resolve`, links followed);
- a resolved entry outside the repository is refused — covering `..` traversal and symlink escapes;
- containment is component-aware (`Path.is_relative_to` on resolved paths), so `registry-evil` never satisfies `registry`;
- all three custody targets remain individually mandatory;
- **selection is exact-or-narrower**: an admitted path may equal a target or lie beneath it; an ancestor — including the repository root — never authorises a narrower target (requirement 7);
- empty or NUL entries refused;
- `guard_work_admission` is still called with the exact stored scope **before** any containment test. No admission, lease, effect-intent, custody or publication control was removed, reordered or relaxed.

## Security regression evidence

`tests/test_publication_custody_guard.py` — **16 passed, 1 skipped**. Calls the real `_admit_projection_write` with genuine ledger events; the guard is never monkeypatched.

Covers: valid absolute declarations · valid relative declarations · mixed entries · each of the three paths individually required · root alone rejected (absolute and relative) · absent/empty/unknown admission · admission without write scope · evidence-only matching · sibling prefix `registry-evil` · traversal · scope outside repository · empty entry.

**Distinguishing negative control:** restoring the pre-repair guard body makes **4 fail, 13 pass** — including *valid absolute custody declarations*, the exact production case. The suite detects the defect rather than passing against any implementation. The repaired guard was restored immediately.

**Skipped:** `test_symlink_escape_is_refused` — creating a directory symlink needs elevation on Windows. Unverified on this host; must run where permitted.

## Regression suite

**86 passed, 458 subtests, 6 failed.**

- 2 are the authored-vs-published assertions, which clear on publication.
- **4 are pre-existing and unrelated**: `test_mutating_producer_registry_hardening.py::test_reviewed_publication_delegation_requires_exact_caller_and_owner`. Verified by restoring the pre-repair guard and rerunning — still 4 failed, 16 passed. That test monkeypatches the publisher and asserts a producer-registry classification that is `None` in this tree; it never exercises the custody guard.

## Publication status: NOT PUBLISHED

`registry/contract_ownership.json` is still the 197-record image. The guard is now correct, but the *guard-repair* admission deliberately did not carry the custody write scope, so publication needs its own admission. I did not fold a publication into a source-repair session.

## Next actions

1. **Mint a publication admission** with write scope: repository root + `registry` + `.agentic_engineering_os_px/runtime-core` + `.agentic_engineering_os_px/resource-lifecycle` (+ external temp root). All three custody paths are now individually required.
2. **Publish once:** `.venv-repair/Scripts/python.exe scripts/build_contract_ownership_registry.py --admission-event-id <id>`.
3. **Read back** and verify 214 records, unique schema identities, owner/producer/consumer/enforcement provenance, and agreement with the authored image sha256 `ff53ca87…b46e`.
4. **Rerun** the focused set; the two authored-vs-published tests must then pass.
5. Decide separately on the 4 pre-existing producer-registry failures — out of scope here.
6. Run `test_symlink_escape_is_refused` on a host permitting symlinks.

## State

No owned process running. No section reconciliation, profile, packaging, installation or certification. Files changed this turn: `runtime/guarded_registry_projection.py`, `tests/test_publication_custody_guard.py` (new), plus evidence.

Canonical PX-OS-1067 next action is unchanged:

> Run the single revision/generated-projection reconciliation, make every governed section current, then execute exactly one full profile, validation, package, install, installed-system operational test, and certification in registered order.
