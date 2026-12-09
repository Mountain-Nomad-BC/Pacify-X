# B6 pilot — corrected eligibility

Supersedes the pilot table in `REV1XX_DAY1_GOVERNANCE_IMPLEMENTATION_HANDOFF_2026-11-01.md` §4.

The earlier table listed `pipeline_common.py` as "not eligible — no containment". That framing was
wrong: it is not a producer at all, so eligibility is the wrong question.

## Evidence

| Producer | Entrypoint | Kind | Pilot role |
|---|---|---|---|
| `scripts/pipeline_common.py` | **none** (no `if __name__` guard, no `main`) | library helper | **must be excluded from any producer pilot** |
| `scripts/build_specialty_map.py` | `main()` + guard | CLI generator | eligible *if* given containment |
| `scripts/certify_capability_queries.py` | `main()` | CLI generator | blocked by defaulted `--root` |
| `scripts/inventory/build_partition_campaign_report.py` | `main()` | CLI generator | blocked by defaulted `--output` |
| `scripts/quarantine_paths.py` | `main()` | CLI generator | **eligible** |
| `scripts/rollout/compare_trees.py` | `main()` | CLI generator | **eligible** |

`pipeline_common` exposes `sanitize`, `sha256_file`, `canonical_json`, `read_jsonl`, `write_jsonl`,
`parse_roots`, `simhash64`, `hamming_hex` — it is called *by* producers. `write_jsonl` trusts any
path it is handed, so its provenance is the **caller's**, which no single-file predicate can see.
That is the cross-file delegation case the output-root contract explicitly puts out of scope (§1.3).

**Consequence:** registering it would grant authority to a function that any caller can point
anywhere. It is the least safe member of the six, not the second.

## Corrected pilot

| | Count | Producers |
|---|---:|---|
| Eligible now | **2** | `quarantine_paths.py`, `rollout/compare_trees.py` |
| Eligible once contained | 1 | `build_specialty_map.py` |
| Blocked by defaulted option | 2 | `certify_capability_queries.py`, `build_partition_campaign_report.py` |
| Not a producer | 1 | `pipeline_common.py` |

Still **zero registered**, for the reason established earlier: registration requires an owner to name
the root, the retention class and the granting authority, and supplying those myself would be the
producer-grants-itself failure the contract exists to prevent.

## What one grant would unlock

A grant naming root `reports/`, retention `durable-projection`, authority "release owner" would let
the two eligible producers be registered and the contract exercised against real behaviour — which
is the stated purpose of the pilot.

`build_specialty_map.py` would additionally need a containment call before `args.out.write_text`,
which is a small, testable change and a natural first implementation task once the contract is in use.
