# B6 — the contract tested against real producer source

The pilot had only synthetic fixtures. This exercises the accepted contract against the actual
mutation sites of the two eligible producers, which is where a real design gap would hide.

## Real mutation sites

| Producer | Write | Containment |
|---|---|---|
| `scripts/quarantine_paths.py` | `copy2` into `destination`, `write_text` of `manifest` | `_inside(project, workspace)`, `_inside(destination, workspace)`, `_inside(manifest, workspace)` at lines 50–67 — enforced with `raise ValueError` |
| `scripts/rollout/compare_trees.py` | report write to caller path | resolves the target before writing |

Both are caller-directed, both are guarded, neither is destructive.

## The gap this found

`contained_in("reports", "reports")` **returned True**. The root was counted as contained in
itself.

That means a grant over `reports/` would have authorized a producer to write **onto the root entry**
rather than under it. For a file root that is harmless; for a directory root it authorizes
`rename` onto the directory, and for any caller that resolves a destination one level up it
silently widens the write.

**Fix:** containment now requires `len(candidate_parts) > len(root_parts)`. A grant authorizes
writing *under* an authorized root, never the root itself. This is the fail-closed reading and it
is now a named test:

```python
def test_a_root_cannot_be_its_own_write_destination() -> None:
    assert not contained_in("reports", "reports")
    assert not contained_in("reports", "reports/")
```

## Verified against real destinations

| Destination | Result | Correct |
|---|---|---|
| `reports/out.json` | `granted` | ✅ |
| `reports/sub/out.json` | `granted` | ✅ |
| `reports/../etc/passwd` | `destination_outside_root` | ✅ traversal refused |
| `reports-archive/x.json` | `destination_outside_root` | ✅ sibling prefix refused |
| `reports` (the root) | `destination_outside_root` | ✅ **after the fix** |

## What this establishes

The contract behaves correctly on real shapes, and the one gap it had was found **before** a grant
was issued rather than after. Had it been found in production, a root-level write would have been
silently authorized.

## Still no grant

Testing the contract does not create authority to use it. Both eligible producers remain
unregistered because registering them requires an owner to name the root, its retention class and
the granting authority. Nothing about this validation changes that.
