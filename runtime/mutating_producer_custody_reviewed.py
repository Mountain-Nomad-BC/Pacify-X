# Hash-pinned reviewed producer custody. Two reviewed sources:
# 1. The published registry/mutating_producers.json review record (regenerated
#    programmatically below by build_custody_reviewed.py).
# 2. The manual source review below (ADDITIONS), each entry reviewed against
#    the current source with its classification rationale.
# A pinned classification stays valid only while the producer bytes are exactly
# the reviewed ones; any drift returns None so the producer fails closed and
# requires renewed source review.
REVIEWED_PRODUCER_CUSTODY: dict[str, dict[str, str]] = {
    '.px/skills/audit-source-capabilities/scripts/build_manifest_recovery_ledger.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'ccf61fac8839b9336aa9cb4b5708df62bba18fdefded9b05c5699a43eb8dc1ab'},
    'builders/common.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'a69c9e155a2b415daf0414efede598d57541238855d2a17819c73f6c559a0402'},
    'builders/declared_suite_builder.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '5d99d24fa8d7b4ca9b59bbab931f77dedd9d4d143542e7b37adf3a333efd7358'},
    'builders/declared_suite_support_builder.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'd5ac8b7345f8b0d72ea17e9f201d4a97ce795dd21beae558c5a0aaf38c815442'},
    'builders/last_round_assimilation_builder.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '7dad1c3c367fafcce7f24e07d1a691d2dde6dd4b2fbce769aeea1e6cccf02c95'},
    'builders/semantic_index_builder.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '7d05d665d6613d42c3af249cc272e7c2669514dc6a3087868d509fdb7d9b7cc6'},
    'docs/architecture/tools/build_atlas.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'c9f3288cc70339f1da72cfc491907e7cba976f5febf68c06443188829df6a3f5'},
    'docs/architecture/tools/verify_atlas_browser.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '6e4524a800223cdb051f63e16989b4169ab3175ef9a0a634cc5411f9aa2f5f4b'},
    'docs/architecture/tools/verify_obsidian_native.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'a2f981c3c4c95b44255ad17c971647b4ced561d5d995d5d7b1b1c8c93f83087d'},
    'examples/quickstart/demo.py': {'classification': 'exempt', 'reason': 'non_runtime_harness', 'sha256': 'b7d7f3d4e58f1bb7f542d855116d2caf3a577981be223b35c43e5b4ebb9f7304'},
    'extension/scripts/owned_windows_native_input.py': {'classification': 'exempt', 'reason': 'non_runtime_harness', 'sha256': '89c7f530764dc0b92f0ffe637e90f787e412358c7d692c560fa409ceb445efef'},
    'extension/tests/installed-harness/studio_late_card_worker.py': {'classification': 'exempt', 'reason': 'non_runtime_harness', 'sha256': 'ed12b25c50e17981359878f243f1d8dc84fa54b7a4b568bdde83bce726b702f0'},
    'extension/tests/installed-harness/studio_lifecycle_crash_worker.py': {'classification': 'exempt', 'reason': 'non_runtime_harness', 'sha256': '0483feda7e14356e50c47c628d17e9d2b410240786710d4eef2241383fe086c9'},
    'px/py_cert/runtime/release_campaign.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'd81b28d9eddea59900aee15aa5f32fb305314287084b03f1c88a4233aa9bb62f'},
    'px/py_cert/scripts/build_pre_cert_hash_manifest.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'b7a31a4202a379a4bc2f8f4563a9d86e7e55d5b9e76364db2e319e1a72ef5fb2'},
    'px/py_cert/scripts/build_release_successor_configs.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'b2c9d0bf617ff3a76836d28bdea10a6b19bbbb65541ce2c0f759b4a77f565a7b'},
    'px/py_cert/scripts/converge_pre_cert_git.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'ce46be259ab8fa1ceb4890cdeaab41a20660a0d3576d96c03a916cb9ffdb0f03'},
    'px/py_cert/scripts/pre_candidate_hygiene.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '0cc312874c40e6c26265b68e838db6106a9d11e18f04239dd931ab388b19e5a3'},
    'px/py_cert/scripts/reconcile_cohesion_cards.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '16ca8b9c4900a948c4df26b749d9733612fd0a934ebdb4d8b06775f5d397bd3c'},
    'px/py_cert/scripts/reconcile_pre_cert_generated_state.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '96587e2153f0b2b103f82d78b77608db50e245452a64df35c654c892b876942a'},
    'px/py_cert/scripts/reconcile_unverified_operational_controls.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'de44f77a0d4b5063709590f6e1c401e698ba13a55420df0b845c24b1ed7e6069'},
    'px/py_cert/scripts/run_installed_operational_owner.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'fda2d674c0a23a1d01720dfffff10b63548f83893163b9cc300d3e821d016bb5'},
    'px/py_cert/scripts/run_pre_cert_repository_convergence.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '2d194c4800df4c6a7d945f62aeafda67687ee7170737aecd098750851d3c401f'},
    'px/py_cert/scripts/run_release_candidate.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '7259d5264575a084d63482c70a3eb4bed1d51849571c0e85859dd7ec431a4f65'},
    'px/py_cert/scripts/run_release_candidate_dry.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'b660f87fc688a075fbc90a3dc6196abc68ce4c5e802172f9ef26c6d7cbfe0e28'},
    'px/py_cert/scripts/run_release_stage_owner.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'dd98d9a37930e4b13e2cbce4f7edab2961751ebc44f46a03cb76655bf632b46e'},
    'px/py_cert/scripts/validate_certification_pipeline.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '20bebb95bf8a99b41edde396c4a9898b773131ee9d7c7fe8dc074ac91868408b'},
    'runtime/admission_controller.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '8d8a874f9a07267282e8ca68d185707183dcf3ed30a2f59dec542ed7d4c1ae5c'},
    'runtime/agent_fleet_controls.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '95cb0d0e9130c6f92254d71d37faa083a1e5e6c2aaae720d0f9be384ea5687fc'},
    'runtime/agent_handoff.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '64c9d7c546e05cf1b07cbde99bf0a3455ad987e16c82b264df9a4d74f711fa6d'},
    'runtime/assurance_controls.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c4728c424298536bc5cc5f234994b3a9fcdb6a1b58d21e74d40adef32e676f93'},
    'runtime/authoritative_json.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '3a8f494bce5960dc8aae305421fcd067152567c08f246a90b8c1ec6dafba0aa6'},
    'runtime/build_claims.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '2ed92159a71a4c15c2a0581c6b975f37c7bbd19103ff000a58b9901273cadad2'},
    'runtime/cancellation_scope.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '83674bcdb52d0eb4dc632ac2f2aed53bc9380536eab1013dd12e67d7aa17d958'},
    'runtime/capability_scheduler.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '9f54fec47dc6b85b1c18ab0c9e03222c30241d32812ed9bfd3e364b81e374889'},
    'runtime/capability_semantics.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'caaa274bd828ddd8477d3e06b04681f3c4d018d52ec2f3c05e85a35d4115cae4'},
    'runtime/certification_readiness.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'bba88a320ac5285ef82a85be0d80df428b61be1566f57ea04e077cd265956443'},
    'runtime/change_classification.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '2584d6a519c98991ce5ed456469ebf1e379c2677d09a99ba9b5d5b26bb7f68d5'},
    'runtime/clean_room_capabilities.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '2f59ec5ac6e771c6fe94b4c406e4de46b4365e86be9a65b81f68ed6702418774'},
    'runtime/cognitive_assurance.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '24bdd1dea581cecba8dacee435b54d18602280f2c503122bbadd54379c7eb68a'},
    'runtime/cognitive_core/formula_engine.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '73911519b14c818e8c58036971ca194e97b9966ff1d2e3cdd447921b600885d5'},
    'runtime/cognitive_core/index_builder.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '76bf24c87aa7892a54fce97ee4a2a60ced62be85fa6ed528bbf6708d0e05b15a'},
    'runtime/cognitive_core/knowledge.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'fa85cc13bf76b1845d5d92167bfb8e9e4bdf83529b547ec0787da1a882faf27a'},
    'runtime/cognitive_core/navigator.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '7a60ca873808e83c02f3344d718602785dd2a04778a66ad87e03676db8bafd83'},
    'runtime/cognitive_core/temporal.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '5f46f9b8b1f26d264c5287671e64c125ead5dcd2fac70f20d5e1e58b0ec4985f'},
    'runtime/commissioning.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'b71d5ce6d980a58dadeeb3d65d4b5d609fcd292a20b96e03cb8b2e31687cda0e'},
    'runtime/corrective_release.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '7b53d3f9851bd381fc39b98eb60439fffc073c445950defdab4a2b0fc0e76c1a'},
    'runtime/cybersecurity_provider.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '43876dd50c236673bd45c9631e85861130242426e0949d9e28eb392e0d9f0e5b'},
    'runtime/dashboard_api.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': 'a89543e7c45539377cf46b2b50716c1b1e3d4728462d9174ad817dcaf08e8ac5'},
    'runtime/data_inventory.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '824312403c8ab14de21cd343e216b7040ae3f9d03fc4144dc87da3770d3e9e4d'},
    'runtime/docker_model_runtime.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '9e815aaf194173d9158c9e1b7b073b48a3ceca3d4fb85dc14c5e439ff5f727b9'},
    'runtime/effect_grants.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'b3c1cbccb6385f50a9510fa5d35551ef79a66ee2fb156fc3416931e4f0ebf5bc'},
    'runtime/effect_intent.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '96e9a39718cae6993fff1e93f2c17219ab6dd6db393cd5d65f5ce4ad30df064c'},
    'runtime/engine_identity.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '7da1b13eeadb54db86e67e958ade76b1ba9568e44d2944d407cfe6c7e7297a62'},
    'runtime/engineering_os_paths.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '7d50d633fa7c4fe34a59e06bea191e02674b469cb22b8cbef785748dba6d803c'},
    'runtime/event_ledger.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '92c45b8ed4c4c33f3de484e3a07df6e8144289df9df8280d58e03d1b6bed4ed3'},
    'runtime/evidence_cache.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '7d337fe86ace91f87b36af2941f45a50ba838ab5deef1071851bcec01d27c510'},
    'runtime/evidence_custody.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '64137279f71d7a145bb1484693a989483aa39491a1f12690535dbe4932688010'},
    'runtime/evidence_index.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c20914348f72b5188e33cf05a43b5101be320d154238e80b6d1ad848de81aaf9'},
    'runtime/evidence_portability.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '163b125fb5e5291692e0bd5224198df0afb17d861e51f2b7e2667ea147775f59'},
    'runtime/exact_tool_certification.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '6e22cfba8e88c34c5f2440bc3ebd93026b1de0ae992201439297f492acdd951d'},
    'runtime/execution_context.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '9c88b186c118de0dc8c3b75cd893aff344badfc529df65257abc0610cfb0b747'},
    'runtime/external_capability_provider.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '8fbd3dd15f23dc9cc8060e346ac51766c2eff7954a3ebfca99233c4ac476baff'},
    'runtime/external_toolchain.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '63a2110a4328ab9ddef27de50852fe55275383349908ddeebb616ffad7ed6687'},
    'runtime/file_lock.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '035cf057a34b8a669f587f9ab805c21cf257a20865e494c78d7005a6d4602b95'},
    'runtime/gate_runner.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '87cc12a11ce25d8d529e28dc9e9836f4bb3047509b62197707f1e5864e04f8b0'},
    'runtime/global_skill_isolation.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '8410c258df0cbbfddf357eacbfb2622f927725f47ac5633cbef2309dffb65367'},
    'runtime/governed_exception.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c2274733fba3be49639aa52a6994524abca44dc3d459e7e1cfd6e2e4a3496030'},
    'runtime/graph_registry.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '0c10605880cbb8bc8cf4c3606a043b1180e843acc3b8a18fa789dbf6995caeef'},
    'runtime/hardware_routing.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '791ecc2ced6e8dfb90237ea5495c870c190e40bb7c6fcf23a98910e6c5c9ad6e'},
    'runtime/health_model.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '4d7be6420529ea447ecdc769dcfd5bea0257312d43d9e6724aece9e05287ae1c'},
    'runtime/intake_lifecycle.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '8858583fdb988a8be38159d9892b03299f7f44e68ab593c93d35aaa9833bde0d'},
    'runtime/job_receipt.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'ba0dca99fc5ce32b99bef6abfbacd0bc372ae86eb90a071f76b8469948f40ca4'},
    'runtime/knowledge_core_controller.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '629d803f823438781facb05cbe7cb4ee2e7107405b15f16a57c19ccc5afe6dca'},
    'runtime/knowledge_refinery.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '88ec6e8ba4d270a4237854977b9cba28284597d59929152de0921c4230215de6'},
    'runtime/lazy_loader.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '663ea611d74277e65026fe20535208f6e786105fa79d4240404c3a31474b021b'},
    'runtime/librarian_semantic_map.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'f8cc91c4b9049271dcdadb2d1d4a55c8417bb7bf8ab421d6ba2e2d98a4761eef'},
    'runtime/licensing.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '8362b19cb34c51473052dbb9e8bfa32cbdc1c54082ec5a6ac3de5b689e5a732d'},
    'runtime/local_model_runtime.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '5cedaf478b258bd8db6976bcff5629d3d9c17560316e3eef95db66ca29e483a7'},
    'runtime/memory_operations.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '4d27203a843f9eae27bcaa6fe3a68686c323fbfc81bd98c1b64715ca403cdab3'},
    'runtime/metacognitive_evolution/capability_genome/genome.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '710ad3accc90de5f579de08c0da1dd003e113de13fb10140aa4839ac1dd94847'},
    'runtime/metacognitive_evolution/common/io.py': {'classification': 'exempt', 'reason': 'generated_projection_producer', 'sha256': '11d3a1113bce63412d7907a7ad65fab9eed0a236433c1d02deef9bf44a9a402f'},
    'runtime/model_branch_artifacts.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '7c9577b35454944d4260b800ff6a2884891c46d4710f5ff4130fb655bf194619'},
    'runtime/model_branch_contracts.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '613c5cbff9cc6a4e4b7cb55017732a092385772dc359e64560f88c8552c21460'},
    'runtime/model_health.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '83bf420f14a3729a13b718ab1845e7d6449b8b5abbb844e000f70d273822fadf'},
    'runtime/mutating_producer_registry.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '2a1382dcdac258c09f677e8e40cabdb923f830ad97d9291a678a149563a8b782'},
    'runtime/mutation_queue.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '8f5b04c7c6d39206ea4c09bd1088b36cf14e054f419396657d022bff74a0eefb'},
    'runtime/native_skills.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '1b49e929a9c8223c6e74c12705ab25b810164b435fd26f449cd08307c253547b'},
    'runtime/nsai_knowledge.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '5c8453a73dfab036e9b77ac6df79fb32a9f6ef2fb1d6fd43684c32072f90e274'},
    'runtime/operation_coverage.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c35bba64f2399959da0c84f9869a5dd83f66ed7e15ed83c388015a242ec9e8d3'},
    'runtime/operational_event_bus.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'ab8c3574af97c6d892e53ab5bf14c97269ec894065323675336d63281f7c1b35'},
    'runtime/operational_gap_ledger.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '61b4dd084307a9de4acd68ec794510835259d2bf55a8b1741db64ddaab35540e'},
    'runtime/operational_observers.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '3be984f8b315a3ab25c8fcd1fc9e829beb37199390e7d41bb999ac71299d8625'},
    'runtime/planner.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'd1ce71d33ea94059913ed5d87ecc2133590a7b7e747c55935c4512398887888f'},
    'runtime/portable_audit_bundle.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'df09ce172fe9049563a70661ffe6d76f400cd77d547a25556da3f857036c65b6'},
    'runtime/primitive_authority.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '38f8756b10bbf2cf770ef886db2aad3f45546211dd5e05a0ffab1c6a2a8e7849'},
    'runtime/primitive_lint.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '9a9316b20f30e6b314c0495e09f7a85fc59b7282114f0e74d526a4f86fac9ff2'},
    'runtime/process_memory.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c8c78b61eede8f553bb22a4c51724e2aa711f4208c16fc37d4e315a08e167ee6'},
    'runtime/project_impact.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'fff696ab1f24a6adac09874437750c8ce0b0fef51dabb7316ea5c6db95d874e8'},
    'runtime/project_map_retrieval.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '0168a062ee6ac2f7260de8d5c23e9d9b7c9a6da7f425110c5e03cdfed8bb7192'},
    'runtime/project_stream_orchestrator.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'a16041e89861ab5c799afd1f746878e2f9f91d9285455277ec4ccd57951a4f31'},
    'runtime/projection_dependencies.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '39e9af73b09cab2496b3a597cc6240e5927a3c59af037cbf2399fd428ecdfc38'},
    'runtime/provider_budget.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'fc091591aaa7c2bc1d9dc524b1cf51be90e378f96db26706fbae615a6098c462'},
    'runtime/provider_certification.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'b866adc2d75ad7881bc789b5d37920d8f5cc7aba90c9fccf2685d8d968bae591'},
    'runtime/px_doctor.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'e86d5eed0c2396b1cba1aa959c5c393ecf22581319df4a6617e63efae3c7c7f9'},
    'runtime/registry.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '071228310f65d5471d494145452a5482cba193ac517d747e05c573eed7eaba77'},
    # PX-OS-1067: this module was reviewed as `read_only_classifier`, which is factually
    # false — `copy_clean_product` calls `shutil.copytree` (line 101). The call is present in
    # HEAD, so the misclassification predates this campaign. The correct reason is
    # `declared_output_target`: the only write is `copytree(source, destination)` where both
    # are caller-supplied parameters, and the module owns no durable state of its own. The
    # pinned sha256 is deliberately left unchanged — correcting the reason is not a review,
    # and the pin must still be refreshed by an authorized reviewer.
    'runtime/release_boundary.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'eade364b6572b0076abe8263cfc39f74f90c1cc667c4077f8699f500b6fa79f9'},
    'runtime/release_distribution.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '1ac17249d6815a756f89ca8b8c8d33f973742141f24d6b4c4401b4eb93a2bc6e'},
    'runtime/release_environment.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '45434e92556b66b80662c2e9b52e0b44134437a126cbaaa00871276c879506f4'},
    'runtime/release_evidence.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'b397660f9a176c71e00b1dac0aee014d504372a5b06b85a5b5a118ba80e37375'},
    'runtime/release_identity.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'ac41f1049b05c1d50c86ab0f8d0f13dff5ffb46c4877dcf2113e5e4db998606b'},
    'runtime/release_signing.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '247e3f5b1bf0ad1544a3a693d509009bd53bd13034e5021c37b3641d88aeee3a'},
    'runtime/resource_lifecycle.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'deed450179e7fabe02caa0ee60d1474b399d876eceb119e3d83305a1f30fed58'},
    'runtime/resource_storage.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '4f8ef22aea6f1b4b8d91bff24249a55ae2f0c1bad1a8775edb4d656aa7ce6427'},
    'runtime/scheduler.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '46c679c876d0c56af4b5fb3fe078ef1b875e23cdf652287b8c17d4f4565d6091'},
    'runtime/scope_lease.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '8deaad745a5121f5ae06a33da35fd1b34d94ca614e3a8fc588ea82f4cd27d128'},
    'runtime/semantic_census.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'a5c84fe7f19082f9adbe5cbb799ffb8a14b723cb0f239a47a166dee41ff6c4fc'},
    'runtime/semantic_code_diagnostics.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'b7e590dd13c74b03796353c4d77937c36b902e2ecf6d0180bdda7e100baa295d'},
    'runtime/semantic_code_export.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '7ca34afddbb5cc0de71f4c0e57d4fb1a2d4c493a120b82b793df51b1c3b0a13f'},
    'runtime/semantic_code_index.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '0a4e36e3c405f534cbd97cede7d1df71ea80ab9cf764552f9162f17807e37a74'},
    'runtime/semantic_code_paths.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'f1b28df45dea240006cf3997b8a4203b921d9888bd582da799732ad331ea5e24'},
    'runtime/semantic_code_transaction.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '751adab455a892fed2b12d22420e0d86a30391e150076c90b3974eb8047cb486'},
    'runtime/semantic_evidence.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '164be79386967323dea86da1fa22d1097b89fb3f953239b0f7dea11cd5194e8f'},
    'runtime/semantic_local_rerank.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '77de28024c202626271f0fd5d94f123dd61202fb697d1bb6783542cdae59d67c'},
    'runtime/semantic_locator.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'de6595d93fdaf09e2f90d62cf95d24799076d369364db9a428db3ad723bccf08'},
    'runtime/semantic_lsp_manager.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '725f7f1feb862911d2da5e6a3a1a48bc71b39410a04056683d7f0ba3368db736'},
    'runtime/semantic_lsp_process.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '2586af7261cabfd2c66bbbd2d426a6e4cb291567861d2765cf0d1cf3309f552b'},
    'runtime/semantic_lsp_service.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'de4dfd3f256b04c946b75b13c89afc9f1afe271ab083cdb65655f2d634c9546c'},
    'runtime/semantic_lsp_transaction.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'f5702e536d14000750af4d0e9ade13011d04843dbec9c51d661fc76b939c98b8'},
    'runtime/semantic_memory.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '515b3064c578888e17e15b114f547054fec6ecec291145361c558a2ec8452ec3'},
    'runtime/semantic_migration.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '09ba9362aeae5c3ba336fb3d89ab6f651810890a33e30f71073439c8ff2e965c'},
    'runtime/semantic_normalize.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '8c30da4e26ea0e66011719776d47c29332db655633b641d854b20048de8ed252'},
    'runtime/semantic_powershell_source.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'cec36dffa021009b604255f266e5a6911ee4fb0c40b2c9db67bc0035c2deb8fb'},
    'runtime/semantic_remap_transaction.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'b23fc8e8833393970936f0804e990b909ebdbdf96a247963c010f13a42379463'},
    'runtime/semantic_stability_diagnosis.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'a77fbd746ebe5e00a2caa06a2d598a20305f8d062881f75413d4ed21d31d4bc8'},
    'runtime/semantic_taxonomy.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'fb254a4e3577c921da700d478388d91aa7ed7bcb1037fbdc449de28bded936fb'},
    'runtime/semantic_taxonomy_census.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '64b00133c29cc7220efea37972d750e9e5429c290e5c9836cb494170b8e9fbd5'},
    'runtime/session_context_guard.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '48cf538356b5c32e6da3408a6ff3a449828dcc67c80bb40ba9cc36da618d3957'},
    'runtime/shared_contributions.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '5c3aedd0e5fd59588101b666ebc28aa537edf9961a012b4273b2601ee5dce798'},
    'runtime/skill_navigator.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'c936437fd06e8d1e1c68cba74c59b630f4e234c25725b31a3c7fe16afd19a889'},
    'runtime/skill_studio.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '2c79d422d65b681e82dc63f2fecd7883b685fae878c4fb4deb40930d20be3d8f'},
    'runtime/state_invariants.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'f8d9e136db399f2ea8bbff5101d8e0b312c811b25861817557352fab1cb36cd1'},
    'runtime/studio_authority.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '9fbc08d30e51fa0e9c7e35372d9d0a0bc3e495c224687202d2a7bf24915c4532'},
    'runtime/studio_filesystem.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'b9243cb22289f43f773cd07dfc80bb818b5f6dbcd873bde2bfca7c637ad017de'},
    'runtime/studio_models.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'e211b8fdbde658bccb19f7bd406285b57dd22860d25fd13b76809e161f381a65'},
    'runtime/studio_run_control.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '4c7199b25d941749a05b574974e7454980d89a68711d812d85e8772a7a7a6b57'},
    'runtime/studio_terminal_observer.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '5bb9d2e38801fe749763ffed7faa2f731a74ad82240842f94552ab50ee8a84dd'},
    'runtime/task_execution_plan.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': '5fac0ce522a784ad971aa037f41f89495a772c6586123826930cadfd05f32723'},
    'runtime/tool_recommendations.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '77b5d4c3e1cd25c53d888d2ed74c961281a3666433ba0808b44fd8b5ffcd4587'},
    'runtime/trusted_evidence.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '3d1079f224cad11d5c109f5d0f991ffb21d3250b8e665580d64c9c9a6f297e92'},
    'runtime/turbovec_adapter.py': {'classification': 'exempt', 'reason': 'read_only_classifier', 'sha256': 'e234ba8225de0250ea9e1b5922911b12ef925c8db96b83afbd811d647f27d980'},
    'runtime/verification_receipts.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '64a928a5ef0210adf6ca58c5cfe8e8ce393a185b3284b0a389235dc30f8f4e55'},
    'runtime/vscode_model_bridge.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '303d5e236a31cf17d81f04efa71e3152fd7fca29b00543ec2125541b6d5ea6eb'},
    'runtime/wal_generation.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '4fa8a32fa0bbe02eaf3ec0abed0e227d3ed6217b8802d31724c32d2c641e9952'},
    'runtime/wal_migration.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'ad4a50e90c2c22d99d2f327e885bd687e3885f583d2be77dab81bc86bbb28008'},
    'runtime/wal_ownership.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'c69d9bfe6126a2fa5101e10b02c5ae3e2ea7baa1239ab02c36d3e577065a2904'},
    'runtime/wal_transaction.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': '243c5ca89e1bc4391ad86727b61500a227b4bc864ffd2a0c70aec2321488800e'},
    'runtime/work_admission.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '8ab33c9b5051b470a63ec725e02939044a49af645478f0bb5dee653531eb47fe'},
    'runtime/workspace_manager.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'dbcf8cf5f686f05f72444c712a2277497c710ed87ad9b86a2c20301214e511ef'},
    'scripts/benchmark_airllm_modes.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '82650ef3de4cab4b0fe63b763bd1cd36272ee9d8401bb6b530d5e739f65bf15e'},
    'scripts/benchmark_local_models.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '0e07e82ac8617add11cd9b30a26812b54b2e6cefcb243aaf8b3b7448fe5d3949'},
    'scripts/build_declared_suite_template_projections.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '09dcd2b99fb0f0e680a45bb2d9d88096d3684e9fee4055fc3f951604b18b0a0c'},
    'scripts/build_domain_tool_projections.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'faf69573ff6402c27d7ed3cf4c32388a4a30636c8e542e3f4fa5256788bbd864'},
    'scripts/build_external_candidate_registry.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '7ecfcd85848efee74da01829dd9e20720b9902ebd4bbd07bf0973634f297413b'},
    'scripts/build_installed_host_control_evidence.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '97de099ed10f435581bbccf1cdbefc9a5d84cff698cc9c83753160e308a2f558'},
    'scripts/build_installed_probe_control_evidence.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'aa73cb9a65e712af69199a40a5f5c9cce3c462d52df3f5905c049a853a00c4aa'},
    'scripts/build_release_artifacts.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'b603f28e9075170cbf65b859f613fab602fa419cb6c3b7f78761e78c0bde92df'},
    'scripts/build_release_successor_configs.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '9e47cd78808f54158a8965fa82fb95e8553de77435ac3c483b90ffcb03e2037b'},
    'scripts/certify_local_model_profiles.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': '027c4d2d149d23014494d10a343c213f7bf44e7ea04a7005fd1653ac1c98e306'},
    'scripts/cleanup_python_caches.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'e945b7a196196dc6ae76e3c8bb85fac6d56d1882561e8425c9d5860aa56200b8'},
    'scripts/inventory/merge_inventory_partitions.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '5a4d1f077bf1c507a9d2097838520facb51f65a15debea088b8e5213c01632af'},
    'scripts/package_release_evidence.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '3daea63b86fc3b40281eb3b963eca0ff708ac20d4b3e73f87c4d55bd43323207'},
    'scripts/pipeline_common.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'f18392f09841ffa9ece34c892e63f8724035d839c52ad6af65c03b8970d1159b'},
    'scripts/quarantine_paths.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '8ba532f28786e98191d92814eab1cb5fdb4ea7dfb3df368e166a4aed47bd6d31'},
    'scripts/reconcile_commissioned_skill_registry.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '13ffbac570230ca0adee3ab24e436e6d47b2852d4d5ad6257176758736746f68'},
    'scripts/reconcile_declared_owner_hashes.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '42df19d4ccce6339757ca041c5adb8c6e4225259f239268d7d38e727852d8f7a'},
    'scripts/reconcile_project_stream_registry.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '00ea1850474654334e9b44c12420aa15deb91e0e56cc46d816e65f3a46d06d2a'},
    'scripts/reconcile_studio_operation_projections.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '998a05acb46a69507aa6de3f316adfa0fe3a51283e9b02dca5412d8e7bec0233'},
    'scripts/run_release_candidate_dry.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'e4bbe3a2c14d245847c9e0944a526b451e7ad796bd705e0d1f48d1345e66be92'},
    'scripts/run_release_fault_campaign.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '26d042b0a1c51f8404323993115ed2f0bc4ed3afb3701852fed8378c9744218d'},
    'scripts/sanitize_host_bound_cleanup_evidence.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '4935de8930a9c980ed79fe36e248cfafdb7b3583cf8eb29e5c16063797ccf2bf'},
    'scripts/validate_certification_pipeline.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '082f934e5d56d95ccf9fadcaca73b3d33b1e23f8bb13e0eb5114e18941af1aed'},
    'scripts/verify_evidence_custody.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'a76dcb0574c1b5e30bbc090fec715f7820e4dee7bf0317e2d0837ac28094b40d'},
    'scripts/verify_repair_operations.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': 'b05474ea1349b47dbe0a9b68cf4240fd1cfdb8bb8ea201286e469f1d861e113e'},
    # px/py_cert/scripts/pre_cert_validator_locked.py
    # rationale: automation and stage configs are opened with default read mode only; no write surface exists in the module
    'px/py_cert/scripts/pre_cert_validator_locked.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '1b505a50a7a1bc26d5d943885a9db7123ad5d00816b179b8085b665a587c176d'},
    # runtime/airllm_runtime.py
    # rationale: the flagged open is an HTTP health GET through the provider opener; no local write surface
    'runtime/airllm_runtime.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '173f1ed72c5fc1e25b5168a1fa131ac46d97c63278d138a15b4fef4159b32caf'},
    # runtime/archive_io.py
    # rationale: tarfile is opened read-only (mode r:) for validation; link checks are read-only
    'runtime/archive_io.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '8c631d02d76b72897e90bb108e31aa7da5224449e38abbbd623b77d955a24c62'},
    # runtime/containment_invariants.py
    # rationale: invariant checks create a TemporaryDirectory that is reclaimed on scope exit
    'runtime/containment_invariants.py': {'classification': 'exempt', 'reason': 'owned_ephemeral_reclamation', 'sha256': 'f7892bac556d16f21c811ee4b5bf17476e1033116667f5832943c122a195be08'},
    # runtime/data_subject_records.py
    # rationale: data subject record validation and classification only; no write surface
    'runtime/data_subject_records.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '57f6e882e37604f5bb9a5a22fa9eac10abab42c91475cc30b81e72b6c29eb5da'},
    # runtime/dependency_audit.py
    # rationale: single read-mode open of the dependency file; analysis only
    'runtime/dependency_audit.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '40b85570219ca06f2350b71fec845618d042baa548a3e5db896818e58d5decab'},
    # runtime/gremlin/containment.py
    # rationale: containment deviation packages are written inside the gremlin custody package root
    # runtime/hash_utils.py
    # rationale: file_sha256 opens read mode rb only; no write surface
    'runtime/hash_utils.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'a86b6416c06b38061b3df01ae9f52175c20468cac57e05af9445e2269400bcc4'},
    # runtime/host_boundaries.py
    # rationale: read-mode rb open only; boundary computation is pure
    'runtime/host_boundaries.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'e92c030d39b33f92a1e0cc8c8cba2bb68332da9d324ed9ed32ac3dca72387c47'},
    # runtime/input_files.py
    # rationale: both open calls are read mode rb with identity recheck; never writes
    'runtime/input_files.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '195be373e33e2117a7405da4b1995a19f60264d262e12154b82cb2c5f014de3d'},
    # runtime/isolated_sandbox.py
    # rationale: sandbox policy load opens read mode rb; symlink checks are read-only
    # runtime/iterative_subgraph.py
    # rationale: pure graph iteration computation; no write surface
    'runtime/iterative_subgraph.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': 'acb2a76571aaf558f64697415645f57945dfeff053c727a3caf67373a0281069'},
    # runtime/json_io.py
    # rationale: read_bounded_bytes opens read mode rb; decode/encode only
    'runtime/json_io.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '99e293f70e8624e3878d4c5017e5322eaf850a4904a4b76c57a8e264e95e8091'},
    # runtime/member_execution.py
    # rationale: member execution planning and result validation only; no write surface
    # runtime/model_attachment.py
    # rationale: read-mode rb open only; attachment validation is pure
    'runtime/model_attachment.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '81e3c9762843dc755c96d8e0f9b30738cb33a9ca8e45ac473efae76558dc0614'},
    # runtime/personal_record_store.py
    # rationale: atomic record writes go to the caller-provided record store path via os.replace of a prepared temp file
    # runtime/release_process_custody.py
    # rationale: stage log directory and log file are created at the caller-configured path with exclusive mode
    # runtime/release_repository_context.py
    # rationale: archive and bundle reads use read mode rb; context extraction is read-only
    # runtime/remote_member_execution.py
    # rationale: remote member execution coordination only; no write surface
    'runtime/remote_member_execution.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '655fc770b13bc23565bfb6b45f6726b3de75133c2b4ca57ccde557c7aa773663'},
    # runtime/remote_provider_adapters.py
    # rationale: transport seam: pinned HTTPS transport with verified TLS hostname and approved pins; no local filesystem write
    'runtime/remote_provider_adapters.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '2166b0f0365481cac01ccd72496fbfd4b2874b7394f76c5149370ffe7d5cdaad'},
    # runtime/remote_provider_profiles.py
    # rationale: URL parsing and profile validation only; urllib.parse is pure
    # runtime/remote_service_protocols.py
    # rationale: protocol schema validation only; no write surface
    # runtime/semantic_code_document.py
    # rationale: read-mode rb open only; document extraction is pure
    'runtime/semantic_code_document.py': {'classification': 'exempt', 'reason': 'read_only_probe', 'sha256': '4bdeee6d09650ac7fd05b0b5b2a85208c8f9a3dd5533afaf7cc14bd7b55d7aa0'},
    # runtime/semantic_code_service.py
    # rationale: LSP sessions are opened at the caller-declared workspace root; writes occur only when the caller enables them
    # runtime/semantic_lsp_transport.py
    # rationale: framed LSP messages are written to the caller-provided transport stream
    # runtime/semantic_surfaces.py
    # rationale: all four open calls are read mode rb; census and mapping are read-only
    # runtime/studio_session_worker.py
    # rationale: worker writes only its run-scoped session payloads and cleanup record under the assigned session state root
    # scripts/attest_operational_card_evidence.py
    # rationale: evidence attestations are written to the caller-declared ledger path
    'scripts/attest_operational_card_evidence.py': {'classification': 'exempt', 'reason': 'declared_output_target', 'sha256': '425ac1116b5c9cd19a5c461a4b280c1f1e2c74f08e77e38ec61436f789e3d8d3'},
    # scripts/audit_source_archive.py
    # rationale: audit archive and extraction workspace are created within a bounded temp/cleanup root and reclaimed after the audit
    # scripts/audit_validations_tree.py
    # rationale: manifest and summary are written to caller-declared output paths with exclusive mode
    # scripts/build_pxos102_automation_config.py
    # rationale: automation config is written to the caller-declared output path
    # scripts/build_pxos103_automation_config.py
    # rationale: automation config is written to the caller-declared output path
    'runtime/confined_output.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e29379ea12beeff8b72cae0a2d3922e1fbf1b2737625d75d9e47ed83568f68b0',
        'target_origin': ['caller_parameter:path'],
    },
    'runtime/secure_publish.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e9de12bcad2806f7d848d2da378be77634ea77e3da1171685bb8d9929af6e78c',
        'target_origin': ['caller_parameter:path'],
    },
}


# --- PX-OS-1067 declared_output_target reconciliation overlay ---
# A reviewed overlay, not a second effect owner. Each entry is the output of
# policies/declared-output-target.json predicate declared_output_target/2 over
# the producer's live effect surface, pinned to the exact bytes judged; any
# drift returns None. Precedence is decided before the generated table is
# consulted, so a stale `declared_output_target` label cannot re-promote a
# producer the predicate rejected.
#
# The committed table carries no reconciled overlay; it is declared here.
DECLARED_OUTPUT_TARGET_RECONCILED: dict[str, dict] = {}
DECLARED_OUTPUT_PRECEDENCE: frozenset[str] = frozenset()
# Which audit decided each producer. A later batch supersedes an earlier verdict,
# and the reconciliation tests read this to merge the audits in the same order.
DECLARED_OUTPUT_AUDIT_SOURCE: dict[str, str] = {}

DECLARED_OUTPUT_TARGET_RECONCILED.update({
    # --- batch 0 (day1-declared-output-target-reconciliation.json) ---
    '.px/skills/audit-source-capabilities/scripts/build_manifest_recovery_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ccf61fac8839b9336aa9cb4b5708df62bba18fdefded9b05c5699a43eb8dc1ab',
        'target_origin': ['caller_parameter:csv_path', 'caller_parameter:markdown_path'],
    },
    'runtime/agent_handoff.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e83a8654d49d27fff803acb646ef55436839aa5127ac514b8aafce6c154e64f8',
        'target_origin': ['caller_parameter:path'],
    },
    'runtime/event_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '07629381dbee6418c39f43862cc126198f612511cd2af1461152993f766824c2',
        'target_origin': ['caller_parameter:pending', 'caller_parameter:sequence'],
    },
    'runtime/knowledge_refinery.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a0e45057915f87295287fa4188e4cbd6602e571367c5e330c1ed8f75ddb2a918',
        'target_origin': ['caller_parameter:project'],
    },
    'runtime/memory_broker.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '149c3949c1a39d4f40cea4895029da769c11c8ce663640a28acc752d4ef4c066',
        'target_origin': ['caller_parameter:value'],
    },
    'runtime/nsai_knowledge.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3193e22d59e748cad88a0d2925290cca82c436bdd60b365ffa7578f69c236dca',
        'target_origin': ['caller_parameter:value'],
    },
    'runtime/project_revision_succession.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2f69a861ab41f85be62985a7c99b22a4c1bb0b45558aafe59be681a0a63bf7a3',
        'target_origin': ['caller_parameter:authorization', 'caller_parameter:value', 'governed_temp_region:directory'],
    },
    'runtime/provider_certification.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '175126df42cb4ecce760ebbca21254ff19c189d1944ccabacc666f185416a0ee',
        'target_origin': ['caller_parameter:config', 'caller_parameter:evidence_root'],
    },
    'runtime/session_context_guard.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e5aed67f48f7dfee2fa41f0d3e9b250ab8f34a46437b85fc181fbf2571528d5b',
        'target_origin': ['caller_parameter:current'],
    },
    'runtime/trusted_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c76a163e3ce753553dbd01e11a60f93598fe3acf2f91c73ab5daa8f5f2c27558',
        'target_origin': ['caller_parameter:record', 'caller_parameter:signature_path', 'governed_temp_region:directory'],
    },
    # --- batch 1 (day1-batch1-skills-predicate.json) ---
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_repo_mapper.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b632cc5ff026314da7a44af842bbeb7901b3fa4eeb36e74692e48c1a7d41590c',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/audit-incomplete-implementations/scripts/audit_incomplete.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'af6dd9609c028d1fdefd97a3517f025e238c53ee660faaf8ef5ec383625326e6',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/audit-incomplete-implementations/scripts/reconcile_incomplete_findings.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c3e7f40cea1461e0e2a85a61f12ebcc51dce03045d3e0b3e51831ef4aaf295e9',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/certify_declared_suite_reconstruction.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'cb5860b061f1796229479f7ea16692317cb2ecf6d5adbb4f5926eb33a9c7769d',
        'target_origin': ['caller_parameter:path', 'governed_temp_region:temporary'],
    },
    '.px/skills/audit-source-capabilities/scripts/reconcile_classified_assets.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ec5890bab006433fd8fef44005ca0bd323d68e9ace70fb5405454bf2a82e3bf0',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/reconcile_mechanism_records.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3842f186f1e0e64d57aff4a4bb5cabde54d246e37855ae733bef424ed74e593a',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/reconcile_skill_identities.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9732f74fe65c5519d690708421dc7c1c2ed577cb774ac58b5a18a9bc284a7dea',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/reconcile_source_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '33d4eba261e46a64f0b9114e5c0b6296721ba54910ad8d2b03e14a9f2c4e99a8',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/reconcile_staged_capabilities.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6477235ee7c24ae736a8b819f5eb76a94fe31fda4e931cf9f4d9a099229b982d',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/audit-source-capabilities/scripts/validate_planning_card_coverage.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4a4b675a7a062fad71ea48f033ffdc8b5e1516ea1f26bb359a2602c1bc3c834b',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/data-sort-dry-run-picker/scripts/sort_picker.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5b10c6ea0a34269e9f67bc562432c7d1fdc912b109859e59725a91d2c10611ae',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    '.px/skills/dynamic-service-discovery/scripts/audit_service_discovery.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0cdd729e93b3140e8736c480aa57bf6354c399f552a84c11177e2d550b6aaf58',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/enforce-source-import-boundaries/scripts/audit_import_boundaries.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8a4c66fe6baee5a038eaca720f0e4131d5223a4961b4ea3d3e5fa896319fc49a',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/engineer-verification-lab/scripts/authoritative_mutation_operator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5723233514a82fa336f4c0edafbe8ea5407649a859423a620023ec39c2b63bdf',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/evaluate-retrieval-readiness/scripts/evaluate_retrieval_strategy.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3fa94adf83b50f7aefe4f6d3568c3e3c708f3be6536aaed832ee707750fd3b68',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/govern-operating-kernel/scripts/authoritative_evidence_bundle.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a15acdf1092fdf3c901a3fb8b66b73eceed28a5e57ab4462a2c700abd17b2a5e',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/govern-operating-kernel/scripts/authoritative_skill_compiler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f9f21f38f5e4d0b623e9752c43dc3c726dfcad1faccac8ff2f8b2ab5ba14126e',
        'target_origin': ['caller_parameter:argparse_output:--out', 'caller_parameter:value'],
    },
    '.px/skills/govern-runtime-protocol-deployment/scripts/authoritative_openapi_tool_importer.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd7f2e9dbf793c8f224811ceb3a4395af6e0898a5d6c30c186cba1b9771a70c81',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/inspect-llm-architecture/scripts/inspect_llm_architecture.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c1e21ebdc617132eb085b73bebde716b221a6d79605b176fa108b33985739c43',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/manage-revocable-certification/scripts/authoritative_certification_aggregator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8e40567f7b058f51d63c93d714b3066d6180996c2a9ef62a2bc8b74a05fd7698',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/manage-revocable-certification/scripts/authoritative_manifest_reconciler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1ec0a56f0fea77f4125807563fe31cdcc865259bb6e2ff9f0381a5b1e2f9e2f4',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_replay_bundle.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e0205ab47fa71037cddd13bf6792be9ad33be5fcd3fcdf1458e64673f1d15485',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/orchestrate-security-validation/scripts/aggregate_security_findings.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1f8612ea4c946a6474a83b66d8810d697c4b024ca98280ccab622957565b2276',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/plan-local-model-deployment/scripts/plan_local_model_deployment.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9490bf32ffbc9be28bf35bffead99671a835b072035bb6f49bcb693d46dc9c85',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_ai_bom.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5ffa673f0d3de176f98519b4e2a42ce109811eba27d2bb3eb967c66400f5f70e',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_provenance_generator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '00344fd741182a287eaeadb0a6596eb64bfe0dfe425b952dd407e00770c28587',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sandbox_profile.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1369dead1fda555e5ba2006c26520d8b1c6970478d7e84662a90416e27fe4977',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sbom_lite.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '107bab1cec222224a0c88a3502504da8d9de859486713bfaec1347ce1b4b7432',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_secret_scanner.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aebec1f2a95d7a31484dd9a6e6968a2c24d5e5c7b89e0cdc15c5092a29b070ab',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    # --- batch 2 (day1-batch2-scripts-predicate.json) ---
    'scripts/benchmark_airllm_modes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '82650ef3de4cab4b0fe63b763bd1cd36272ee9d8401bb6b530d5e739f65bf15e',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/benchmark_retrieval_pipeline.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'db08b909cea30b03102c024d8a53107179ebf9d5ff61ef8f81276b48039f5c76',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/build_admission_queue.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '150566655c9d5db0f1c877dfa4f34d4f66da60af4fb74c54382f135fbe2da718',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    'scripts/build_declared_suite_template_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '09dcd2b99fb0f0e680a45bb2d9d88096d3684e9fee4055fc3f951604b18b0a0c',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/build_domain_tool_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'faf69573ff6402c27d7ed3cf4c32388a4a30636c8e542e3f4fa5256788bbd864',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/build_external_candidate_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7ecfcd85848efee74da01829dd9e20720b9902ebd4bbd07bf0973634f297413b',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/build_installed_host_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '97de099ed10f435581bbccf1cdbefc9a5d84cff698cc9c83753160e308a2f558',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/build_installed_probe_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aa73cb9a65e712af69199a40a5f5c9cce3c462d52df3f5905c049a853a00c4aa',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/build_release_artifacts.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b603f28e9075170cbf65b859f613fab602fa419cb6c3b7f78761e78c0bde92df',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/build_specialty_map.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '053391feffef029360403fc52e8f616bca2fcc009bd6d7f84c23dc8214c3b0e6',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    'scripts/catalog_corpus.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '37dc5d9d6647f8bb739c9fd820d60a48dcb6fb7aa95834e8785c6d659104cc53',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },
    'scripts/certify_capability_queries.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'de1088840f2b8aa3799949e858fbc22bb56927c9e0a60e380398c7de1dfba469',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/classify/build_review_clusters.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6c559c5ad604c644559631f28c1ede9dcab01e4825b35cf079528822065c7de3',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/classify/classify_assets.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7779c3546ae9a351981267fbb72707d55e3486fefe5401e186a33d6bc3239d7a',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/deduplicate/cluster_near_duplicates.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '558694adf6c191702f6f3dff59f56c30ab4f46879207adbf2dd65ad1d8bf1b4f',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/deduplicate/hash_exact_duplicates.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7909085fee9daf6201256cf8a4247028920e0d1dadba5796f25c1781f3d6a2e5',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/inventory/build_partition_campaign_report.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '543d134ede5fd70756a1f51f671ba123d0f643ead8f1169f71fd5c01f9a6378c',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/inventory/diff_source_set.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '18c7ba5729345e0b74302b0acb1dd3092fcab8be8585c45e448ad35812714fb1',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    'scripts/inventory/freeze_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2cdd46ebe6c65a5f916fd4e86577456cdea44d9b327735857955f2e103bbd921',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },
    'scripts/package_release_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3daea63b86fc3b40281eb3b963eca0ff708ac20d4b3e73f87c4d55bd43323207',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/pipeline_common.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f18392f09841ffa9ece34c892e63f8724035d839c52ad6af65c03b8970d1159b',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/quarantine_paths.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8ba532f28786e98191d92814eab1cb5fdb4ea7dfb3df368e166a4aed47bd6d31',
        'target_origin': ['caller_parameter:manifest'],
    },
    'scripts/reconcile_declared_owner_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '42df19d4ccce6339757ca041c5adb8c6e4225259f239268d7d38e727852d8f7a',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/reconcile_project_stream_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '00ea1850474654334e9b44c12420aa15deb91e0e56cc46d816e65f3a46d06d2a',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/rollout/compare_trees.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '18a17842e667ee092e0a8795d66e7c8e4550da2f09829c76062abee6e497bd03',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/rollout/integration_plan.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4d38e05afdd6673af5b829ba7880c12156b1bb579e5102ba5eafde74f8841ab5',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },
    'scripts/run_release_candidate_dry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e4bbe3a2c14d245847c9e0944a526b451e7ad796bd705e0d1f48d1345e66be92',
        'target_origin': ['caller_parameter:command'],
    },
    'scripts/run_release_fault_campaign.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '26d042b0a1c51f8404323993115ed2f0bc4ed3afb3701852fed8378c9744218d',
        'target_origin': ['caller_parameter:output'],
    },
    'scripts/sanitize_host_bound_cleanup_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4935de8930a9c980ed79fe36e248cfafdb7b3583cf8eb29e5c16063797ccf2bf',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/verify_evidence_custody.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a76dcb0574c1b5e30bbc090fec715f7820e4dee7bf0317e2d0837ac28094b40d',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/verify_repair_operations.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b05474ea1349b47dbe0a9b68cf4240fd1cfdb8bb8ea201286e469f1d861e113e',
        'target_origin': ['caller_parameter:path'],
    },
    # PX-OS-1067 reconciliation 2026-11-21: entries whose audit verdict is no
    # longer 'qualified' were removed; entries still qualified by a fresh run of the
    # canonical predicate (runtime/declared_output_target.evaluate) on their CURRENT
    # bytes were re-pinned to those bytes with the fresh origins. Three further rows
    # (build_reclamation_learning_promotion, build_external_requirement_disposition,
    # plan_behavior_skill_admission) carry audit rows whose verdict is 'unresolved' in
    # the current merged audit image; they were removed from the overlay and remain in
    # DECLARED_OUTPUT_PRECEDENCE, so they stay withheld, not re-promoted.
    #
    # The three rows below were audited `qualified` by the declared-output-target
    # predicate but had drifted from their pinned bytes. A fresh run of the canonical
    # predicate on the CURRENT bytes qualified them again, so they are re-pinned to the
    # exact bytes it judged, with the origins that run recorded.
    'runtime/cognitive_assurance.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '41db58d379d522359e6daf9ab7c7a6a0927117e6d3a3905d7b427e7c96684fc0',
        'target_origin': ['caller_parameter:event_type'],
    },
    'scripts/inventory/merge_inventory_partitions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '29808e90511cb67c7e6ef8ac34f5f075e6f38b781b8776d9505849e256283f7f',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/reconcile_commissioned_skill_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6f4ecf35b40fcd6f65ad6f9c84e7ae8ab8cee2db8a0e2aae61afc474575b2e31',
        'target_origin': ['caller_parameter:root'],
    },

    'runtime/capability_scheduler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a40dd88abe4c46715eecdcf55f6de8e58dad26600c355738a1c1d5e2612922de',
        'target_origin': ['caller_parameter:task'],
    },
    'runtime/vscode_model_bridge.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1098117825f8d9371dbed937b387723e7eff0c33d58afc2421c1f965e714f690',
        'target_origin': ['caller_parameter:payload'],
    },
    'scripts/attest_operational_card_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '425ac1116b5c9cd19a5c461a4b280c1f1e2c74f08e77e38ec61436f789e3d8d3',
        'target_origin': ['caller_parameter:root'],
    },
    'scripts/validate_certification_pipeline.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'fb838903e6dafac2d305585e720710544ba17d12f68d1738925ee29a7848d83f',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/build_release_successor_configs.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9e47cd78808f54158a8965fa82fb95e8553de77435ac3c483b90ffcb03e2037b',
        'target_origin': ['caller_parameter:path'],
    },
    'scripts/cleanup_python_caches.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b03ff51ddffe5b30ff02b0df67523a550e96af60e38d193f3dc5b46314653631',
        'target_origin': ['caller_parameter:path'],
    },
})
DECLARED_OUTPUT_AUDIT_SOURCE.update({
    # --- batch 0 ---
    '.px/skills/audit-source-capabilities/scripts/build_manifest_recovery_ledger.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/agent_handoff.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/capability_scheduler.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/cognitive_assurance.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/event_ledger.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/knowledge_refinery.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/memory_broker.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/nsai_knowledge.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/project_revision_succession.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/provider_certification.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/session_context_guard.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/trusted_evidence.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/vscode_model_bridge.py': 'day1-declared-output-target-reconciliation.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_deterministic_archive.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/agent_runtime.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/capability_routing.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/cli.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/completion_controls.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/contracts.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/coverage_assurance.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/execution_placement.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/gremlin/admin.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/gremlin/containment.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/gremlin/deviation.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/gremlin/recovery_verifier_console.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/isolated_sandbox.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/knowledge_foundry.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/librarian_answer.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/llama_cpp_capabilities.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/member_execution.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/memory_intelligence.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/memory_vault.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/model_protocol_translate.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/personal_record_store.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/plan_registry.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/process_supervisor.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/project_control_plane.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/project_intelligence.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/provider_gateway.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/recovery.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_artifacts.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_campaign.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_certification.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_preflight.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_process_custody.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/release_repository_context.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/remote_provider_profiles.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/remote_service_protocols.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/retrieval_generation.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_authored_sources.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_code_service.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_entity.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_lsp_transport.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_prefreeze_census.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/semantic_surfaces.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/source_boundary.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/source_freeze.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/studio_api.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/studio_session_worker.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/studio_worker_launch.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/test_profiles.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/test_runner.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/tie_experience.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/tool_intake.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/transcript_analysis.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/usage_memory.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/verification_inputs.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/workflow_studio.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/world_state.py': 'day1-declared-output-target-reconciliation.json',
    'runtime/yaml_subject_files.py': 'day1-declared-output-target-reconciliation.json',
    'scripts/split_operational_aggregate_cards.py': 'day1-declared-output-target-reconciliation.json',
    # --- batch 1 ---
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_repo_mapper.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-incomplete-implementations/scripts/audit_incomplete.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-incomplete-implementations/scripts/reconcile_incomplete_findings.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/certify_declared_suite_reconstruction.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/reconcile_classified_assets.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/reconcile_mechanism_records.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/reconcile_skill_identities.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/reconcile_source_inventory.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/reconcile_staged_capabilities.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/validate_planning_card_coverage.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/data-sort-dry-run-picker/scripts/sort_picker.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/dynamic-service-discovery/scripts/audit_service_discovery.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/enforce-source-import-boundaries/scripts/audit_import_boundaries.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/engineer-verification-lab/scripts/authoritative_mutation_operator.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/evaluate-retrieval-readiness/scripts/evaluate_retrieval_strategy.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-operating-kernel/scripts/authoritative_evidence_bundle.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-operating-kernel/scripts/authoritative_skill_compiler.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-runtime-protocol-deployment/scripts/authoritative_openapi_tool_importer.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/inspect-llm-architecture/scripts/inspect_llm_architecture.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/manage-revocable-certification/scripts/authoritative_certification_aggregator.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/manage-revocable-certification/scripts/authoritative_manifest_reconciler.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_replay_bundle.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/orchestrate-security-validation/scripts/aggregate_security_findings.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/plan-local-model-deployment/scripts/plan_local_model_deployment.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_ai_bom.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_provenance_generator.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sandbox_profile.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sbom_lite.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_secret_scanner.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_agents_md_generator.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_patch_scope_guard.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_reproduction_scaffold.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/audit_source_capabilities.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/audit-source-capabilities/scripts/build_declared_suite_reconstruction.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-operating-kernel/scripts/authoritative_capability_router.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-operating-kernel/scripts/authoritative_claim_ledger.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-operating-kernel/scripts/authoritative_durable_state.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/govern-runtime-protocol-deployment/scripts/authoritative_hardware_probe.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_scoped_memory.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_trace_recorder.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/repair-corrupted-text/scripts/repair_text.py': 'day1-batch1-skills-predicate.json',
    '.px/skills/validate-engineering-outcomes/scripts/audit_bootstrap.py': 'day1-batch1-skills-predicate.json',
    # --- batch 2 ---
    'scripts/benchmark_airllm_modes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/benchmark_retrieval_pipeline.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_admission_queue.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_declared_suite_template_projections.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_domain_tool_projections.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_external_candidate_registry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_installed_host_control_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_installed_probe_control_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_release_artifacts.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_specialty_map.py': 'day1-batch2-scripts-predicate.json',
    'scripts/catalog_corpus.py': 'day1-batch2-scripts-predicate.json',
    'scripts/certify_capability_queries.py': 'day1-batch2-scripts-predicate.json',
    'scripts/classify/build_review_clusters.py': 'day1-batch2-scripts-predicate.json',
    'scripts/classify/classify_assets.py': 'day1-batch2-scripts-predicate.json',
    'scripts/deduplicate/cluster_near_duplicates.py': 'day1-batch2-scripts-predicate.json',
    'scripts/deduplicate/hash_exact_duplicates.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/build_partition_campaign_report.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/diff_source_set.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/freeze_tree.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/merge_inventory_partitions.py': 'day1-batch2-scripts-predicate.json',
    'scripts/package_release_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/pipeline_common.py': 'day1-batch2-scripts-predicate.json',
    'scripts/quarantine_paths.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_commissioned_skill_registry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_declared_owner_hashes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_project_stream_registry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/rollout/compare_trees.py': 'day1-batch2-scripts-predicate.json',
    'scripts/rollout/integration_plan.py': 'day1-batch2-scripts-predicate.json',
    'scripts/run_release_candidate_dry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/run_release_fault_campaign.py': 'day1-batch2-scripts-predicate.json',
    'scripts/sanitize_host_bound_cleanup_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/validate_certification_pipeline.py': 'day1-batch2-scripts-predicate.json',
    'scripts/verify_evidence_custody.py': 'day1-batch2-scripts-predicate.json',
    'scripts/verify_repair_operations.py': 'day1-batch2-scripts-predicate.json',
    'scripts/admit_semantic_ownership.py': 'day1-batch2-scripts-predicate.json',
    'scripts/archive_committed_wal.py': 'day1-batch2-scripts-predicate.json',
    'scripts/archive_project_map_history.py': 'day1-batch2-scripts-predicate.json',
    'scripts/assemble_operational_control_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/attest_operational_card_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/audit_sanitization.py': 'day1-batch2-scripts-predicate.json',
    'scripts/audit_source_archive.py': 'day1-batch2-scripts-predicate.json',
    'scripts/audit_validations_tree.py': 'day1-batch2-scripts-predicate.json',
    'scripts/benchmark_local_models.py': 'day1-batch2-scripts-predicate.json',
    'scripts/benchmark_model_routes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/benchmark_operational_gap_ledger.py': 'day1-batch2-scripts-predicate.json',
    'scripts/bootstrap_operational_gap_ledger.py': 'day1-batch2-scripts-predicate.json',
    'scripts/bootstrap_usage_memory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_agency_agent_graph.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_artifact_reachability.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_claims.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_cognitive_index.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_completion_status.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_contract_ownership_registry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_cybersecurity_provider_registry.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_effect_surface_ownership.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_historical_external_references.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_integration_disposition.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_operation_health_snapshot.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_operational_control_proof_matrix.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_profile_projections.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_provider_route_index.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_pxos102_automation_config.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_pxos103_automation_config.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_python_dependency_ownership.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_python_surface_ownership.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_reclamation_learning_promotion.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_registry_envelope_inventory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_release_successor_configs.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_semantic_capability_index.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_test_group_index.py': 'day1-batch2-scripts-predicate.json',
    'scripts/build_typed_operational_surface_inventory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/certify_local_model_profiles.py': 'day1-batch2-scripts-predicate.json',
    'scripts/clean_source_export.py': 'day1-batch2-scripts-predicate.json',
    'scripts/cleanup_python_caches.py': 'day1-batch2-scripts-predicate.json',
    'scripts/close_out_gap_dispositions.py': 'day1-batch2-scripts-predicate.json',
    'scripts/declare_plan_corpus_count_owners.py': 'day1-batch2-scripts-predicate.json',
    'scripts/extract_structured_text.py': 'day1-batch2-scripts-predicate.json',
    'scripts/fix_boundary_rule_matching.py': 'day1-batch2-scripts-predicate.json',
    'scripts/generated_dependency_graph.py': 'day1-batch2-scripts-predicate.json',
    'scripts/import_adversarial_reaudit.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/build_archive_inventory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/build_file_inventory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory/rehash_inventory_partitions.py': 'day1-batch2-scripts-predicate.json',
    'scripts/inventory_repair_reconciliation.py': 'day1-batch2-scripts-predicate.json',
    'scripts/map_archives.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migrate_px_skills.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migrate_resource_ledger.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migrate_resource_storage_v3.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migration/admit_capability_mining_skills.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migration/build_external_requirement_disposition.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migration/extract_behavior_contracts.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migration/plan_behavior_skill_admission.py': 'day1-batch2-scripts-predicate.json',
    'scripts/migration/sync_skill_packaging.py': 'day1-batch2-scripts-predicate.json',
    'scripts/normalize_contract_ids.py': 'day1-batch2-scripts-predicate.json',
    'scripts/phase0_inventory.py': 'day1-batch2-scripts-predicate.json',
    'scripts/pre_candidate_hygiene.py': 'day1-batch2-scripts-predicate.json',
    'scripts/probe_native_job_containment.py': 'day1-batch2-scripts-predicate.json',
    'scripts/prove_envelope_count_invariant.py': 'day1-batch2-scripts-predicate.json',
    'scripts/px_install.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_active_capability_hashes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_capability_map.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_cohesion_cards.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_declared_tool_hashes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_live_walk_reports.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_nested_skill_source_hashes.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_punch_card_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_reference_candidate_admission.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_skill_contract_links.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_skill_lifecycle_states.py': 'day1-batch2-scripts-predicate.json',
    'scripts/reconcile_unverified_operational_controls.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_custody_correction.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_gap_0008_provenance.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_gap_completion_evidence.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_gap_completion_evidence_2.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_gap_dispositions.py': 'day1-batch2-scripts-predicate.json',
    'scripts/record_recovery_round.py': 'day1-batch2-scripts-predicate.json',
    'scripts/regenerate_projections.py': 'day1-batch2-scripts-predicate.json',
    'scripts/run_installed_operational_owner.py': 'day1-batch2-scripts-predicate.json',
    'scripts/run_release_candidate.py': 'day1-batch2-scripts-predicate.json',
    'scripts/run_release_stage_owner.py': 'day1-batch2-scripts-predicate.json',
    'scripts/sanitize_tree.py': 'day1-batch2-scripts-predicate.json',
    'scripts/split_gap_0010.py': 'day1-batch2-scripts-predicate.json',
    'scripts/verify_release_publication.py': 'day1-batch2-scripts-predicate.json',
})
DECLARED_OUTPUT_PRECEDENCE = DECLARED_OUTPUT_PRECEDENCE | frozenset({
    # --- batch 0 (day1-declared-output-target-reconciliation.json) ---
    '.px/skills/secure-agent-supply-chain/scripts/authoritative_deterministic_archive.py',
    'runtime/agent_runtime.py',
    'runtime/capability_routing.py',
    'runtime/cli.py',
    'runtime/completion_controls.py',
    'runtime/contracts.py',
    'runtime/coverage_assurance.py',
    'runtime/execution_placement.py',
    'runtime/gremlin/admin.py',
    'runtime/gremlin/containment.py',
    'runtime/gremlin/deviation.py',
    'runtime/gremlin/recovery_verifier_console.py',
    'runtime/isolated_sandbox.py',
    'runtime/knowledge_foundry.py',
    'runtime/librarian_answer.py',
    'runtime/llama_cpp_capabilities.py',
    'runtime/member_execution.py',
    'runtime/memory_intelligence.py',
    'runtime/memory_vault.py',
    'runtime/model_protocol_translate.py',
    'runtime/personal_record_store.py',
    'runtime/plan_registry.py',
    'runtime/process_supervisor.py',
    'runtime/project_control_plane.py',
    'runtime/project_intelligence.py',
    'runtime/provider_gateway.py',
    'runtime/recovery.py',
    'runtime/release_artifacts.py',
    'runtime/release_campaign.py',
    'runtime/release_certification.py',
    'runtime/release_preflight.py',
    'runtime/release_process_custody.py',
    'runtime/release_repository_context.py',
    'runtime/remote_provider_profiles.py',
    'runtime/remote_service_protocols.py',
    'runtime/retrieval_generation.py',
    'runtime/semantic_authored_sources.py',
    'runtime/semantic_code_service.py',
    'runtime/semantic_entity.py',
    'runtime/semantic_lsp_transport.py',
    'runtime/semantic_prefreeze_census.py',
    'runtime/semantic_surfaces.py',
    'runtime/source_boundary.py',
    'runtime/source_freeze.py',
    'runtime/studio_api.py',
    'runtime/studio_session_worker.py',
    'runtime/studio_worker_launch.py',
    'runtime/test_profiles.py',
    'runtime/test_runner.py',
    'runtime/tie_experience.py',
    'runtime/tool_intake.py',
    'runtime/transcript_analysis.py',
    'runtime/usage_memory.py',
    'runtime/verification_inputs.py',
    'runtime/workflow_studio.py',
    'runtime/world_state.py',
    'runtime/yaml_subject_files.py',
    'scripts/split_operational_aggregate_cards.py',
    # --- batch 1 (day1-batch1-skills-predicate.json) ---
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_agents_md_generator.py',
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_patch_scope_guard.py',
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_reproduction_scaffold.py',
    '.px/skills/audit-source-capabilities/scripts/audit_source_capabilities.py',
    '.px/skills/audit-source-capabilities/scripts/build_declared_suite_reconstruction.py',
    '.px/skills/govern-operating-kernel/scripts/authoritative_capability_router.py',
    '.px/skills/govern-operating-kernel/scripts/authoritative_claim_ledger.py',
    '.px/skills/govern-operating-kernel/scripts/authoritative_durable_state.py',
    '.px/skills/govern-runtime-protocol-deployment/scripts/authoritative_hardware_probe.py',
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_scoped_memory.py',
    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_trace_recorder.py',
    '.px/skills/repair-corrupted-text/scripts/repair_text.py',
    '.px/skills/validate-engineering-outcomes/scripts/audit_bootstrap.py',
    # --- batch 2 (day1-batch2-scripts-predicate.json) ---
    'scripts/admit_semantic_ownership.py',
    'scripts/archive_committed_wal.py',
    'scripts/archive_project_map_history.py',
    'scripts/assemble_operational_control_evidence.py',
    'scripts/audit_sanitization.py',
    'scripts/audit_source_archive.py',
    'scripts/audit_validations_tree.py',
    'scripts/benchmark_model_routes.py',
    'scripts/benchmark_operational_gap_ledger.py',
    'scripts/bootstrap_operational_gap_ledger.py',
    'scripts/bootstrap_usage_memory.py',
    'scripts/build_agency_agent_graph.py',
    'scripts/build_artifact_reachability.py',
    'scripts/build_claims.py',
    'scripts/build_cognitive_index.py',
    'scripts/build_completion_status.py',
    'scripts/build_contract_ownership_registry.py',
    'scripts/build_cybersecurity_provider_registry.py',
    'scripts/build_effect_surface_ownership.py',
    'scripts/build_historical_external_references.py',
    'scripts/build_integration_disposition.py',
    'scripts/build_operation_health_snapshot.py',
    'scripts/build_operational_control_proof_matrix.py',
    'scripts/build_profile_projections.py',
    'scripts/build_provider_route_index.py',
    'scripts/build_pxos102_automation_config.py',
    'scripts/build_pxos103_automation_config.py',
    'scripts/build_python_dependency_ownership.py',
    'scripts/build_python_surface_ownership.py',
    'scripts/build_reclamation_learning_promotion.py',
    'scripts/build_registry_envelope_inventory.py',
    'scripts/build_semantic_capability_index.py',
    'scripts/build_test_group_index.py',
    'scripts/build_typed_operational_surface_inventory.py',
    'scripts/clean_source_export.py',
    'scripts/close_out_gap_dispositions.py',
    'scripts/declare_plan_corpus_count_owners.py',
    'scripts/extract_structured_text.py',
    'scripts/fix_boundary_rule_matching.py',
    'scripts/generated_dependency_graph.py',
    'scripts/import_adversarial_reaudit.py',
    'scripts/inventory/build_archive_inventory.py',
    'scripts/inventory/build_file_inventory.py',
    'scripts/inventory/rehash_inventory_partitions.py',
    'scripts/inventory_repair_reconciliation.py',
    'scripts/map_archives.py',
    'scripts/migrate_px_skills.py',
    'scripts/migrate_resource_ledger.py',
    'scripts/migrate_resource_storage_v3.py',
    'scripts/migration/admit_capability_mining_skills.py',
    'scripts/migration/build_external_requirement_disposition.py',
    'scripts/migration/extract_behavior_contracts.py',
    'scripts/migration/plan_behavior_skill_admission.py',
    'scripts/migration/sync_skill_packaging.py',
    'scripts/normalize_contract_ids.py',
    'scripts/phase0_inventory.py',
    'scripts/pre_candidate_hygiene.py',
    'scripts/probe_native_job_containment.py',
    'scripts/prove_envelope_count_invariant.py',
    'scripts/px_install.py',
    'scripts/reconcile_active_capability_hashes.py',
    'scripts/reconcile_capability_map.py',
    'scripts/reconcile_cohesion_cards.py',
    'scripts/reconcile_declared_tool_hashes.py',
    'scripts/reconcile_live_walk_reports.py',
    'scripts/reconcile_nested_skill_source_hashes.py',
    'scripts/reconcile_punch_card_evidence.py',
    'scripts/reconcile_reference_candidate_admission.py',
    'scripts/reconcile_skill_contract_links.py',
    'scripts/reconcile_skill_lifecycle_states.py',
    'scripts/reconcile_unverified_operational_controls.py',
    'scripts/record_custody_correction.py',
    'scripts/record_gap_0008_provenance.py',
    'scripts/record_gap_completion_evidence.py',
    'scripts/record_gap_completion_evidence_2.py',
    'scripts/record_gap_dispositions.py',
    'scripts/record_recovery_round.py',
    'scripts/regenerate_projections.py',
    'scripts/run_installed_operational_owner.py',
    'scripts/run_release_candidate.py',
    'scripts/run_release_stage_owner.py',
    'scripts/sanitize_tree.py',
    'scripts/split_gap_0010.py',
    'scripts/verify_release_publication.py',
    'scripts/repair_operational_gap_ledger_delta.py',
    'scripts/report_custody_drift.py',
    'scripts/resolve_operational_gap_ledger_orphan.py',
})

# --- PX-OS-1067 owner-authorized pin reconciliation (decision 000000036823) ---
# Late-bound updates: every row below binds an individually reviewed classification
# to the exact bytes a row-level evidence record reviewed (or the current bytes the
# canonical predicate/AST analysis judged). A late update() keeps the reviewed dict
# single-sourced and idempotent under repeated imports.
REVIEWED_PRODUCER_CUSTODY.update({
    'runtime/agent_fleet_controls.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '95cb0d0e9130c6f92254d71d37faa083a1e5e6c2aaae720d0f9be384ea5687fc',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/airllm_runtime.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '173f1ed72c5fc1e25b5168a1fa131ac46d97c63278d138a15b4fef4159b32caf',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/capability_routing.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '1651e6b532ce785ea3982dc9648b675162fca2700902a90beb34c107ed1d61d3',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/cli.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '5b139e94e36f2b82f0755381e869d919ad06443e98d8067e7ca84298fb92f1ba',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/completion_controls.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': 'a6ec88f2ca858d460793af7d72c040e3c2c510685bff35eabc426222feb6500c',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/contracts.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '47ba42b38766c170dfa2072de422f58dce6fc3148214e7acad9bebe3f8496f19',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/coverage_assurance.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': 'eda4ce8844d3a78cc033444af81347600c008dd00de4365d42686c758019128e',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/evidence_custody.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '64137279f71d7a145bb1484693a989483aa39491a1f12690535dbe4932688010',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/execution_context.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '9c88b186c118de0dc8c3b75cd893aff344badfc529df65257abc0610cfb0b747',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/execution_placement.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '139e673e72702aa3d9bbbfe7e728f3b117c30a07bdba38e05d9116dd1ea70fc2',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/gremlin/containment.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2d1de885b038c890c773b954c0b4c1495d6a73ca8f73bf3d98436c3bf7104a11',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/isolated_sandbox.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '455ed98e1a28261902587442493c942f93597cb9d39836c20e7e40656c12021b',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/knowledge_foundry.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': '151f9dfa0ce25b4b1890192bf8caed2411c087d5abbcfea4e84a8538efcfb6dd',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/librarian_answer.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': '41288625c260372cda8ed6824ac8b4e20c0dde22cbe58c378d484def6f33a78f',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/llama_cpp_capabilities.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '5abf55d246788a1cdeb5b2ce60a32b7f229f56ab07004524a1dbad1831befde7',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/local_model_runtime.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '5cedaf478b258bd8db6976bcff5629d3d9c17560316e3eef95db66ca29e483a7',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/memory_intelligence.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '367751d48ad35c75885b8f7c5d05bc1ce6b5fc6bb01c595919eba2feb3990084',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/personal_record_store.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b9a0b70e1e515a59069ad74b44c75085d5d8774e7f84cebccd603217e2e38c33',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/process_supervisor.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '53bcabb997356f972db194edb7273157e4492036486f56c055f5dcb4965c0886',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/project_control_plane.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': '4c053d40ac4f36ec3d502c98526e527482d0adf042180c22f4c2feebcbfece4b',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/provider_gateway.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': 'e71f8e48bd7f73c5e3aff80f850ef2fc8467d2100b296d23e269394af4ba4fdc',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/recovery.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': 'ec5a18f01fc1b62ae46ab314b96638838aa2cec8f88d9880940224490448a732',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/release_boundary.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'eade364b6572b0076abe8263cfc39f74f90c1cc667c4077f8699f500b6fa79f9',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/release_distribution.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '1ac17249d6815a756f89ca8b8c8d33f973742141f24d6b4c4401b4eb93a2bc6e',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/release_repository_context.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '60f0168f75859af785bc7a0600335940b4b693852daf7e7ffb17d361752199eb',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/remote_service_protocols.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '7e00d913d198450db65368d3ac00bc8e94f4ad30e9674ed3695fbab1671ae682',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_authored_sources.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': 'aa9b8dad7d0faafd9f8e381c71a04cc6693014d65fe187f6f4bbc9ce7c3c994b',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_surfaces.py': {
        'classification': 'exempt',
        'reason': 'read_only_probe',
        'sha256': '0f296868cc9b12d71c420b79990b9a8e011e10639e9f1fab8722f663668f1bfc',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/skill_studio.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '2c79d422d65b681e82dc63f2fecd7883b685fae878c4fb4deb40930d20be3d8f',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/studio_api.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '4fb48c3cae636257f9465e6d5aff761022d6bd7db47f3ccb40fd2bd3ffdfba7d',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/studio_worker_launch.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '248f8611751fbb71603a82aa24accac4667c410ed3097e176e3d424337879001',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/test_profiles.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': '12a2d00a7a7df5e5be780b9e4707b519535c97d3ac8e9d3662d91093dc52c1e0',
        'target_origin': ['caller_parameter:path'],
        'evidence': '.tmp/093l-producer-review.json',
    },

    'runtime/test_runner.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '1b6a646addd0ef2dff56f5b75076666e0b1276d9119095d4632c5dee053eae00',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/transcript_analysis.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': '4b080482dc9e4d07efd90b796a3086f6d5582f7a73fe132bbb2e33c84c0d5287',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/verification_inputs.py': {
        'classification': 'leased',
        'reason': 'canonical_lease_intent_owner',
        'sha256': 'baaad2c39a9aa914c24b084e45503659bda79228b7a7c53334fdcc83dd8ba929',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/archive_committed_wal.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': 'c41bfda2466972dcc498a54847112e8bace44748b9c7c030df862295dbba9e7d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/archive_project_map_history.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '07b1f7065a27db041fb807cdef7fa3e86c6d5bb304f12d8f67df7502c4d55133',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/audit_sanitization.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd60f33698dab0e3f9553cc3e9d760501671b747f1c2db2c8f004bc454a200462',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/audit_source_archive.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '8c8c92f156c7e3b9fe237db1ff5ae161d90a22bbef0224047b6a72eeae9e9e53',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/benchmark_model_routes.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': 'b62932b240acf85532dd71702d7e0dd82539ef26e0b15b648920afd2f9be3af1',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/bootstrap_usage_memory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c938c8ab047f483394dfa2fc05b490ec3f819962e5a0cd8d7f7a45dc53edbe1d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_cognitive_index.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3afd648f95c5c8d4e85fb7149f83bc00069f4e5ca46febcb5e6414b3cd6fb291',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_python_dependency_ownership.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e49acddec8096874774839ccebd41f481189979708f134ce40c469d4693ad15f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/clean_source_export.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2c068cd26f5db3e465b5c2e433d57adf3613ff295b2dc8cef8a4ed1ac6c1bfb6',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/close_out_gap_dispositions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b176ac9e6982ed00d4dafc4cb8a212963d5857c15fb86e5b6eb59bdb9a85ee91',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/generated_dependency_graph.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3d7d07b3ead06c5af82c84da8b575c20b0c2c8f84871878f450f6a038cef4a7b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/import_adversarial_reaudit.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32014db808efd8cf01f09b250ddc5460f5efec8afe55fadca948d589865af034',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory/build_file_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b113a4c31bc0af692ae6e24f13ecdcfbc3fa69d1f79a5be725625c4416fb2195',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/pre_candidate_hygiene.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aeb1bf0633264d15fa325c7705a184feb99275a0f6e3490ba20f7a36bd38a03f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_custody_correction.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'cba35bdf827b9912a782ebbd4c564bb4494b7411d073c4e0a79fa2fc566c2006',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_0008_provenance.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0f444ce5064976ed24d57f7296ceee655da0a474faaebf76758a03d24ee51ec8',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_completion_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1f272fbef7d0ad76ae2aed82099d8b7e9e9837df0f1243f62312019965c14808',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_completion_evidence_2.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'bc24479fc7a85f88a68174652cc18d28763612cdda6a2db81670ae2bef1ca753',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_dispositions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9f1d5cca2476749bd382fa36617b9b256497a62fa349408d9215ba7034f35163',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/regenerate_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e179dbe327d1bae11d815699a33a536af1399a2aba186bbf8e943cddf263ad56',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_installed_operational_owner.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '19fe36cf684c99c04f12348da6d810c6d4acd8a96b988cae3467bcc9611155e8',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_release_candidate.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f418560a6e742828176dfcc0166cecc4b1e87e56293fe1e44c07b9cc64688542',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_release_stage_owner.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '12b85c4933d539ed1371308ad561f58f73a1813cdc4c597245cf8067deb22ebd',
        'target_origin': ['caller_parameter:path'],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov26-native-supervisor-envelope-wiring.json',
    },

    'scripts/sanitize_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9960b8a50b55b1493f6ac207e547ffd4b4e213ddee5d684484d2c2496a781355',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/split_gap_0010.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32aaf9abacd76980c816e79705e1810b3bbc5379eb8fee11b4885eed8874a42d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/verify_release_publication.py': {
        'classification': 'exempt',
        'reason': 'owned_ephemeral_reclamation',
        'sha256': '75983d02c4e50862aa5f86e83a9be44d07a9f055af1f708fd1e7bdb2b054bc60',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/gremlin/recovery_verifier_console.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f8d4f2b17c7aa922dfae249073c8d4e8b3bd3b47de0c1c7ff985c619c2f6f3bb',
        'target_origin': ['caller_parameter:stream'],
    },

    'runtime/model_protocol_translate.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': 'de7c1c2456a13fbfa7ba60d180241d7f4f84a8607549fd5878650419da049e6d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/probe_native_job_containment.py': {
        'classification': 'exempt',
        'reason': 'non_runtime_harness',
        'sha256': '039744c369e332c245618f936dc6496a5be308bd1284fb056ffde610c6592bc9',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/confined_output.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e29379ea12beeff8b72cae0a2d3922e1fbf1b2737625d75d9e47ed83568f68b0',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/secure_publish.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e9de12bcad2806f7d848d2da378be77634ea77e3da1171685bb8d9929af6e78c',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/report_custody_drift.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '333ccaef9abd3830bf65fe4d9d72eda1f7e37f262ac9b81c88deb074b9e1bf79',
        'target_origin': ['caller_parameter:argparse_output:--json'],
    },

    'scripts/repair_operational_gap_ledger_delta.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '62d4e35743b9a2a144d5311b8723bfa4b6f7429e3ade133ea447e3e79f889e08',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/resolve_operational_gap_ledger_orphan.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '11bbd519e8bb11ef1353997a6511a89583390e88760b77bc7bdb273b29d409ef',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory_repair_reconciliation.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9f7ed5062800e8f69cf102fb14f413c9ca908d595bea6c2da39ccd0498d32be8',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/build_reclamation_learning_promotion.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd16939d8442c521883e3332db05b5e125019b32ba7050de0708dc1f1d69709e9',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/migration/build_external_requirement_disposition.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3f4899a28235027c4323dccfeea5931aadcb1c78ce7d9a04d0c254b14b682bb1',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/plan_behavior_skill_admission.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c6c1d57a221fd898350088f625508088e798f830438fbc9b4d8bd7bc1adbb69a',
        'target_origin': ['caller_parameter:path'],
    },

})

# --- PX-OS-1067: audit-qualified overlay rows, late-bound (decision 000000036823) ---
DECLARED_OUTPUT_TARGET_RECONCILED.update({
    '.px/skills/analyze-repository-intelligence/scripts/authoritative_repo_mapper.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b632cc5ff026314da7a44af842bbeb7901b3fa4eeb36e74692e48c1a7d41590c',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/audit-incomplete-implementations/scripts/audit_incomplete.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'af6dd9609c028d1fdefd97a3517f025e238c53ee660faaf8ef5ec383625326e6',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/audit-incomplete-implementations/scripts/reconcile_incomplete_findings.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c3e7f40cea1461e0e2a85a61f12ebcc51dce03045d3e0b3e51831ef4aaf295e9',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/build_manifest_recovery_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ccf61fac8839b9336aa9cb4b5708df62bba18fdefded9b05c5699a43eb8dc1ab',
        'target_origin': ['caller_parameter:csv_path', 'caller_parameter:markdown_path'],
    },

    '.px/skills/audit-source-capabilities/scripts/certify_declared_suite_reconstruction.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'cb5860b061f1796229479f7ea16692317cb2ecf6d5adbb4f5926eb33a9c7769d',
        'target_origin': ['caller_parameter:path', 'governed_temp_region:temporary'],
    },

    '.px/skills/audit-source-capabilities/scripts/reconcile_classified_assets.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ec5890bab006433fd8fef44005ca0bd323d68e9ace70fb5405454bf2a82e3bf0',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/reconcile_mechanism_records.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3842f186f1e0e64d57aff4a4bb5cabde54d246e37855ae733bef424ed74e593a',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/reconcile_skill_identities.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9732f74fe65c5519d690708421dc7c1c2ed577cb774ac58b5a18a9bc284a7dea',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/reconcile_source_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '33d4eba261e46a64f0b9114e5c0b6296721ba54910ad8d2b03e14a9f2c4e99a8',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/reconcile_staged_capabilities.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6477235ee7c24ae736a8b819f5eb76a94fe31fda4e931cf9f4d9a099229b982d',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/audit-source-capabilities/scripts/validate_planning_card_coverage.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4a4b675a7a062fad71ea48f033ffdc8b5e1516ea1f26bb359a2602c1bc3c834b',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/data-sort-dry-run-picker/scripts/sort_picker.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5b10c6ea0a34269e9f67bc562432c7d1fdc912b109859e59725a91d2c10611ae',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    '.px/skills/dynamic-service-discovery/scripts/audit_service_discovery.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0cdd729e93b3140e8736c480aa57bf6354c399f552a84c11177e2d550b6aaf58',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/enforce-source-import-boundaries/scripts/audit_import_boundaries.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8a4c66fe6baee5a038eaca720f0e4131d5223a4961b4ea3d3e5fa896319fc49a',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/engineer-verification-lab/scripts/authoritative_mutation_operator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5723233514a82fa336f4c0edafbe8ea5407649a859423a620023ec39c2b63bdf',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/evaluate-retrieval-readiness/scripts/evaluate_retrieval_strategy.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3fa94adf83b50f7aefe4f6d3568c3e3c708f3be6536aaed832ee707750fd3b68',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/govern-operating-kernel/scripts/authoritative_evidence_bundle.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a15acdf1092fdf3c901a3fb8b66b73eceed28a5e57ab4462a2c700abd17b2a5e',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/govern-operating-kernel/scripts/authoritative_skill_compiler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f9f21f38f5e4d0b623e9752c43dc3c726dfcad1faccac8ff2f8b2ab5ba14126e',
        'target_origin': ['caller_parameter:argparse_output:--out', 'caller_parameter:value'],
    },

    '.px/skills/govern-runtime-protocol-deployment/scripts/authoritative_openapi_tool_importer.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd7f2e9dbf793c8f224811ceb3a4395af6e0898a5d6c30c186cba1b9771a70c81',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/inspect-llm-architecture/scripts/inspect_llm_architecture.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c1e21ebdc617132eb085b73bebde716b221a6d79605b176fa108b33985739c43',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/manage-revocable-certification/scripts/authoritative_certification_aggregator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8e40567f7b058f51d63c93d714b3066d6180996c2a9ef62a2bc8b74a05fd7698',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/manage-revocable-certification/scripts/authoritative_manifest_reconciler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1ec0a56f0fea77f4125807563fe31cdcc865259bb6e2ff9f0381a5b1e2f9e2f4',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/operate-memory-retrieval-observability/scripts/authoritative_replay_bundle.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e0205ab47fa71037cddd13bf6792be9ad33be5fcd3fcdf1458e64673f1d15485',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/orchestrate-security-validation/scripts/aggregate_security_findings.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1f8612ea4c946a6474a83b66d8810d697c4b024ca98280ccab622957565b2276',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/plan-local-model-deployment/scripts/plan_local_model_deployment.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9490bf32ffbc9be28bf35bffead99671a835b072035bb6f49bcb693d46dc9c85',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    '.px/skills/secure-agent-supply-chain/scripts/authoritative_ai_bom.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '5ffa673f0d3de176f98519b4e2a42ce109811eba27d2bb3eb967c66400f5f70e',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/secure-agent-supply-chain/scripts/authoritative_provenance_generator.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '00344fd741182a287eaeadb0a6596eb64bfe0dfe425b952dd407e00770c28587',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sandbox_profile.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1369dead1fda555e5ba2006c26520d8b1c6970478d7e84662a90416e27fe4977',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/secure-agent-supply-chain/scripts/authoritative_sbom_lite.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '107bab1cec222224a0c88a3502504da8d9de859486713bfaec1347ce1b4b7432',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    '.px/skills/secure-agent-supply-chain/scripts/authoritative_secret_scanner.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aebec1f2a95d7a31484dd9a6e6968a2c24d5e5c7b89e0cdc15c5092a29b070ab',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'runtime/agent_handoff.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e83a8654d49d27fff803acb646ef55436839aa5127ac514b8aafce6c154e64f8',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/capability_scheduler.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a40dd88abe4c46715eecdcf55f6de8e58dad26600c355738a1c1d5e2612922de',
        'target_origin': ['caller_parameter:task'],
    },

    'runtime/cognitive_assurance.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '41db58d379d522359e6daf9ab7c7a6a0927117e6d3a3905d7b427e7c96684fc0',
        'target_origin': ['caller_parameter:event_type'],
    },

    'runtime/event_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '07629381dbee6418c39f43862cc126198f612511cd2af1461152993f766824c2',
        'target_origin': ['caller_parameter:pending', 'caller_parameter:sequence'],
    },

    'runtime/knowledge_refinery.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a0e45057915f87295287fa4188e4cbd6602e571367c5e330c1ed8f75ddb2a918',
        'target_origin': ['caller_parameter:project'],
    },

    'runtime/memory_broker.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '149c3949c1a39d4f40cea4895029da769c11c8ce663640a28acc752d4ef4c066',
        'target_origin': ['caller_parameter:value'],
    },

    'runtime/nsai_knowledge.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3193e22d59e748cad88a0d2925290cca82c436bdd60b365ffa7578f69c236dca',
        'target_origin': ['caller_parameter:value'],
    },

    'runtime/project_revision_succession.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2f69a861ab41f85be62985a7c99b22a4c1bb0b45558aafe59be681a0a63bf7a3',
        'target_origin': ['caller_parameter:authorization', 'caller_parameter:value', 'governed_temp_region:directory'],
    },

    'runtime/provider_certification.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '175126df42cb4ecce760ebbca21254ff19c189d1944ccabacc666f185416a0ee',
        'target_origin': ['caller_parameter:config', 'caller_parameter:evidence_root'],
    },

    'runtime/session_context_guard.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e5aed67f48f7dfee2fa41f0d3e9b250ab8f34a46437b85fc181fbf2571528d5b',
        'target_origin': ['caller_parameter:current'],
    },

    'runtime/trusted_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c76a163e3ce753553dbd01e11a60f93598fe3acf2f91c73ab5daa8f5f2c27558',
        'target_origin': ['caller_parameter:record', 'caller_parameter:signature_path', 'governed_temp_region:directory'],
    },

    'runtime/vscode_model_bridge.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1098117825f8d9371dbed937b387723e7eff0c33d58afc2421c1f965e714f690',
        'target_origin': ['caller_parameter:payload'],
    },

    'scripts/attest_operational_card_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '425ac1116b5c9cd19a5c461a4b280c1f1e2c74f08e77e38ec61436f789e3d8d3',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/benchmark_airllm_modes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '82650ef3de4cab4b0fe63b763bd1cd36272ee9d8401bb6b530d5e739f65bf15e',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/benchmark_retrieval_pipeline.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'db08b909cea30b03102c024d8a53107179ebf9d5ff61ef8f81276b48039f5c76',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/build_admission_queue.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '150566655c9d5db0f1c877dfa4f34d4f66da60af4fb74c54382f135fbe2da718',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    'scripts/build_declared_suite_template_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '09dcd2b99fb0f0e680a45bb2d9d88096d3684e9fee4055fc3f951604b18b0a0c',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/build_domain_tool_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'faf69573ff6402c27d7ed3cf4c32388a4a30636c8e542e3f4fa5256788bbd864',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/build_external_candidate_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7ecfcd85848efee74da01829dd9e20720b9902ebd4bbd07bf0973634f297413b',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/build_installed_host_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '97de099ed10f435581bbccf1cdbefc9a5d84cff698cc9c83753160e308a2f558',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/build_installed_probe_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aa73cb9a65e712af69199a40a5f5c9cce3c462d52df3f5905c049a853a00c4aa',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/build_release_artifacts.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b603f28e9075170cbf65b859f613fab602fa419cb6c3b7f78761e78c0bde92df',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_release_successor_configs.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9e47cd78808f54158a8965fa82fb95e8553de77435ac3c483b90ffcb03e2037b',
        'target_origin': ['caller_parameter:automation_output', 'caller_parameter:path', 'caller_parameter:stage_output'],
    },

    'scripts/build_specialty_map.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '053391feffef029360403fc52e8f616bca2fcc009bd6d7f84c23dc8214c3b0e6',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    'scripts/catalog_corpus.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '37dc5d9d6647f8bb739c9fd820d60a48dcb6fb7aa95834e8785c6d659104cc53',
        'target_origin': ['caller_parameter:argparse_output:--out'],
    },

    'scripts/certify_capability_queries.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'de1088840f2b8aa3799949e858fbc22bb56927c9e0a60e380398c7de1dfba469',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/classify/build_review_clusters.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6c559c5ad604c644559631f28c1ede9dcab01e4825b35cf079528822065c7de3',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/classify/classify_assets.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7779c3546ae9a351981267fbb72707d55e3486fefe5401e186a33d6bc3239d7a',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/cleanup_python_caches.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b03ff51ddffe5b30ff02b0df67523a550e96af60e38d193f3dc5b46314653631',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/deduplicate/cluster_near_duplicates.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '558694adf6c191702f6f3dff59f56c30ab4f46879207adbf2dd65ad1d8bf1b4f',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/deduplicate/hash_exact_duplicates.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7909085fee9daf6201256cf8a4247028920e0d1dadba5796f25c1781f3d6a2e5',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/inventory/build_partition_campaign_report.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '543d134ede5fd70756a1f51f671ba123d0f643ead8f1169f71fd5c01f9a6378c',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/inventory/diff_source_set.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '18c7ba5729345e0b74302b0acb1dd3092fcab8be8585c45e448ad35812714fb1',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    'scripts/inventory/freeze_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2cdd46ebe6c65a5f916fd4e86577456cdea44d9b327735857955f2e103bbd921',
        'target_origin': ['caller_parameter:argparse_output:--output', 'caller_parameter:path'],
    },

    'scripts/inventory/merge_inventory_partitions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '29808e90511cb67c7e6ef8ac34f5f075e6f38b781b8776d9505849e256283f7f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/package_release_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3daea63b86fc3b40281eb3b963eca0ff708ac20d4b3e73f87c4d55bd43323207',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/pipeline_common.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f18392f09841ffa9ece34c892e63f8724035d839c52ad6af65c03b8970d1159b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/quarantine_paths.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8ba532f28786e98191d92814eab1cb5fdb4ea7dfb3df368e166a4aed47bd6d31',
        'target_origin': ['caller_parameter:manifest'],
    },

    'scripts/reconcile_commissioned_skill_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6f4ecf35b40fcd6f65ad6f9c84e7ae8ab8cee2db8a0e2aae61afc474575b2e31',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/reconcile_declared_owner_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '42df19d4ccce6339757ca041c5adb8c6e4225259f239268d7d38e727852d8f7a',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/reconcile_project_stream_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '00ea1850474654334e9b44c12420aa15deb91e0e56cc46d816e65f3a46d06d2a',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/rollout/compare_trees.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '18a17842e667ee092e0a8795d66e7c8e4550da2f09829c76062abee6e497bd03',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/rollout/integration_plan.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4d38e05afdd6673af5b829ba7880c12156b1bb579e5102ba5eafde74f8841ab5',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/run_release_candidate_dry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e4bbe3a2c14d245847c9e0944a526b451e7ad796bd705e0d1f48d1345e66be92',
        'target_origin': ['caller_parameter:command'],
    },

    'scripts/run_release_fault_campaign.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '26d042b0a1c51f8404323993115ed2f0bc4ed3afb3701852fed8378c9744218d',
        'target_origin': ['caller_parameter:output'],
    },

    'scripts/sanitize_host_bound_cleanup_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4935de8930a9c980ed79fe36e248cfafdb7b3583cf8eb29e5c16063797ccf2bf',
        'target_origin': ['caller_parameter:root'],
    },

    'scripts/validate_certification_pipeline.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'fb838903e6dafac2d305585e720710544ba17d12f68d1738925ee29a7848d83f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/verify_evidence_custody.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a76dcb0574c1b5e30bbc090fec715f7820e4dee7bf0317e2d0837ac28094b40d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/verify_repair_operations.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b05474ea1349b47dbe0a9b68cf4240fd1cfdb8bb8ea201286e469f1d861e113e',
        'target_origin': ['caller_parameter:path'],
    },

})

# --- PX-OS-1067: final residual classifications, late-bound (owner decision 000000036823) ---
# Sources: canonical declared-output predicate (qualified), AST caller-parameter analysis
# (all write destinations caller-directed), and recorded row-level review evidence binding
# these exact bytes. One row per producer; classification is evidence, not write authority.
REVIEWED_PRODUCER_CUSTODY.update({
    'runtime/gremlin/admin.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4792f40c2f1e64af47f599848156ce40f9c1c263b812e893095ddfb74ed5d4ed',
        'target_origin': ['caller_parameter:authorization'],
    },

    'runtime/gremlin/deviation.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f8b6c6353af4417cc9415c26366160e24594a8f7184a7ddc34be9ca5c03f790c',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_code_service.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '94d8745dbb226a96e35c4ddc47f2d8b932de6caddef51906b5011650ae1a848f',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_lsp_transport.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c94b3ba97f75ca8625e0a41885fe5643a716abc6766c539064bc6c2fd72938f9',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_prefreeze_census.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ef1053548d870093f42fdc8186722a7eb01ad8efc81d9caa81f47f6a22e398ee',
        'target_origin': ['caller_parameter:entity'],
    },

    'scripts/admit_semantic_ownership.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '374fbb713920665b35bbd13fae78877ef48806b613434feb3d88805a61295c3b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/assemble_operational_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd651ef9656cd15ab7eeeba35ec90ca7adb0d6636a6ec710ebc2a056207b2bf5e',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/audit_validations_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '97cc394ce4afe230892145d7d4a6eeb355e5a59506f5a12ac00b86b5d388f104',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/benchmark_operational_gap_ledger.py': {
        'classification': 'exempt',
        'reason': 'non_runtime_harness',
        'sha256': '270963bf98ddfc9b6f25f499587c4d83ae4f7b9bf9a727f97750bed0b4d2fd73',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/bootstrap_operational_gap_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8a54e6e46d60d3701deab87c4a1a7da6b679e73375e10bf8d0ae8398f170e102',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_claims.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '468f8e278f7f0de67090a51e8573d525df313afa138ed29f49881341dc3671b5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_completion_status.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e6fd9af64a4722284889fd606bbf044d55b962dd99b4ae22c13b738cc5910456',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_cybersecurity_provider_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a73f4939318a1336cf15e530378ec8ea121db2523a670799908d8b931cb2ac12',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_operation_health_snapshot.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a82dbd3d609ac3a2ce178c8e7a13041cb03b77b376db1cc7af6cd63d66447cb7',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_operational_control_proof_matrix.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1fe730beb182c6268284c80519249ec2349cc1bca33057c2726664e182c924da',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_profile_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '902bdff2301bf67927eafacd5a3f7cccc6a105bb3fb88c9d4e485f556a98c1dd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_pxos102_automation_config.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '492b163a32791308ca3e4384b7829a807f7aacf6f57106f5918dd48d5319a92e',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_pxos103_automation_config.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '430229afebad40d34be1d7b8834f0ef9cd75fee11bc176d974d178d0da58bbb8',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_typed_operational_surface_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0a27814ea062236124f33080f37f228b852a69cac01fd15d3dc5d0cd8ac7637a',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/declare_plan_corpus_count_owners.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '93b92a787515033ad96ac00bdb3f8ff499e70dcbd35c061e99919b80269d829f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/extract_structured_text.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'dac4c658e197ee77c9532325197afc42eeb321254fc090f6194143e9c0045314',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/fix_boundary_rule_matching.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a593094641b63711aadb0c6530f5c6bba5486c330c364b78c12265b779fd76b6',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory/build_archive_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4ee7035c4d3f10d6ffb01c57e7e12b56af9d8640c6c82b82220325f4542de1fd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/map_archives.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7e9b8f8f41a633200e990b40bcab969a49c7ab04be50b0a0d6ed06f8e42c2163',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_px_skills.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32bf6cf06ce0e8632f66def1e40fabf71c53fb90217a8da7ca1aaa87bf0a8483',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_resource_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '206c211f6ce53d5b58f22c030bdb8532950f3dec5c82109bbb18b3a882e90922',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_resource_storage_v3.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '043fd615b0da0784e213c5225455ec0c87befbfe8832a97e00e0fc7f649ee6cf',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/admit_capability_mining_skills.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6fdde2c6976acb8c305f6321527aa520d7aab19b74ce116a51f16b7fbcfb6095',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/extract_behavior_contracts.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'adfc661a16909e5115bc79e80142205e43f05cf07bc590253a1885b6e734b522',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/sync_skill_packaging.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e4030b312339a5b4b87354f6a1f8bfdcc39f9502d0930879fbb5b13af7673476',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/normalize_contract_ids.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e3e3c0d02515bdfb14197c31c9e043b4408b2dc9c1126dac8e50597db2f29d18',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/phase0_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1cd0bc6de65800d9ba027a0888c478e5441be983c46d5ffe3a530ec9e17e3476',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/prove_envelope_count_invariant.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f3899f8e5ba5249d5f1c34efb38a47521cc99f48b85e786904f13d595c7c1399',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/px_install.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9343d7efba2ca11b6b316abb21c64a0f203ee1031c7fd922f5de6cf3926f46fd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_active_capability_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9d2341ca2f93b2165a77c12d8c1df6f93a3b2a84afad6f636a1d1af80349de57',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_capability_map.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '36a7abe155de4b516ce9879ed6022a25317c0a185fd36b568cb337a4305658fb',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_declared_tool_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4983b9cabef1631e1a9bac22caa93474627a2f57160dc9f9196f081ba7d929c5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_nested_skill_source_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a44b6fcf8d887218539598fedd2bc91854787f5560908e40c6a4f555e0de05d0',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_punch_card_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2ee7fd0c1246fd0462d44417c3ee092ef14b56f4a6ead26f3ba312135c7a36f5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_reference_candidate_admission.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '378649286aed210b9aafcb489a0980c0e03045fb3e7afe6414f0710f9cb739e5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_skill_contract_links.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0a1a4df3ee31e9b04911a40f087a4f029ff0d4100afb9815b7d7e7983bc3e73d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_skill_lifecycle_states.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '03df49e78863012fb7904bf91df133086dd7b6d5033d2a65d76a149df6c1c510',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_recovery_round.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a7215dae39ce6939aa5dd5c8a8294f5c8f76abf7bed810d61187bb57d436b26c',
        'target_origin': ['caller_parameter:path'],
    },

})

# --- PX-OS-1067: batch-3 owner-qualified overlay rows, late-bound (decision 000000036823) ---
DECLARED_OUTPUT_TARGET_RECONCILED.update({
    '.px/skills/audit-source-capabilities/scripts/build_manifest_recovery_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ccf61fac8839b9336aa9cb4b5708df62bba18fdefded9b05c5699a43eb8dc1ab',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/confined_output.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e29379ea12beeff8b72cae0a2d3922e1fbf1b2737625d75d9e47ed83568f68b0',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/gremlin/admin.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4792f40c2f1e64af47f599848156ce40f9c1c263b812e893095ddfb74ed5d4ed',
        'target_origin': ['caller_parameter:authorization'],
    },

    'runtime/gremlin/containment.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2d1de885b038c890c773b954c0b4c1495d6a73ca8f73bf3d98436c3bf7104a11',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/gremlin/deviation.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f8b6c6353af4417cc9415c26366160e24594a8f7184a7ddc34be9ca5c03f790c',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/gremlin/recovery_verifier_console.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f8d4f2b17c7aa922dfae249073c8d4e8b3bd3b47de0c1c7ff985c619c2f6f3bb',
        'target_origin': ['caller_parameter:stream'],
    },

    'runtime/personal_record_store.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b9a0b70e1e515a59069ad74b44c75085d5d8774e7f84cebccd603217e2e38c33',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/release_boundary.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'eade364b6572b0076abe8263cfc39f74f90c1cc667c4077f8699f500b6fa79f9',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/secure_publish.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e9de12bcad2806f7d848d2da378be77634ea77e3da1171685bb8d9929af6e78c',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_code_service.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '94d8745dbb226a96e35c4ddc47f2d8b932de6caddef51906b5011650ae1a848f',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_lsp_transport.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c94b3ba97f75ca8625e0a41885fe5643a716abc6766c539064bc6c2fd72938f9',
        'target_origin': ['caller_parameter:path'],
    },

    'runtime/semantic_prefreeze_census.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'ef1053548d870093f42fdc8186722a7eb01ad8efc81d9caa81f47f6a22e398ee',
        'target_origin': ['caller_parameter:entity'],
    },

    'scripts/admit_semantic_ownership.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '374fbb713920665b35bbd13fae78877ef48806b613434feb3d88805a61295c3b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/assemble_operational_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd651ef9656cd15ab7eeeba35ec90ca7adb0d6636a6ec710ebc2a056207b2bf5e',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/attest_operational_card_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '425ac1116b5c9cd19a5c461a4b280c1f1e2c74f08e77e38ec61436f789e3d8d3',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/audit_sanitization.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd60f33698dab0e3f9553cc3e9d760501671b747f1c2db2c8f004bc454a200462',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/audit_validations_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '97cc394ce4afe230892145d7d4a6eeb355e5a59506f5a12ac00b86b5d388f104',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/benchmark_airllm_modes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '82650ef3de4cab4b0fe63b763bd1cd36272ee9d8401bb6b530d5e739f65bf15e',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/bootstrap_operational_gap_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8a54e6e46d60d3701deab87c4a1a7da6b679e73375e10bf8d0ae8398f170e102',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/bootstrap_usage_memory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c938c8ab047f483394dfa2fc05b490ec3f819962e5a0cd8d7f7a45dc53edbe1d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_claims.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '468f8e278f7f0de67090a51e8573d525df313afa138ed29f49881341dc3671b5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_cognitive_index.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3afd648f95c5c8d4e85fb7149f83bc00069f4e5ca46febcb5e6414b3cd6fb291',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_completion_status.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e6fd9af64a4722284889fd606bbf044d55b962dd99b4ae22c13b738cc5910456',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_cybersecurity_provider_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a73f4939318a1336cf15e530378ec8ea121db2523a670799908d8b931cb2ac12',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_declared_suite_template_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '09dcd2b99fb0f0e680a45bb2d9d88096d3684e9fee4055fc3f951604b18b0a0c',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_domain_tool_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'faf69573ff6402c27d7ed3cf4c32388a4a30636c8e542e3f4fa5256788bbd864',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_external_candidate_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7ecfcd85848efee74da01829dd9e20720b9902ebd4bbd07bf0973634f297413b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_installed_host_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '97de099ed10f435581bbccf1cdbefc9a5d84cff698cc9c83753160e308a2f558',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_installed_probe_control_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'aa73cb9a65e712af69199a40a5f5c9cce3c462d52df3f5905c049a853a00c4aa',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_operation_health_snapshot.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a82dbd3d609ac3a2ce178c8e7a13041cb03b77b376db1cc7af6cd63d66447cb7',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_operational_control_proof_matrix.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1fe730beb182c6268284c80519249ec2349cc1bca33057c2726664e182c924da',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_profile_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '902bdff2301bf67927eafacd5a3f7cccc6a105bb3fb88c9d4e485f556a98c1dd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_pxos102_automation_config.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '492b163a32791308ca3e4384b7829a807f7aacf6f57106f5918dd48d5319a92e',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_pxos103_automation_config.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '430229afebad40d34be1d7b8834f0ef9cd75fee11bc176d974d178d0da58bbb8',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_python_dependency_ownership.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e49acddec8096874774839ccebd41f481189979708f134ce40c469d4693ad15f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_reclamation_learning_promotion.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd16939d8442c521883e3332db05b5e125019b32ba7050de0708dc1f1d69709e9',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/build_release_artifacts.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b603f28e9075170cbf65b859f613fab602fa419cb6c3b7f78761e78c0bde92df',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/build_typed_operational_surface_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0a27814ea062236124f33080f37f228b852a69cac01fd15d3dc5d0cd8ac7637a',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/clean_source_export.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2c068cd26f5db3e465b5c2e433d57adf3613ff295b2dc8cef8a4ed1ac6c1bfb6',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/close_out_gap_dispositions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b176ac9e6982ed00d4dafc4cb8a212963d5857c15fb86e5b6eb59bdb9a85ee91',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/declare_plan_corpus_count_owners.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '93b92a787515033ad96ac00bdb3f8ff499e70dcbd35c061e99919b80269d829f',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/extract_structured_text.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'dac4c658e197ee77c9532325197afc42eeb321254fc090f6194143e9c0045314',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/fix_boundary_rule_matching.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a593094641b63711aadb0c6530f5c6bba5486c330c364b78c12265b779fd76b6',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/generated_dependency_graph.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3d7d07b3ead06c5af82c84da8b575c20b0c2c8f84871878f450f6a038cef4a7b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/import_adversarial_reaudit.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32014db808efd8cf01f09b250ddc5460f5efec8afe55fadca948d589865af034',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory/build_archive_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4ee7035c4d3f10d6ffb01c57e7e12b56af9d8640c6c82b82220325f4542de1fd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory/build_file_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'b113a4c31bc0af692ae6e24f13ecdcfbc3fa69d1f79a5be725625c4416fb2195',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/inventory_repair_reconciliation.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9f7ed5062800e8f69cf102fb14f413c9ca908d595bea6c2da39ccd0498d32be8',
        'target_origin': ['caller_parameter:argparse_output:--output'],
    },

    'scripts/map_archives.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '7e9b8f8f41a633200e990b40bcab969a49c7ab04be50b0a0d6ed06f8e42c2163',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_px_skills.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32bf6cf06ce0e8632f66def1e40fabf71c53fb90217a8da7ca1aaa87bf0a8483',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_resource_ledger.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '206c211f6ce53d5b58f22c030bdb8532950f3dec5c82109bbb18b3a882e90922',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migrate_resource_storage_v3.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '043fd615b0da0784e213c5225455ec0c87befbfe8832a97e00e0fc7f649ee6cf',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/admit_capability_mining_skills.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '6fdde2c6976acb8c305f6321527aa520d7aab19b74ce116a51f16b7fbcfb6095',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/build_external_requirement_disposition.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3f4899a28235027c4323dccfeea5931aadcb1c78ce7d9a04d0c254b14b682bb1',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/extract_behavior_contracts.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'adfc661a16909e5115bc79e80142205e43f05cf07bc590253a1885b6e734b522',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/plan_behavior_skill_admission.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'c6c1d57a221fd898350088f625508088e798f830438fbc9b4d8bd7bc1adbb69a',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/migration/sync_skill_packaging.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e4030b312339a5b4b87354f6a1f8bfdcc39f9502d0930879fbb5b13af7673476',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/normalize_contract_ids.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e3e3c0d02515bdfb14197c31c9e043b4408b2dc9c1126dac8e50597db2f29d18',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/package_release_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '3daea63b86fc3b40281eb3b963eca0ff708ac20d4b3e73f87c4d55bd43323207',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/phase0_inventory.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1cd0bc6de65800d9ba027a0888c478e5441be983c46d5ffe3a530ec9e17e3476',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/pipeline_common.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f18392f09841ffa9ece34c892e63f8724035d839c52ad6af65c03b8970d1159b',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/pre_candidate_hygiene.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd2cd7e5a30e459dc7bd3be204ca84abe1fa86bd1c396d0e6cec6a0334fe8e747',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/prove_envelope_count_invariant.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f3899f8e5ba5249d5f1c34efb38a47521cc99f48b85e786904f13d595c7c1399',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/px_install.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9343d7efba2ca11b6b316abb21c64a0f203ee1031c7fd922f5de6cf3926f46fd',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/quarantine_paths.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '8ba532f28786e98191d92814eab1cb5fdb4ea7dfb3df368e166a4aed47bd6d31',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_active_capability_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9d2341ca2f93b2165a77c12d8c1df6f93a3b2a84afad6f636a1d1af80349de57',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_capability_map.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '36a7abe155de4b516ce9879ed6022a25317c0a185fd36b568cb337a4305658fb',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_declared_owner_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '42df19d4ccce6339757ca041c5adb8c6e4225259f239268d7d38e727852d8f7a',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_declared_tool_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4983b9cabef1631e1a9bac22caa93474627a2f57160dc9f9196f081ba7d929c5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_nested_skill_source_hashes.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a44b6fcf8d887218539598fedd2bc91854787f5560908e40c6a4f555e0de05d0',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_project_stream_registry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '00ea1850474654334e9b44c12420aa15deb91e0e56cc46d816e65f3a46d06d2a',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_punch_card_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '2ee7fd0c1246fd0462d44417c3ee092ef14b56f4a6ead26f3ba312135c7a36f5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_reference_candidate_admission.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '378649286aed210b9aafcb489a0980c0e03045fb3e7afe6414f0710f9cb739e5',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_skill_contract_links.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0a1a4df3ee31e9b04911a40f087a4f029ff0d4100afb9815b7d7e7983bc3e73d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/reconcile_skill_lifecycle_states.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '03df49e78863012fb7904bf91df133086dd7b6d5033d2a65d76a149df6c1c510',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_custody_correction.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'cba35bdf827b9912a782ebbd4c564bb4494b7411d073c4e0a79fa2fc566c2006',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_0008_provenance.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '0f444ce5064976ed24d57f7296ceee655da0a474faaebf76758a03d24ee51ec8',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_completion_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '1f272fbef7d0ad76ae2aed82099d8b7e9e9837df0f1243f62312019965c14808',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_completion_evidence_2.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'bc24479fc7a85f88a68174652cc18d28763612cdda6a2db81670ae2bef1ca753',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_gap_dispositions.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9f1d5cca2476749bd382fa36617b9b256497a62fa349408d9215ba7034f35163',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/record_recovery_round.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a7215dae39ce6939aa5dd5c8a8294f5c8f76abf7bed810d61187bb57d436b26c',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/regenerate_projections.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e179dbe327d1bae11d815699a33a536af1399a2aba186bbf8e943cddf263ad56',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/repair_operational_gap_ledger_delta.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '62d4e35743b9a2a144d5311b8723bfa4b6f7429e3ade133ea447e3e79f889e08',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/report_custody_drift.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '333ccaef9abd3830bf65fe4d9d72eda1f7e37f262ac9b81c88deb074b9e1bf79',
        'target_origin': ['caller_parameter:argparse_output:--json'],
    },

    'scripts/resolve_operational_gap_ledger_orphan.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '11bbd519e8bb11ef1353997a6511a89583390e88760b77bc7bdb273b29d409ef',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_release_candidate.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f418560a6e742828176dfcc0166cecc4b1e87e56293fe1e44c07b9cc64688542',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_release_candidate_dry.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'e4bbe3a2c14d245847c9e0944a526b451e7ad796bd705e0d1f48d1345e66be92',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/run_release_fault_campaign.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '26d042b0a1c51f8404323993115ed2f0bc4ed3afb3701852fed8378c9744218d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/sanitize_host_bound_cleanup_evidence.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '4935de8930a9c980ed79fe36e248cfafdb7b3583cf8eb29e5c16063797ccf2bf',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/sanitize_tree.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '9960b8a50b55b1493f6ac207e547ffd4b4e213ddee5d684484d2c2496a781355',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/split_gap_0010.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '32aaf9abacd76980c816e79705e1810b3bbc5379eb8fee11b4885eed8874a42d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/verify_evidence_custody.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'a76dcb0574c1b5e30bbc090fec715f7820e4dee7bf0317e2d0837ac28094b40d',
        'target_origin': ['caller_parameter:path'],
    },

    'scripts/verify_repair_operations.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '10ec8fcc32688fa29b5e1f789e4435e50caf073dcc23d77010bcb1381facc81f',
        'target_origin': ['caller_parameter:path'],
    },

})

# --- PX-OS-1067: final two reviewed rows (owner decision 000000036823) ---
REVIEWED_PRODUCER_CUSTODY.update({
    'runtime/model_pool.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': 'e1838bb17711600d743ec35e118dcfbfed51d4e2105f35c2c6c58fbc7f65a581',
        'target_origin': [],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov21-producer-review-runtime-model-pool.json',
    },

    'runtime/output_root_classification.py': {
        'classification': 'exempt',
        'reason': 'read_only_classifier',
        'sha256': '6b8a700005591afa9fb0e6bc6148319c83dd6d1b5ee76038d0795f7648cde4ea',
        'target_origin': [],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov22-producer-review-runtime-output-root-classification.json',
    },

})

# --- PX-OS-1067: audit-qualified overlay row refresh (owner decision 000000036823) ---
# scripts/pre_candidate_hygiene.py changed for the planned-mode artifact-identity
# repair (handoff §2 Option B); scripts/verify_repair_operations.py changed for the
# active-campaign binding fix. Both were re-qualified by the canonical
# declared-output-target predicate on their CURRENT bytes (all write destinations
# caller-directed); the rows below re-pin those exact bytes with fresh evidence.
REVIEWED_PRODUCER_CUSTODY.update({
    'scripts/pre_candidate_hygiene.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'd2cd7e5a30e459dc7bd3be204ca84abe1fa86bd1c396d0e6cec6a0334fe8e747',
        'target_origin': ['caller_parameter:path'],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov23-planned-mode-hygiene-repair.json',
    },

    'scripts/verify_repair_operations.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '10ec8fcc32688fa29b5e1f789e4435e50caf073dcc23d77010bcb1381facc81f',
        'target_origin': ['caller_parameter:path'],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov23-planned-mode-hygiene-repair.json',
    },

    'scripts/run_release_candidate.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': 'f418560a6e742828176dfcc0166cecc4b1e87e56293fe1e44c07b9cc64688542',
        'target_origin': ['caller_parameter:path'],
        'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov23-planned-mode-hygiene-repair.json',
    },

})

# Exact review: stable verification identity across authenticated phase publication.
REVIEWED_PRODUCER_CUSTODY.update({'runtime/verification_inputs.py': {'classification': 'leased', 'reason': 'canonical_lease_intent_owner', 'sha256': 'da70bbc11be878e786ae12d1eecc33b14531fd57eb4e214308632c5f85e9d691', 'target_origin': ['caller_parameter:path'], 'evidence': 'docs/repair/evidence/px1067-finish-2026-11-11/nov27-revision-verification-identity.json'}})

# Exact-source re-review under admission 037619. The live predicate qualified all
# durable output destinations; the existing classification is unchanged.
DECLARED_OUTPUT_TARGET_RECONCILED.update({
    'scripts/build_release_successor_configs.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '79c7740f65992910e9ad6d2733918fd972cf754048db578e3a7794f5ef6aca56',
        'target_origin': [
            'caller_parameter:automation_output',
            'caller_parameter:path',
            'caller_parameter:stage_output',
        ],
        'evidence': '.tmp/093aq-build-config-custody-review-037619.json',
    },
})
REVIEWED_PRODUCER_CUSTODY.update({
    'scripts/build_release_successor_configs.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '79c7740f65992910e9ad6d2733918fd972cf754048db578e3a7794f5ef6aca56',
        'target_origin': [
            'caller_parameter:automation_output',
            'caller_parameter:path',
            'caller_parameter:stage_output',
        ],
        'evidence': '.tmp/093aq-build-config-custody-review-037619.json',
    },
})

# Exact-source re-review under admission 037627. The live predicate now resolves
# os.replace's destination; direct source tracing confirms all durable paths are
# caller/config supplied and confined to the project root.
DECLARED_OUTPUT_TARGET_RECONCILED.update({
    'scripts/run_release_candidate.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '68ae5780ebfb43869fab14d0c71c8d5e6cb40bb2f8c1fe88bf5f21f50b8c12d3',
        'target_origin': [
            'caller_parameter:config',
            'caller_parameter:path',
            'caller_parameter:report_path',
        ],
        'evidence': '.tmp/093aq-candidate-custody-renewal-037627.json',
    },
})
REVIEWED_PRODUCER_CUSTODY.update({
    'scripts/run_release_candidate.py': {
        'classification': 'exempt',
        'reason': 'declared_output_target',
        'sha256': '68ae5780ebfb43869fab14d0c71c8d5e6cb40bb2f8c1fe88bf5f21f50b8c12d3',
        'target_origin': [
            'caller_parameter:config',
            'caller_parameter:path',
            'caller_parameter:report_path',
        ],
        'evidence': '.tmp/093aq-candidate-custody-renewal-037627.json',
    },
})

# Exact-source re-review under the 2026-12-08 owner-authorized refactor. The stage
# owner no longer holds a durable write path: it delegates every durable mutation to
# runtime/release_stage_state.py, which is the accountable writer of the
# release-control-and-evidence resource in the B7 matrix. The two pins below record
# exactly those reviewed bytes; the historical owner decision at event 037642 applies
# to the pre-refactor hash and is not acceptance of these bytes.
REVIEWED_PRODUCER_CUSTODY.update({
    'scripts/run_release_stage_owner.py': {
        'classification': 'exempt',
        'reason': 'delegated_publication',
        'sha256': '4b282cff3348dc4f52c3bf5da18206a5df337f813dc35d2bbe74042bb9cc2a90',
        'target_origin': [],
        'evidence': 'docs/repair/evidence/px-os-1067-runtime-stage-state-refactor-2026-12-08.json',
    },
    'runtime/release_stage_state.py': {
        'classification': 'exempt',
        'reason': 'owned_durable_resource',
        'sha256': '4bc31ff235e14bacd3ac4fbbd8deb49ae24ee785a3951f75855ca8f257a1821b',
        'target_origin': [],
        'evidence': 'docs/repair/evidence/px-os-1067-runtime-stage-state-refactor-2026-12-08.json',
    },
})
