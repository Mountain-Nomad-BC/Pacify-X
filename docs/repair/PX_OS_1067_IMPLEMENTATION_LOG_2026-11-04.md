# PX-OS-1067 implementation — 2026-11-04

## Completed in this continuation

1. Removed the experimental `helper_mediated_custody.prove` call from live
   `default_classification`, and removed its unused exemption reason. The prototype
   and its tests remain intact. Added a regression that makes `prove` raise if the
   live classifier invokes it; an unregistered writer remains unclassified.
2. Repaired `scripts/generated_dependency_graph.py`: publication requires an explicit
   admission ID and routes through `publish_guarded_registry_projection`. The CLI no
   longer writes the selected registry directly. Invalid dependency graphs return2
   without invoking publication. Read-only `--check` remains available without admission.
3. Added tests for missing admission, exact delegated payload/target/admission,
   invalid graph refusal, and the distinction between proven publication routing and
   independent review approval. **24 tests pass** in0.37s. Proof and owned process
   closure: `evidence/px1067-stop-churn-producer-green.json/.log`.

No producer approval or fingerprint was created or rewritten. The new graph route
passes the existing live delegation proof, while the classifier still requires its
reviewed authority. This is a repaired write path, not a claimed resolved producer.

## Failures retained

The first combined test invocation included four existing hardening assertions that
expect `canonical_lease_intent_delegate`, while current code returns the earlier
`delegated_publication` verdict. They were not rewritten to conceal the disagreement.
Proof: `evidence/px1067-stop-churn-focused.json/.log` (34passed,4failed).
The first new graph classification assertion incorrectly expected routing proof alone
to grant approval; it was replaced with explicit assertions of both actual contracts:
delegation proof succeeds, classification stays unapproved. That failed invocation is
retained as `px1067-stop-churn-producer-fix.json/.log` (23passed,1failed).

## Work queue

1. Finish the already-started governed testing-governance gate; retain actual failures
   and reused chunks. Do not rerun the census merely to display another unchanged count.
2. Review/approve the repaired graph publisher through the campaign's existing review
   process before claiming it classified. Do not extend a detector or fabricate approval.
3. Apply the same concrete publication repair to other *generated registry writers*
   where the existing guarded projection owner really owns the effect. Review each
   producer's actual writes; parameter paths alone do not prove durable-state custody.
4. For genuinely writer-only durable resources, use the saved20-resource owner request
   and an architectural decision. The17 helper refusals do not prove that every one of
   those producers needs the same architectural decision; they prove this tracer did
   not establish delegation. Separate caller-directed outputs, generated projections,
   ephemeral resources and durable state before selecting their actual repair.

No additional tracer hardening, ownership registration, generated refresh, full profile,
certification, staging or push. Native admission `...036550`, checkpoint `...036549`.
Exact final gate status and session closure will be appended when the run finishes.

## Final verification

Testing-governance: {"passed": false, "execution_valid": false, "reused_chunks": [], "failure_nodes": ["tests/test_test_profiles.py::test_certification_groups_are_exhaustive_exclusive_and_bounded", "tests/test_test_profiles.py::test_group_status_is_receipt_driven_and_covers_every_test_file", "tests/test_cli_commands.py::CliCommandTests::test_audit_hygiene_is_dry_run_without_explicit_apply", "tests/test_cli_commands.py::CliCommandTests::test_certification_hygiene_quarantines_startup_cache_recoverably", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_apply_moves_and_hash_verifies_without_hard_delete", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_external_runtime_caches_are_never_quarantined", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_generated_source_boundaries_stay_pruned_while_owned_cache_is_found", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_hostile_local_test_evidence_is_pruned_before_cache_discovery", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_preserved_skill_backups_are_never_quarantined", "tests/test_cache_quarantine.py::CacheQuarantineTests::test_repository_root_pytest_cache_is_external_tool_custody", "tests/test_release_artifacts.py::test_current_product_tree_identity_apply_is_a_fixed_point", "tests/test_release_artifacts.py::test_materialized_release_source_is_bounded_and_complete", "tests/test_release_artifacts.py::test_materialized_release_source_rejects_path_traversal", "tests/test_effect_surface.py::test_every_executable_effect_surface_is_owned_and_bounded", "tests/test_mutating_producer_registry_hardening.py::test_reviewed_publication_delegation_requires_exact_caller_and_owner[parameters-redacted]"]}

Raw evidence and exact source/log hashes: `evidence/px1067-stop-churn-completion.json`.
No full census was requested or run. This batch claims repaired behavior, not review acceptance or release readiness.
The experimental prototype remains available, but cannot grant a classification.
