# Rev 1.xx Day 1 — resume handoff (2026-10-29)

Supersedes the "Final user stop" section of `REV1XX_DAY1_HANDOFF.md`. That document remains authoritative for how the successor campaign, source custody, link retention and controller/capture repairs were established. This one records what the **resume session** did and where to pick up.

Nothing is committed, staged or pushed. The working tree remains intentionally dirty, including every change described below.

## Session

- Session `project-day1-gateway-timeout-and-pending-gates`, gap `PX-OS-1067`.
- Checkpoint `gap-event:PX-OPERATIONAL-GAPS-20260816:000000036300`; admission `...36301`.
- Read / write / execute guards each passed separately for `%USERPROFILE%/Documents/bootstrap_project/Pacify-X` before any effect.
- No network, install, service, destructive, projection-refresh, package-install or certification effect occurred.
- **The session is still open.** Close it with `close-work-session` (outcome `cancelled` or `completed`) before leaving, or the next model inherits a live admission.

Git: branch `main`, HEAD `d8e483847d3553d783480c632ff0844647ff9c29`, still two commits ahead of `origin/main` at `36e1dd30`. Nothing staged.

## Complete — the gateway timeout is diagnosed and fixed

The previous handoff recorded `agent-gateway-integration` as **FAILED/TIMED OUT, 180.375 s, native exit 1, root cause unproved**. It is now proven and repaired.

**Root cause.** `extension/tests/mcp-client-protocol-audit.test.js` (committed at `f7e8fd94`, unchanged since) drove the AbortSignal test with a bare execution context `{execution_id:'invocation'}`. The invoker rejects that *before* calling the bridge (`execution-context-deadline-expired`, from `Date.parse(undefined)` in `pxProviderInvoker.js`). The rejection is unobserved because the test first `await`s the `entered` promise that only the never-invoked bridge can resolve. The test therefore hung forever and Node's `--test` never terminated. The prior 62-test "pass" came from a hand-picked subset that excluded this file.

**Repair (causal, minimal).**
- `extension/tests/mcp-client-protocol-audit.test.js`
  - builds a real context with the repository owner `createExecutionContext(...)` instead of a hand-written object;
  - the controlled bridge honours the documented native contract and settles as `PX_MODEL_CLIENT_CANCELLED` on cancellation instead of hanging;
  - a 1 s guard rejects with `controlled bridge cancellation was not propagated`, so this can never hang silently again;
  - assertions are unchanged in intent: result is `PX_MODEL_CLIENT_CANCELLED`, `token.isCancellationRequested === true`, `controller.signal.aborted === true`.
- `extension/src/mcpModelFabricBridge.js`
  - documents the token contract (absent / native token / AbortSignal) in a comment;
  - a throwing `onCancellationRequested` hook now settles the operation instead of propagating an exception out of the executor and leaving the caller's promise pending forever.
  - No routing, authority, receipt, sandbox or cancellation semantics were widened.

**Evidence.**
| Run | Result | Receipt |
|---|---|---|
| Red: section file before repair | timed out, reproduced at member level | `resume10-project-day1-agent-gateway-integration-current.json/.log` (previous session) |
| `mcp-client-protocol-audit` owned member run | 7/7 pass, wait-free | `resume10-day1-resume-mcp-client-protocol-audit.json/.log` |
| `mcp-model-fabric-bridge` | 4/4 pass | `resume10-day1-resume-mcp-model-fabric-bridge.json/.log` |
| `mcp-model-fabric-stream` | 5/5 pass | `resume10-day1-resume-mcp-model-fabric-stream.json/.log` |
| `px-language-model-provider` | 5/5 pass | `resume10-day1-resume-px-language-model-provider.json/.log` |
| **Governed `agent-gateway-integration`** | **passed, 52/52, 1.25 s, execution_valid=true, exit 0** | `resume10-day1-resume-agent-gateway-integration.json/.log`, receipt sha `34d9b6cb…876c9` |

Every focused run has `tree_closed: true` and `resource_inactive: true`.

## Complete — `agent-tool-authority`

Governed section passed: **67/67, 2.047 s, execution_valid=true, exit 0**, receipt sha `e192090b…f0e1`. Evidence `resume10-day1-resume-agent-tool-authority.json/.log`. This section had been pending since the source edits of the previous session; it is now current.

## Complete with a real failure — `testing-governance`

This is **not** a pass. The section ran natively and fail-closed:

- execution_valid **false**, passed false, exit 1, 352 s, 6 chunks, receipt sha `a7a24c94…8377`.
- Evidence: `resume10-day1-resume-testing-governance.json/.log` (159 KB, full chunk output retained).
- Chunks 0 and 1 failed; chunks 2–5 passed.

**Chunk 0 — `10 failed, 185 passed`** (8 members incl. `tests/test_cli_commands.py`, `tests/test_test_profiles.py`, `tests/test_test_runner_controls.py`):
| Test | Observed |
|---|---|
| `test_cli_commands.py::test_startup_classification_and_working_set_commands_are_bounded` | `startup --project <tmp>` returns 1 |
| `test_cli_commands.py::test_contract_corpus_is_exposed_as_an_auditable_boundary` | `contracts status` returns 1 |
| 4 × CLI profile/projection lock tests | `FileLockTimeout` message is `"locked by another thread in this process"`, assertion expects `"another process"` |
| `test_test_profiles.py` ×3, `test_test_runner_controls.py` ×1 | receipt-driven section/group status assumptions |

**Chunk 1 — `7 failed, 183 passed, 1 skipped`**: `test_repository_scope`, `test_release_artifacts` ×3, `test_effect_surface`, `test_clean_source_export` ×2. One observed cause is a `WinError 3` on a pytest temp `linked` path during source-archive audit.

**Chunk 0 cause identified (not yet repaired).** The `startup` failure is not environmental. Running `python -m runtime.cli startup --project <tmp>` in this tree fails with:

```
ValueError: invalid world state: detail locators must be canonical metadata paths
```

raised at `runtime/world_state.py:386` via `bounded_startup → load_world_state_for_startup → validate_world_state` because the persisted `registry/px_world_state.json` stores the **old** release locator `.agentic_engineering_os_px/processing-order/release-identity.json`, while `_detail_paths()` now derives a per-campaign path `.agentic_engineering_os_px/processing-order/current-campaigns/2a6b46d8…/release-identity.json` from `release_state_relative(root)`. Against the repo itself, `build_world_state` + `validate_world_state(..., root=root)` is **VALID**, so the builder is correct and the projection is simply stale. That is a generated projection.

This is exactly the kind of divergence the repair campaign forbids fixing speculatively: `AGENTS.md` permits only diagnosis, repairs, focused causal tests, changed-section gates and disposable operational reproductions while intake is open. It also has a plausible link to the uncommitted `runtime/verification_inputs.py` / `tests/test_verification_inputs.py` work and to the `release_campaign` owner — **that has not been proven**.

The lock-message and chunk-1 failures were **not** diagnosed. They may be source regressions, stale fixture contracts, or environment (Windows temp/junction) effects; the handoff rule is not to relabel any of them as environmental without proof.

## Failed evidence that must not be misread

`docs/repair/evidence/day1-resume-verification-inputs-parser-misuse.{json,log}` records an owned-helper misinvocation: `.tmp/resume10/run_project_gate.py` was called with `--node` but a `tests/…py` argument, so the helper handed the Python module to `node` and exited 1. It is retained as a failed invocation. It is **not** a testing-governance result, not a test-file result, and proves nothing about `tests/test_verification_inputs.py`. The temporary run-id-keyed copies of that log/json were removed only after this artifact was written.

## What is left

1. **`testing-governance` is not current.** 17 failing tests across two chunks remain. Decide per test whether it is (a) stale generated projection, (b) stale fixture contract, or (c) a real source regression; repair only the proven cause; rerun the whole section through the governed helper. Do not shrink the section, remove members or widen timeouts.
2. **The `px_world_state.json` divergence needs an owner decision.** Under the registered order, refreshing a generated projection is a *revision/generated-projection reconciliation* step, which is blocked while intake is open and the unresolved denominator is 112. Obtain the explicit user authorization the order requires, or record the failure as a known blocker. Do not hand-edit the projection to make the gate green.
3. **Remaining controller/mesh custody review** from the previous handoff is untouched: mesh refresh/currentness, restart/recovery fences, bounded cancellation. The 62-test repair is not acceptance of inherited mesh behaviour.
4. **105-card review, production model-group commissioning, independent host recovery verification, provider settlement, historical missing evidence** — all still open. Reviewed closures remain **0/105**, unresolved **112**.
5. **Commit, when authorized.** If committing: inspect diffs and rename mappings, stage intended files only, `git diff --cached --check`, verify mapped evidence blobs against raw-byte SHA256, and never stage signing keys, `.tmp/`, mutable `.agentic_engineering_os_px/` state or other host resources.
6. **Close this work session** in the ledger before ending.

## Commands that worked

```powershell
$py = ".venv-repair\Scripts\python.exe"   # Python 3.11.9 dev env, not the pinned release env

# focused member
& $py .tmp/resume10/run_project_gate.py <unique-name> --node --test extension/tests/<file>

# governed section (strictly sequential; no source edits while running)
& $py .tmp/resume10/run_governed_section.py <unique-name> -m runtime.cli test-section run <section>
```

`testing-governance` runs ~6 minutes. Launch it with `Start-Process -RedirectStandardOutput <file> -WindowStyle Hidden` and poll the evidence file; a foreground call is killed by the 120 s terminal limit, which looks like a hang but is the tool, not the gate. Do not run a second native section while one is live.

## Stop state

No owned test is running. All final runners show `tree_closed: true` and `resource_inactive: true`. No commit, stage, push, projection refresh, package, install or certification was performed in this session.
