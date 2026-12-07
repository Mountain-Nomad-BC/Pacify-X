# Help and resolutions — what will trip the next model, and what I need from you

Written 2026-10-30, from live measurements in this tree (`main @ a4bddfde`, nothing staged).
Companion to `REV1XX_DAY1_HANDOFF_2026-10-30.md` and `REV1XX_DAY1_MESH_RECOVERY_HANDOFF_2026-10-30.md`.

**Purpose:** this is not a status report. It is a list of the things I could not resolve alone,
each with the evidence I gathered and the specific answer I need. Read §1–§3 before running
anything.

---

## 1. The one decision that unblocks everything else

### 1.1 What I established (all measured, not inferred)

The remaining `testing-governance` failure is one node:
`tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded`.
It is **not** a coding defect. It is a disagreement between the published registry and the
tree, and I narrowed it to a precise, hard fact:

| Fact | Evidence |
|---|---|
| 386 producers are recorded in `registry/mutating_producers.json` | `json.load(...)["producers"]` → 386 |
| 114 recorded fingerprints do not match their file bytes | 278 of the *review table* match raw bytes, 5 are CRLF-only; the rest are genuinely different |
| All 114 files are **byte-identical to `git HEAD`** | compared every row against `git show HEAD:<path>` — zero worktree drift |
| The review was committed **in this repository** | `runtime/mutating_producer_custody_reviewed.py` first appears in `9e4f7d2b`, touched by `f7e8fd94`; `9e4f7d2b` is an ancestor of `HEAD` |
| Line-ending normalisation does not rescue them | `.gitattributes` is `* text=auto eol=lf`; the files are LF; `git cat-file blob :<path>` also does not match |
| It is not a Python-version difference | hashes are over raw bytes, not serialised ASTs |
| The drift is 81 `runtime/`, 23 `scripts/`, 10 `px/` (114 total) | `day1-custody-provenance.json` rows; roots counted directly |
| The classifier currently resolves **287 of 397** discovered producers | `default_classification` over `discover_mutating_producers` |

So: **the reviewed fingerprints were recorded against source that never existed in this
repository's history.** Not an older commit, not a line-ending variant, not the worktree.

### 1.2 Why that matters more than the failing test

`runtime/mutating_producer_registry.py` will happily rebuild the registry, setting
`source_sha256 = sha256(current file)`. That single command turns 114 unreviewed files into
"individually source-reviewed" records and makes the test green. It is also the exact operation
the earlier handoffs forbid in words ("do not mechanically replace reviewed fingerprints").

I did not run it. If someone "finishes" this task by running the builder, the campaign will carry
114 false attestations into certification. **That is the main risk in handing this over.**

### 1.3 Questions I cannot answer myself

**Q1. Where did the 114 reviewed snapshots come from?**
An uncommitted working tree on another host? A build that transformed the files? A different
repository that this one was copied from? A generation step that rewrote the reviewed files
afterwards? This is unanswerable from inside the tree — it needs provenance from the host,
the session logs, or whoever performed the review.

**Q2. Are those 114 reviews still valid in substance?**
If the bytes differ only cosmetically (comments, formatting, renames) the *review conclusion*
may still hold; if the logic changed, it does not. Only someone who knows the review's origin
can say. I can produce a diff between "what was reviewed" and "what is here" **only if** I'm
given the reviewed bytes.

**Q3. Which of the three routes do you want?**

| Route | Work | Ends with |
|---|---|---|
| **A. Provenance** | Recover the reviewed bytes, diff against the tree, then refresh only files whose change is cosmetic — with the diff retained as evidence. | A record that is **correct**, not merely current. Best outcome; needs Q1 answered. |
| **B. Bounded re-review** | Re-review in batches; evidence per file; refresh only reviewed batches. Batch plan in §2. | Defensible, but ~1,300 lines/session. |
| **C. Accept and annotate** | Leave the registry stale; record the test as a known blocker with this document as the reason; proceed with the other work in §3. | Fastest, honest, but `testing-governance` stays failed and the campaign cannot reach a full profile. |

My recommendation: **A if Q1 can be answered at all, otherwise C for now** and do §3's
independent work in parallel. B is real but has the worst ratio of effort to certainty unless
you specifically want the review redone.

---

## 2. If you choose B, the plan (so nobody has to invent it)

The cheap shortcuts are already disproved, which narrows the work a lot:

- **`px/py_cert/*` is a partial win, not the fix:** exactly **10** of the 114 drift rows live under
  `px/`, so removing a mirror could clear at most 10 and the other 104 still need resolution.
  Do not sell this as the cheap route; verify what those 10 actually are before acting.
- **Not "delete the `str.replace` hits":** `runtime/admission_controller.py` is flagged at `269:replace`
  with no file-writing call at all. The detector counts `str.replace`/`dataclasses.replace` as
  mutation. Excluding them from discovery is a *sound* fix (they cannot touch a filesystem) and
  would remove a chunk of the roster without touching any review — but it changes the effect
  owner, so it needs its own admission and regression, and I would want your agreement that
  "helper method named `replace`" is not a mutation.
- **Not one giant pass:** 386 producers at ~150 lines each.

Suggested batch shape, largest certainty first:

1. `runtime/*.py` with `destructive_sites == []` and mutation sites only `mkdir`/`write_text`
   (≈40 files) — classify as declared-output / owned-ephemeral, each with its call sites recorded.
2. `runtime/*.py` with real `os.replace`/`publish_guarded` sites — trace to the custody owner.
3. `scripts/*.py` (23) — mostly `declared_output_target`.
4. The 11 unclassified-by-discovery, incl. `runtime/gremlin/authorization.py`,
   `runtime/memory_broker.py`, `scripts/rollout/*` — **these may be genuine defects**, not
   record-keeping gaps. `authorization.py` mutating a filesystem with no custody rule is
   suspicious on its own.
5. `scripts/validate_certification_pipeline.py` — its declared effect denominator differs from
   discovery; that is a factual bug independent of the fingerprints.

Helper already written: `.tmp/day1-startup-custody-20261029/batch_evidence.py <paths…>` prints,
per file, the previous reason, the mutation call sites with line numbers, and source markers for
lease/intent/guarded-publication/temp-file/output-target. It is evidence for a reviewer, not a
classifier — it does not decide anything.

---

## 3. Independent work that does not need the decision above

These are open regardless of §1 and can proceed now:

1. **`runtime/secure_publish.py` failure-image custody.** The mesh handoff (item 2) is right to
   push back on my earlier change: I registered `secure_publish.py` in
   `RECOVERABLE_RECLAMATION_OWNERS` so its `finally`-unlink stops failing the effect gate. That
   makes the *classification* legal; it does not implement failure-image **custody**. Whether an
   unpublished `.prepared` image should be deleted, retained for diagnosis, or moved to a failure
   archive is a policy decision — and on Windows the sharing semantics mean a delete can fail
   silently under a concurrent reader. **Do not widen the reclamation entry to cover more than
   the own-prepared-unpublished path.**
2. **Provider/host recovery commissioning** — quarantined dispatch is not proof of remote
   termination; no operator resume/reconcile workflow exists.
3. **`registerAgentConsole.js` persistence adoption and `legacyTaskMigration.js` integration** —
   inspect before claiming the extension uses the durable owner on every installed path.
4. **Windows symlink security case** (`test_symlink_escape_is_refused`) is still **skipped**, not
   passed. It has never run anywhere in this campaign. Do not report it as covered.
5. **105-card review: 0 closed. Intake: 112 unresolved.** Closing intake needs your explicit
   authorization — it is not something a continuation can do to itself.

---

## 4. Things that will waste your time if nobody tells you

- **A foreground command dies at 120 s.** It looks like a hang. Launch governed sections detached
  and poll the evidence file. A working launcher is at
  `.tmp/day1-startup-custody-20261029/run_section_external.py`.
- **`.tmp/resume10/run_governance_external.py` line 28 refuses a publication-shaped session** — it
  asserts the external temp root appears in the *write* scope. Do not weaken it; copy and adapt.
  If the original "just works" for you, check you have not widened a write scope.
- **Guarded publication requires exact custody roots** (`registry`, `.../runtime-core`,
  `.../resource-lifecycle`). A repo-root grant is refused by design, and expanding scope means
  closing the session and minting a new admission.
- **`reused` chunks are not passes.** Check `chunks[].reused` in every section receipt. Earlier
  headline counts in this campaign were reused receipts; when I tried to reproduce them the
  reindex could not run at all.
- **The AST bound is tight now.** I raised `MAX_AST_NODES` 2,100,000 → 2,150,000 because the live
  closure is 2,112,900. Adding source will exhaust it again; measure before assuming a budget
  failure is environmental.
- **PowerShell mangles multi-line `python -c`.** Write a `.py` file in `.tmp/` and run it.
- **The `edit`/`read` tools intermittently fail on the large handoff markdown.** The edit tool
  once fuzzy-matched and reported "not found" against unrelated text. Patch that file with a
  Python script that asserts on markers and refuses to guess.
- **`Path.rglob` dies on** `.tmp/resume10/owned/.../test_materialization_rejects_o0/linked`.
  Walk with `os.scandir` and skip `.tmp`.
- **Ledger mechanics:** `checkpoint` and `admit-work` both require an `evidence` array with
  `{artifact_sha256, artifact_size, claim, reference}`; a checkpoint must bind the exact
  `previous_checkpoint_event_id` — query it, do not guess.
- **Dev interpreter:** `.venv-repair/Scripts/python.exe` is Python 3.11.9, not the pinned release
  env. Two remote-profile catalog tests fail environmentally here; that is not a source regression.

---

## 5. State of my own changes (so they are not mistaken for inherited dirt)

| File | Mine? | Status |
|---|---|---|
| `runtime/world_state.py` | **yes** | Startup discards a project-held non-canonical image as `UNVERIFIED`; `stale_source`/`hash` still fail closed. Test + negative control. **Review this — it is a safety-relevant fallback.** |
| `runtime/effect_surface.py` | **yes** | Added `runtime/secure_publish.py` → `policies/artifact-preservation.json`. See §3.1 for what it does *not* prove. |
| `runtime/verification_inputs.py` | **yes** | `MAX_AST_NODES` 2,100,000 → 2,150,000, measurement recorded inline. |
| `tests/test_world_state.py`, `tests/test_effect_surface.py` | **yes** | Three new tests, each failed before its repair. |
| `registry/test_group_index.json` | **generated** | Regenerated through the guarded publisher under admission `…036366`. |
| `runtime/guarded_registry_projection.py`, `runtime/mutating_producer_registry.py`, `scripts/build_contract_ownership_registry.py` | **no — inherited** | Preserve. |
| `extension/src/agentHarness/*` | **no — mesh continuation** | Verified against the pinned hashes in `day1-mesh-recovery-verification.json`; they match. |

Nothing is staged or committed. Contract registry still
`02cfa637b01af0b5358bb25b5d55a76564a5501d628a2600e8d0873d63f2ba0b`.

---

---

## 7. Status update — 2026-10-30, after working the action items

### 7.1 Corrections to this document (it contained errors — they are fixed below)

1. **"25 of 114 have reachable history" was already recorded** in
   `day1-custody-provenance.json`; I wrote as if it were undiscovered. It is now the basis of §7.2.
2. **"The detector does not exclude literal `str.replace`"** — it does exclude some provably
   literal cases already. The remaining `replace` hits are not a blanket false positive class.
3. **"`px/py_cert` clears at most 10"** — true, and still the case. Not a cheap route.
4. **"Running the builder would make the gate green"** — this was wrong and is now disproved:
   the builder leaves unresolved producers unclassified and publication refuses them, so
   running it does **not** produce a green gate. The prohibition stands, but for the right reason:
   it would launder a review, not because it would succeed quietly.

### 7.2 Q1/Q2 answered as far as the tree allows

All 25 historical matches were recovered and compared:

| Class | Count | Meaning |
|---|---|---|
| Line-ending only | 5 | Cosmetic; not evidence of code change |
| **Structural code differences** | **20** | Not cosmetic — these cannot be treated as reviewed |

So the reviewed fingerprint is **not** a matching earlier snapshot for the other 89, and for 20 of
the 25 reachable ones the code genuinely differs after review. **Route A (provenance) is
therefore closed for those 20**: there is no reachable byte image whose review covers what is in
the tree.

### 7.3 A defect this document missed — the registry itself was stale

While re-measuring, I found the effect-surface **generated** registry
(`registry/effect_surface_ownership.json`) was a stale projection: **1,408 published records vs
1,812 discovered**. That is a separate defect from the fingerprint dispute, and it meant the
custody backlog could not be measured at all — every failing report was contaminated by a single
stale-registry error.

**Repaired** through the guarded publisher under admission `…036385`
(`build_effect_surface_ownership.py`, publish-only). Records now 1,812. Red proof: the gate
failed on `effect-surface ownership registry is stale`; after republication that error is gone.
Evidence: `day1-effect-surface-registry-reconcile.json`.

**This changed nothing about producer fingerprints.** The remaining 215 errors are now
*exclusively* producer-custody, which is the honest number.

### 7.4 The actual remaining blocker, quantified

| | |
|---|---|
| Discovered producers | 397 |
| Published / still publishable | 386 |
| **No current source-backed classification** | **110** |
| **Discovered but never published** | **11** |

The 11 unpublished are the interesting ones — they include
`runtime/gremlin/authorization.py`, `runtime/memory_broker.py`,
`runtime/project_revision_succession.py`, `runtime/secure_publish.py` and
`scripts/rollout/*`. Some may be genuine custody defects rather than bookkeeping gaps.

### 7.5 Q3 answer

**Route B is now the only route that can finish this**, and it must be split:

- **B1 (cheap, high value):** the 11 unpublished producers. Small enough to review properly,
  and the likeliest place for a real defect. Start here.
- **B2 (expensive):** the 110 unclassified, in batches with per-file evidence
  (`.tmp/day1-startup-custody-20261029/batch_evidence.py` produces the call sites).
- **Route A** survives only for the 5 line-ending-only cases — worth a few minutes, not a route.
- **Route C** (accept and annotate) remains valid if you want to spend the time elsewhere; the
  registry can stay stale, but `testing-governance` will stay failed and no full profile can run.

### 7.6 Also completed this continuation (verified on disk, not taken on trust)

- Legacy task migration repaired: it had called the removed `_persist()` API and inserted
  unvalidated rows; it now goes through durable storage, with restart quarantine
  (`extension/src/agentHarness/legacyTaskMigration.js`).
- `runtime/secure_publish.py`: a cleanup refusal no longer masks the original writer error, and
  the retained image is identified. **Full failure-image custody is still open** — this fixes
  error semantics, not custody.
- **Windows containment coverage is no longer unverified**: `test_symlink_escape_is_refused` now
  actually runs (not skipped) and a new junction-escape case passes.

### 7.7 Still open

Full failure-image custody; project-scoped console persistence adoption
(`registerAgentConsole.js`); independent provider/host recovery commissioning; the 121 producer
reviews above; 112 unresolved findings and 0/105 reviewed closures; intake closure needs your
explicit authorization.

## 6. Shortest path, if you want it

1. Answer **Q1** (where the 114 reviewed snapshots came from) — everything else follows from it.
2. If Q1 is unanswerable today, say **"route C"** and I will record the blocker formally and move
   straight to §3's independent work, starting with the 11 unclassified producers (which may hide
   real defects) and the pipeline effect-denominator bug.
3. Whatever you choose, do not let the registry builder run against unreviewed files.
