# Incomplete marker review worksheet

- Findings scanned: **126** across 1691 files
- Already reviewed: **110**
- **Unreviewed: 16**
- Stale reviews (source moved): **4**

Each unreviewed marker needs one decision: **intentional** (abstract method, protocol stub, deliberate no-op, expected control flow) or **unfinished work**.

Reply with `id: intentional` or `id: unfinished` for each, and I will write the review entries from your decisions.

---

## 1. `a1fea267dffda4aef0a7` — python-pass

- **File**: `runtime/certification_state.py:164`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def resolve_certification_state(root: Path, force_refresh: bool = False) -> CertificationState (line 145)`

```python
      158 |     # Return cached state if valid and not forced
      159 |     if not force_refresh and state_file.is_file():
      160 |         try:
      161 |             cached = json.loads(state_file.read_text(encoding="utf-8"))
      162 |             return CertificationState.from_dict(cached)
      163 |         except (json.JSONDecodeError, KeyError, OSError):
>>>   164 |             pass
      165 |     
      166 |     # Derive all components
      167 |     pred_id, pred_state = _derive_predecessor_from_evidence(root)
```

## 2. `b161c45343f815d36873` — unimplemented-error

- **File**: `runtime/group_provider_adapters.py:115`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def build_group_adapter_resolver( (line 92)`

```python
      109 |         if remote:
      110 |             fields |= {'requester_id', 'attachment_sha256'}
      111 |         if type(row) is not dict or set(row) != fields:
      112 |             raise ValueError("group adapter entries cannot declare code or endpoints")
      113 |         if not ((row["kind"] == "llama_cpp_router" and row["adapter_id"] == "llama-cpp-stream") or
      114 |                 (remote and (row['kind'] == 'remote_provider' or row['adapter_id'] == 'custom-openai-chat'))):
>>>   115 |             raise ValueError("configured group provider path is not implemented")
      116 |         if any(type(value) is not str or not value.strip() or len(value.encode()) > 256 or
      117 |                any(ord(c) < 32 for c in value) for value in row.values()):
      118 |             raise ValueError("group adapter reference must be bounded text")
```

## 3. `d40a09c95220767fea6d` — python-pass

- **File**: `runtime/model_branch_artifacts.py:194`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def _note_failure(primary, phase, error) (line 189)`

```python
      188 | 
      189 | def _note_failure(primary, phase, error):
      190 |     try:
      191 |         BaseException.add_note(primary, phase + " remains uncertain: " +
      192 |                                type(error).__name__ + ": " + str(error))
      193 |     except BaseException:
>>>   194 |         pass
      195 | 
      196 | 
      197 | def read_branch_artifact(root, artifact, invocation, *, run_id):
```

## 4. `2b3d766cefb34752e3e8` — python-pass

- **File**: `runtime/semantic_powershell_source.py:35`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `class PowerShellUnavailable(PowerShellSourceError) (line 34)`

```python
       29 | 
       30 | class PowerShellBudgetError(PowerShellSourceError):
       31 |     pass
       32 | 
       33 | 
       34 | class PowerShellUnavailable(PowerShellSourceError):
>>>    35 |     pass
       36 | 
       37 | 
       38 | def discover_parser() -> str | None:
```

## 5. `8ea874042bbc02dc69fc` — python-pass

- **File**: `runtime/usage_memory.py:63`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def _note_failure(primary, phase, secondary) (line 59)`

```python
       57 | 
       58 | 
       59 | def _note_failure(primary, phase, secondary):
       60 |     try:
       61 |         BaseException.add_note(primary, phase + " remains uncertain: " + type(secondary).__name__)
       62 |     except BaseException:
>>>    63 |         pass
       64 | 
       65 | 
       66 | @contextmanager
```

## 6. `ace93f58cde8c0e54528` — python-pass

- **File**: `runtime/yaml_subject_files.py:251`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def _write_idempotent(path: Path, image: str) -> None (line 244)`

```python
      245 |     """Write only when the content-addressed image actually changed."""
      246 |     encoded = image.encode("utf-8")
      247 |     try:
      248 |         if path.is_file() and path.read_bytes() == encoded:
      249 |             return
      250 |     except OSError:
>>>   251 |         pass
      252 |     path.write_bytes(encoded)
      253 | 
      254 | 
```

## 7. `07f2d74000804befb73c` — python-pass

- **File**: `scripts/inventory_repair_reconciliation.py:73`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def inventory(target: Path, source: Path) -> dict (line 46)`

```python
       67 |                 left, right = (raw.decode("utf-8-sig").replace("\r\n", "\n") for raw in (target_raw, source_raw))
       68 |                 if left == right:
       69 |                     state = "ENCODING_OR_LINE_ENDING_ONLY_REVIEW_REQUIRED"
       70 |                 elif left == right.replace("agentic_engineering_os_px", "engineering-bootstrap"):
       71 |                     state = "NAMESPACE_ONLY_REVIEW_REQUIRED"
       72 |             except UnicodeError:
>>>    73 |                 pass
       74 |         rows.append({"path":name, "state":state,
       75 |             "target_tracking":"tracked" if name in tracked else "untracked" if name in untracked else "absent",
       76 |             "target_sha256":digest(target_raw), "source_sha256":digest(source_raw),
```

## 8. `da8b8bf9a18530b3654c` — python-pass

- **File**: `scripts/regenerate_projections.py:253`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `  def before_release(custody) (line 201)`

```python
      247 |                 "workspace_resource_id": workspace.resource_id, "process_resource_id": resource_id}
      248 |             if primary is None:
      249 |                 raise
      250 |             try:
      251 |                 BaseException.add_note(primary, "Projection custody closure remains uncertain: " + type(closure_error).__name__)
      252 |             except BaseException:
>>>   253 |                 pass
      254 |     return {"label": label, "script": script, "argv": list(argv),
      255 |         "exit_code": result.exit_code if result.status == "exited" and result.exit_code is not None else 1,
      256 |         "process_exit_code": result.exit_code,
```

## 9. `5836c6790b28317fd72f` — python-pass

- **File**: `tests/test_file_lock_thread_custody.py:43`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `  def compete() (line 38)`

```python
       37 |     contender = locks.FileLock(path, timeout_seconds=0.04)
       38 |     def compete():
       39 |         try:
       40 |             with contender:
       41 |                 errors.append("entered")
       42 |         except locks.FileLockTimeout:
>>>    43 |             pass
       44 |         except BaseException as error:
       45 |             errors.append(repr(error))
       46 |     with locks.FileLock(path) as owner:
```

## 10. `32c47d5ee6c78ff9128d` — python-pass

- **File**: `tests/test_gemini_protocol.py:69`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `    def close(self): pass (line 69)`

```python
       63 |         def __init__(self): self.calls=[]
       64 |         def open(self, **request):
       65 |             self.calls.append({k:v for k,v in request.items() if k != 'credential'})
       66 |             payload={'responseId':'gemini-fixture-response','candidates':[{'content':{'parts':[{'text':'hello'}]},'finishReason':'STOP'}],
       67 |                      'usageMetadata':{'promptTokenCount':3,'candidatesTokenCount':1}}
       68 |             return self, io.BytesIO(('data: '+json.dumps(payload)+'\n\n').encode())
>>>    69 |         def close(self): pass
       70 |     monkeypatch.setattr(owner,'RecordingTransport',NativeRecordingTransport)
       71 |     f = owner.remote_group_fixture(configured,monkeypatch)
       72 |     result = run(f)
```

## 11. `24643f758539402a5df4` — python-pass

- **File**: `tests/test_gremlin_composition.py:205`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `    def delete(self, target) (line 170)`

```python
      199 |                 nanny_authority_id="local-nanny",
      200 |                 recovery_authority_id="local-recovery",
      201 |             ),
      202 |             backend=MemoryBackend(),
      203 |         )
      204 |     except FileExistsError:
>>>   205 |         pass
      206 |     else:
      207 |         raise AssertionError("recommissioning overwrote a commissioned identity")
      208 | 
```

## 12. `d2292d61cf02528667b0` — python-pass

- **File**: `tests/test_model_pool.py:921`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def test_native_pool_context_exit_cannot_grant_teardown_authority(native_pool_fixture) (line 916)`

```python
      915 | 
      916 | def test_native_pool_context_exit_cannot_grant_teardown_authority(native_pool_fixture):
      917 |     owner,profiles,physical,calls,state=native_pool_fixture
      918 |     physical['a']='loaded'
      919 |     with pytest.raises(PermissionError):
      920 |         with owner().open_model_pool('session',profiles):
>>>   921 |             pass
      922 |     assert physical['a']=='loaded'
      923 |     assert not [x for x in calls if x[0]=='POST']
      924 | 
```

## 13. `521db789e4072ff54b39` — unimplemented-error

- **File**: `tests/test_release_artifacts.py:1378`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def test_evidence_symlink_is_rejected_outright() -> None (line 1370)`

```python
     1372 |     (root / "evidence").mkdir()
     1373 |     outside = Path(tempfile.mkdtemp()) / "outside.bin"
     1374 |     outside.write_bytes(b"\x00secret")
     1375 |     link = root / "evidence/linked.bin"
     1376 |     try:
     1377 |         link.symlink_to(outside)
>>>  1378 |     except (OSError, NotImplementedError):
     1379 |         pytest.skip("symlink creation unavailable on this platform")
     1380 |     result = classify_tree(root)
     1381 |     assert not result["valid"]
```

## 14. `75fbf62e66aac2c23688` — python-pass

- **File**: `tests/test_release_process_custody.py:99`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def test_nested_command_envelope_is_authoritative_and_shared() (line 78)`

```python
       93 |     budget = release_process_custody.release_command_budget(180)
       94 |     assert budget["total_timeout_seconds"] == 180
       95 |     assert budget["total_timeout_seconds"] < envelope["authority_expiry_seconds"]
       96 |     try:
       97 |         test_profiles.nested_command_timeout_envelope(0)
       98 |     except ValueError:
>>>    99 |         pass
      100 |     else:
      101 |         raise AssertionError("nonpositive child budget must be refused")
      102 |     # A stale clock is never reset after spawn: the expiry is computed once
```

## 15. `8397df4df4a313d916c2` — unimplemented-error

- **File**: `tests/test_tie_fusion.py:139`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def test_linked_experience_log_is_refused(project) (line 127)`

```python
      133 |     victim = project / "outside.txt"
      134 |     victim.write_text('{"outcome": "success", "run_id": "forged"}\n', encoding="utf-8")
      135 |     log = project / "orchestration/workflows/wf_linked/memory/usage.jsonl"
      136 |     log.parent.mkdir(parents=True)
      137 |     try:
      138 |         log.symlink_to(victim)
>>>   139 |     except (OSError, NotImplementedError):
      140 |         pytest.skip("host cannot create symlinks for this check")
      141 |     fused = um.fuse_tie_experience(project, ({"kind": "workflow", "identity": "wf_linked"},))
      142 |     subject = fused["subjects"][0]
```

## 16. `5eeb652f9aafbc7816f8` — python-pass

- **File**: `tests/test_workflow_worker.py:141`
- **Audit classification**: `unreviewed`
- **Suggested owner**: `None`
- **Enclosing definition**: `def test_host_custody_state_path_accepts_only_the_canonical_workflow_ledger(tmp_path) (line 128)`

```python
      135 |     assert resolved is not None and resolved.name == "resources.json"
      136 |     # A missing ledger fails closed instead of admitting an unproven authority.
      137 |     try:
      138 |         _host_custody_state_path({"containment_resource_state_path": str(
      139 |             canonical_root / "absent.json")}, tmp_path)
      140 |     except OSError:
>>>   141 |         pass
      142 |     else:
      143 |         raise AssertionError("a missing custody ledger was admitted")
      144 |     # A file outside the canonical workflow state is never an admitted authority.
```

---

## Stale reviews (source moved; need re-review or retirement)

- `266d8a3d998a21653f2a` — `runtime/release_boundary.py:45` rule=`python-pass`
- `b7848e542482bf21a1a2` — `scripts/benchmark_local_models.py:65` rule=`python-pass`
- `f0cab86683b39fd985ee` — `scripts/build_release_successor_configs.py:708` rule=`python-pass`
- `3cf905571dbe8a83b65f` — `scripts/certify_local_model_profiles.py:59` rule=`python-pass`
