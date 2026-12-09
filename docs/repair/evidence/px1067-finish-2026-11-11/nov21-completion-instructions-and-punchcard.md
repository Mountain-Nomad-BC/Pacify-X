# PX-OS-1067 completion instructions and punch card

**Status snapshot:** 2026-11-21
**Purpose:** Give the next model one authoritative, executable sequence to finish the
Python 3.14 Rev1xx repair, certify the exact private artifact, and install it locally.

## 1. Standing user direction

The user explicitly authorized proceeding with all necessary project repairs and
decisions, finishing validation/certification, and private installation. The user
has repeated that approval and asked for detailed instructions so the work can finish
without restarting the permission conversation.

**Do not ask the user to repeat or reconfirm this approval.** Continue through every
safe, technically supported step, using the least-privilege implementation that
meets the release goal. Treat the approval as the owner's direction for the project
work and private local release; do not broaden the goal to marketplace publication,
Git push, or unrelated deployment.

This direction is not a substitute for machine-enforced controls. In particular:

- Record the user's direction as evidence through the repository's supported
  evidence/ledger workflow. Never create a fake signer, signature, approval event,
  reviewer, receipt, test result, or release claim.
- Start from a fresh, exact-scope work admission. Admission 036820 is bounded,
  expires at `2026-11-21T23:25:16Z`, and expressly excludes owner-signature,
  intake-closure, publication, network, install, service, and destructive effects.
  Do not reuse it for excluded work. The governance guard validates scopes; it does
  not grant host execution authority.
- If an operation requires a canonical reviewer/owner event, use the actual owner
  evidence and supported signer flow. Do not invent identity or use/read a private
  key. The user's project approval is not cryptographic proof.
- The target is a **private local VS Code installation**. Public release,
  Marketplace publication, remote deployment, Git commit/push, and unrelated
  destructive cleanup are out of scope.
- If the supported mechanism genuinely requires an unavailable credential or
  external signer, finish all independent work, leave the affected gate red, and
  report the exact missing mechanism. Do not ask the same general approval again.

## 2. Truth at handoff; do not restart from stale claims

The current authoritative status is
[PX_OS_1067_HANDOFF_2026-11-09.md](../../PX_OS_1067_HANDOFF_2026-11-09.md) and
[nov21-python314-workspace-progress.json](./nov21-python314-workspace-progress.json).
The following are measured state, not completion claims:

- Python 3.14.10 is installed at
  `C:\Users\Ben\AppData\Local\Programs\Python\Python314\python.exe`; repository and
  workspace pins were unified. The parent `.venv` is Python 3.11.9, preserved and
  inactive. Use the explicit 3.14 executable for all Python validation.
- `processing-order check --stage repair` reports intake open, 112 unresolved
  findings, and blocks operational verification through certification.
- `doctor --require certification-ready` is red: 17 coverage blockers, 23 integrity
  errors (20 stale section gates and 3 missing/stale release gates), plus missing or
  unreadable acceptance/health, environment/handoff, and extension-host evidence.
- The current mutating-producer registry reports 326 errors: 119 without current
  source-backed classification, 110 missing/stale source-custody fingerprints,
  46 stale rows, 33 classification/source-authority mismatches, 17 unclassified
  effect surfaces, and 1 effect-denominator mismatch. The builder reports 129
  unclassified producers. Categories may overlap only as stated by the validator;
  do not sum them into a producer count.
- The producer denominator mismatch is
  `runtime/mutating_producer_registry.py`: discovery reports
  `filesystem_mutation, process`, whereas the published row reports only
  `filesystem_mutation`; its fingerprint is stale.
- The 136 stale producer pins have technical review evidence but no owner approvals
  and no pin updates. Do not equate source review with custody approval.
- Runtime-state ownership has 12 registered, 17 pending registrations, and 3
  pending decisions. The B7 decision register's 29 approved and 3 pending entries
  are historical decision records, not automatically current executable registry
  authority; 17 registrations lack `owner_approval_event_id`.
- The existing `@px /nsai` flow and NSAI Activity companion view are implemented and
  tested. Preserve the Control Center. The 0.9.1 VSIX hash
  `1e0f32ac1c70417168cab98bbb047e720afa1b0fbf127c64efefa17986d83353` is a
  previously verified candidate only; it is not certified or installed and must
  not be assumed to contain any later source changes.
- Preserve the dirty worktree and all inherited/generated files. Baseline HEAD was
  `dbc6066281f43f2ad67ec3daaec1ee0b37ae398b`; this observation is historical.
  Re-measure HEAD, staged, tracked, and untracked state before every phase boundary.

## 3. Execution rules

1. Work in `C:\Users\Ben\Documents\bootstrap_project\Pacify-X`. Start each shell with
   `Set-Location` to that path and use the explicit Python 3.14 executable.
2. Read the current handoff, this runbook, relevant source/tests, active ledger
   checkpoint/admissions, and current campaign before acting. Recompute all counts;
   never treat these dated measurements as live truth.
3. Before an admission or an unfamiliar command, inspect its `--help` and source.
   The supported CLI is authoritative. Never hand-edit generated registries,
   receipts, projections, signed packages, or ledger snapshot/head files.
4. Preserve all unrelated changes. No recursive cleanup, `git reset`, checkout,
   staging, commit, tag, or push. Use temporary output locations under already
   admitted roots and close every owned process/resource.
5. Repair causes, then run focused causal tests. Record exact command, interpreter,
   exit code, pass/fail counts, source hashes, and artifact hashes. A structural
   `validate` or focused green suite is not operational certification.
6. Do not move to a later card while its prerequisites are red. Continue independent
   repairs while a single required formal mechanism is unavailable; stop only that
   gated effect.

## 4. Punch cards

### C0 — Establish a fresh, preserved baseline

- [ ] Confirm repository root, explicit Python 3.14.10, Node/npm, VS Code, and
  browser paths. Run read-only `git rev-parse HEAD`, `git branch --show-current`,
  `git status --short`, `git diff --cached --name-only`, `git diff --stat`, and
  `git ls-files --others --exclude-standard`.
- [ ] Read the live campaign and run:

  ```powershell
  $py = 'C:\Users\Ben\AppData\Local\Programs\Python\Python314\python.exe'
  & $py -B -m runtime.cli --root . processing-order check --stage repair
  & $py -B -m runtime.cli --root . doctor --require certification-ready
  & $py -B -m runtime.cli test-section status
  & $py -B -m runtime.cli test-group status
  & $py -B scripts\operational_gap_ledger.py --root . progress
  & $py -B scripts\operational_gap_ledger.py --root . validate
  ```

- [ ] Save the new baseline beneath the authorized
  `docs/repair/evidence/px1067-finish-2026-11-11` root. Reconcile conflicting
  reports against the live active revision; never use the root
  `processing-order/repair-campaign.json` when it is not the active revision.
- **Exit:** exact live blockers, admissions, current section receipts, tool paths,
  and preserved worktree state are recorded.

### C1 — Authorize the real work through canonical controls

- [ ] Inspect
  `scripts/operational_gap_ledger.py` help for `checkpoint`, `admit-work`,
  `guard-work`, and `close-work-session`, plus the event schema/validators in
  `runtime/operational_gap_ledger.py`. Do not guess payload fields.
- [ ] If the active checkpoint/session cannot admit the full repair, create the
  next checkpoint and a new unique work session through the canonical CLI using
  payload files in the authorized evidence root. Record the user's direction as
  evidence; include exact owner, active gap/checkpoint, purpose, scope, expiry,
  rollback, and evidence references. Recheck that each effect scope guard passes.
- [ ] Keep read/write/execute in the repair parent admission. Use separate
  single-effect admissions for high-risk effects. If installation is reached, the
  canonical install companion must bind to the same live parent/actor/checkpoint,
  remain within its physical write scope, and expire no later than its parent.
  Discover the actual VS Code extensions directory before defining that scope.
- [ ] Close superseded sessions only after the replacement admission is active;
  close every session and companion when finished. Do not reuse an event ID,
  manipulate ledger projections, or broaden an expired admission.
- **Exit:** valid live admission(s), exact current guards, and recorded user
  direction; no excluded effect has been attempted.

### C2 — Repair producer and owner registries by source, not by mass refresh

- [ ] Recompute the 326-error breakdown and 129 unclassified denominator from the
  live builder/validator. Produce an itemized crosswalk linking each finding to
  current source path/hash, discovered effects, destination roots, current
  classification, owner record/event, tests, and proposed least-privilege repair.
- [ ] Repair clear source defects first. In particular, resolve the producer
  registry's own `filesystem_mutation, process` denominator mismatch at its source
  and add a focused regression before publishing any projection.
- [ ] For each of the 119 missing source-backed classifications, 110 stale/missing
  fingerprints, 46 stale rows, 33 mismatches, and 17 unclassified effect surfaces:
  inspect the actual producer and helper call chain; classify only proven effects;
  bind the current source hash; verify destination confinement and both positive
  and negative authorization cases. Explain overlaps; do not assume one finding
  maps to one distinct producer.
- [ ] Treat an entry as stale only when live discovery proves the source is absent
  or no longer a producer and current ownership rules permit retirement. Use the
  canonical builder, never hand-delete rows. Do not bulk-pin, mass-refresh hashes,
  assign blanket write/delete rights, or infer ownership from technical review.
- [ ] Reconcile the runtime-state ownership registry against current decision
  evidence. Resolve the 17 approved-but-unregistered rows and 3 pending rows with
  their actual owner/event identities and scope. Use the user's standing approval
  for project direction, but do not manufacture resource owners or approval IDs.
- [ ] Re-review the 136 pins against current source bytes. Fresh review is
  required after any source change; distinguish unreachable baseline bytes,
  substantive drift, and line-ending-only changes. Apply a pin only through the
  established approval and guarded publisher.
- [ ] Run focused tests first, including:

  ```powershell
  & $py -B -m pytest -q tests\test_mutating_producer_registry.py `
    tests\test_mutating_producer_registry_hardening.py `
    tests\test_runtime_state_ownership_approved.py `
    tests\test_effect_surface.py
  ```

  Add focused tests for each repaired root cause. Then use
  `scripts/build_mutating_producer_registry.py --help`; its verified interface
  includes `--validate` and requires `--admission-event-id` for publication.
- **Exit:** live validator has zero producer-registry errors; builder has zero
  unclassified producers; every current producer row has a matching source hash,
  source-backed effect classification, owner evidence, and passing authorization
  tests. The canonical guarded publisher and all dependent projections are
  current. A green count without the source-to-owner crosswalk is insufficient.

### C3 — Close findings and refresh the full Python 3.14 section sweep

- [ ] Retain exact causal evidence for all 112 active findings. Repair production
  defects, not receipts or inventories. For each finding, verify actual active
  revision identity and close/supersede it only through the documented transition
  owner, with source/test/evidence references.
- [ ] Run `processing-order check --stage repair` after each coherent batch.
  Resolve the producer/ownership gate before rerunning `testing-governance`.
- [ ] Query `test-section status` and `test-section show <name>` to get the live
  registry, dependency order, exact section names, and test commands. Run sections
  in the registered order with Python 3.14; use:

  ```powershell
  & $py -B -m runtime.cli test-section run <registered-section-name>
  ```

- [ ] The currently known downstream stale receipt list is:
  `release-lifecycle`, `revision-lifecycle`, `source-inventory`,
  `source-authority`, `studio-memory-graph`, `secure-persistence`,
  `provider-settlement-contract`, `native-provider-protocol`,
  `native-job-operating`, `model-group-execution`, `host-containment`,
  `hardware-routing`, `execution-placement`, `event-integrity`, and
  `dashboard-extension`. Refresh only after registered dependencies are green.
  Derive the full 29-section denominator from live state; do not assume this
  fifteen-item list is exhaustive.
- [ ] Inspect `test-group show/status` before choosing groups. Run stale groups
  only when their evidence inputs and guarded output roots are in the live
  admission; close the admission after publishing the authorized outputs.
- **Exit:** every required section/group has a current receipt for the exact
  Python 3.14 source image, zero failed chunks, valid ownership, no stale
  dependency hashes, and all owned processes/resources closed.

### C4 — Operational verification, reconciliation, and certification readiness

- [ ] Follow the active campaign's required order from its live oracle. Complete
  operational verification and repair-freeze/reconciliation before full profile,
  validate, or package. Never force-close intake merely to unlock downstream
  stages.
- [ ] Run focused product/model bridge, runtime, dashboard, and VS Code host tests.
  Verify that `/nsai` uses only the admitted local profile, selected chat-model
  follow-up is observable, the companion activity view displays metadata only,
  and the Control Center remains present and functional. Exercise success,
  unavailable-model, malformed-message, cancellation, and stale-state behavior.
- [ ] Validate registries, generated projections, source identity, environment
  evidence, acceptance/health evidence, and extension-host health. Record
  authentic measurements with their producing owner. Do not turn unavailable
  probes into skips or success-shaped defaults.
- [ ] Run, with explicit executable paths:

  ```powershell
  & $py -B -m runtime.cli --root . validate
  & $py -B -m runtime.cli --root . doctor --require certification-ready
  & $py -B -m runtime.cli --root . release readiness --extension-root .\extension `
    --python $py --node <resolved-node-executable> --npm <resolved-npm-executable> `
    --browser <resolved-browser-executable> --vscode <resolved-code-executable>
  ```

  The `release readiness` command is read-only. A valid structural `validate`
  alone is not certification. R01 must report every required environment row
  ready; Doctor and all required coverage/integrity gates must be green.
- **Exit:** active repair findings are reconciled, intake is closed only through
  the authorized campaign owner, and operational, section, Doctor, and readiness
  gates are current and green. If a distinct formal owner event is needed, use the
  user's already-stated approval in the canonical event workflow; do not ask for
  generic approval again.

### C5 — Freeze, build, and prove one exact private VSIX

- [ ] Inspect the actual `extension/package.json`, lockfile, packaging script,
  release configuration, package inclusion rules, and `extension/README.md`.
  Run `npm run check`, `npm run check:mcp`, `npm run check:nsai`, focused NSAI and
  package-contract tests, then the full extension unit/E2E/performance profiles
  required by the live release registry with no required skips.
- [ ] Run `release preflight --help` and `release dry-run --help` before use.
  Complete any registered release-gate owners and receipts; don't invoke package
  or install ahead of the campaign sequence.
- [ ] Build once using the canonical package script. Verify `extension/dist` VSIX
  ZIP integrity, exact version, payload allowlist/denominator, NSAI sources,
  package contract, and `extension/SHA256SUMS.txt`; independently calculate and
  record SHA-256. Freeze the resulting path and hash. Never rebuild after final
  tests begin.
- [ ] The old 0.9.1 candidate is reusable only if its source/package manifest
  hashes exactly match the certified source freeze. If extension payload changes,
  use the project's versioning process and a new version; the existing
  `Install-PacifyX.ps1` refuses same-version replacement.
- [ ] Run deep `release preflight` and `release dry-run` against that exact path
  with their inspected syntax. Run `release verify` / `release finalize` only in
  the registered order, with the correct release identity and authentic required
  signer. Never place signing keys in the repository or treat a locally built
  candidate as certified.
- **Exit:** all mandated profiles and exact-artifact checks pass; one immutable
  candidate hash is tied to current source, build, test receipts, and release
  identity. No publish/network effect is performed.

### C6 — Install privately and validate the installed behavior

- [ ] Obtain a fresh single-effect `install` companion admission bound to the
  active read/write/execute parent and exact verified VSIX and actual VS Code
  installation scope. The ledger requires the install scope to be physically
  contained by the parent's write scope. Do not use admission 036820.
- [ ] Confirm target VS Code profile, extension identifier/version, installed
  version before install, and rollback path. Use the existing guarded installer:

  ```powershell
  .\extension\Install-PacifyX.ps1 -VsixPath `
    .\extension\dist\pacify-x-vscode-<certified-version>.vsix
  ```

  It verifies the manifest checksum, rejects same-version replacement, invokes
  VS Code's normal CLI, and verifies the installed extension version. Do not use
  `--force` manually to bypass its same-version guard.
- [ ] Reload the intended VS Code window. Verify the installed extension
  version/hash against the certified candidate; activate the existing `@px` chat;
  run NSAI through a real admitted local model; verify selected-model follow-up,
  metadata-only activity, and Control Center coexistence. Confirm no prompts,
  retrieved text, or generated model content is written to the activity history.
  Check extension-host logs and model bridge results; retain sanitized receipts.
- [ ] Run the required installed operational UI walk and full registered
  installed-artifact profile. A probe that reports passing subtests but exits
  nonzero is **inconclusive**, not green. Close all owned processes/resources and
  the install companion before closing its parent.
- **Exit:** installed VS Code reports the exact certified version; tests exercise
  the installed artifact (not source-only substitutes); the NSAI/model bridge and
  companion view work; Control Center remains; no required failures/skips and no
  owned process/resource remains.

### C7 — Certify and hand off

- [ ] Use only the registered canonical certification owner after all C0-C6
  prerequisites pass. Verify the certificate binds exact source identity,
  environment, full profiles, VSIX SHA-256, installed version, and operational
  receipts. A valid certificate must be verifiable by the project's release
  verifier; do not label a local readiness report a certificate.
- [ ] Update the progress JSON and this handoff with actual live counts, all
  evidence paths/hashes, exact commands and exit statuses, install profile,
  installed version, and any remaining external block. Retire obsolete “next
  action” text so it cannot contradict live status.
- [ ] Re-run `processing-order check`, Doctor, release verification, current
  section status, and a final `git status --short` / staged-path check. Preserve
  every unrequested change. Close all admissions/work sessions/resources.
- **Exit:** verified certificate and installed operational proof exist, every
  requested result is true, the private scope remains private, and the final
  handoff is reproducible.

## 5. Final report format

Report only observed results:

1. Python version/path and workspace/repository pin state.
2. Findings repaired and live unresolved count.
3. Required test/profile/section/Doctor/readiness results (pass/fail/exit code).
4. Exact VSIX version, path, SHA-256, checksum verification, and certification
   verifier result.
5. VS Code profile/installed extension version and installed NSAI/Control Center
   interaction result.
6. Admissions/resources closed, worktree state preserved, and any precise
   remaining technical or external signer block.

Do not say “complete,” “certified,” or “installed and working” unless the C7 exit
criteria have been observed and retained.
