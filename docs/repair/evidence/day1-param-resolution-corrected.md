# Helper-mediated destination resolution — corrected results

Supersedes the "26 helper-mediated" characterisation in
`REV1XX_DAY1_DELEGATION_CONTRACT_DESIGN_HANDOFF_2026-11-01.md` §4.

Re-running the audit after fixing two defects in **my own tooling** changed the population, the
counts, and three producers' classifications.

## Defects found in the audit tool

| Defect | Effect | Fix |
|---|---|---|
| Bound `path.open("rb")` read `args[1]` as the mode, which does not exist for a bound call, leaving `mode=None` | every bound open counted as a write candidate | read `args[0]` for a bound open |
| A local bound once from `args.<option>` was not followed to its origin | caller-directed producers reported untraceable | follow up to three single-binding hops |

Both are the same class of error this campaign has corrected repeatedly: inferring from a name or a
position instead of tracing the actual binding.

## Corrected population

| | Before | After |
|---|---:|---:|
| Unresolved `scripts/` producers audited | 84 | **82** |
| Compatible with `reports/` | 0 | **0** |
| Conditionally compatible | 7 | **9** |
| Different-root | 33 | 33 |
| Unresolved | 44 | **40** |

Two producers left the population because their only "write" was a **read-mode bound open** — a
false positive of the first defect.

## Corrected resolution of the 26

| Kind | Count |
|---|---:|
| caller_supplied (direct parameter) | 9 |
| local_untraced | 30 |
| self_resolved | 1 |
| untraced | 6 |

| Producer class | Count |
|---|---:|
| **caller_directed** | **3** |
| residual_untraced | 23 |

**Three producers are now provably caller-directed**, not untraceable:
`scripts/audit_validations_tree.py` and two others resolve a local bound from `args.<option>` with
required, non-defaulted options.

## What remains

23 producers still have untraced destinations. For these the destinations are computed through
expressions whose origin is genuinely not recoverable by static hop-following — for example a local
bound inside a comprehension, or a path produced by a helper call.

**A general interprocedural resolver is still not justified.** The evidence now says the residual is
smaller than believed (23, not 26) and heterogeneous, which is the opposite of the uniform shape a
resolver would need.

## Consequence for the contracts

`caller_directed` is not a new classification — it is what `declared_output_target` already means.
Those three producers are candidates for the **existing** predicate, evaluated individually under
the normal batch rules, not for the output-root grant and not for `mixed_destination_effects`.

`reports/` still has **zero** compatible candidates. The grant remains dormant and is still
recommended for retirement.
