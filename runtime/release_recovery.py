"""Governed same-input retries preserving the failed attempt and passed prefix.

A recovery is a new attempt, never a replay/reset of an old attempt. Changing
source inputs blocks this transition; no automatic full restart is performed.
"""
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import re
from uuid import uuid4

class RecoveryBlocked(ValueError): pass

SUPPORTED = {"identity", "sections", "full_profile", "validate", "package", "install"}

def _json(path):
    from .archive_io import reject_path_links
    from .json_io import read_bounded_bytes
    reject_path_links(path)
    return json.loads(read_bounded_bytes(path, max_bytes=64*1024*1024))

def _sha(path):
    from .hash_utils import file_sha256
    return file_sha256(path)

def recovery_root(root, candidate):
    return Path(root)/".agentic_engineering_os_px/runtime-core/release/recoveries"/hashlib.sha256(candidate.encode()).hexdigest()

def verify_recovery_history(root, state):
    from .studio_authority import StudioAuthorityStore
    history=state.get("recovery_history",[]);current=state.get("recovery_attempts",{})
    if not history and not current: return []
    if not isinstance(history,list) or not 1<=len(history)<=256 or not isinstance(current,dict):
        raise RecoveryBlocked("Recovery history is malformed or exceeds budget")
    authority=StudioAuthorityStore.open_existing(Path(root));seen=set();by_stage={};bodies=[]
    for row in history:
        ident=row.get("attempt_id");stage=row.get("stage")
        if not isinstance(ident,str) or re.fullmatch("[a-f0-9]{32}",ident) is None or ident in seen or stage not in SUPPORTED:
            raise RecoveryBlocked("Recovery history has duplicate or invalid attempt identity")
        seen.add(ident);receipt=recovery_root(root,state["campaign_id"])/(ident+".json")
        if row.get("receipt")!=receipt.relative_to(root).as_posix() or _sha(receipt)!=row.get("sha256"):
            raise RecoveryBlocked("Recovery receipt path or bytes changed")
        body=authority.verify_receipt(_json(receipt))
        if (body.get("schema_version")!="px.release-stage-recovery/1.0" or body.get("candidate_id")!=state["campaign_id"]
            or body.get("stage")!=stage or body.get("attempt_id")!=ident
            or body.get("release_identity_sha256")!=state.get("identity",{}).get("release_identity_sha256")):
            raise RecoveryBlocked("Recovery receipt does not bind current release identity")
        by_stage.setdefault(stage,[]).append((row,body));bodies.append(body)
    if set(current)!=set(by_stage) or set(state.get("failed_attempt_history",{}))!=set(by_stage):
        raise RecoveryBlocked("Recovery pointer/history denominator differs")
    for stage,rows in by_stage.items():
        if current[stage]!=rows[-1][0] or state["failed_attempt_history"][stage]!=[b["original_failed_campaign_record"] for _,b in rows]:
            raise RecoveryBlocked("Failed campaign history differs from authenticated original attempts")
    return bodies

def verify_journal_history(config, journal):
    from .release_campaign import release_state_relative
    path=config.root/release_state_relative(config.root)
    if not path.is_file(): return
    state=_json(path);bodies=verify_recovery_history(config.root,state)
    expected={}
    for body in bodies:expected.setdefault(body["stage"],[]).append(body["original_failed_journal_record"])
    if journal.get("attempt_history",{})!=expected:
        raise RecoveryBlocked("Failed automation history differs from authenticated original attempts")

def attempt_id(root, stage):
    from .release_campaign import release_state_relative
    path=Path(root)/release_state_relative(root)
    if not path.is_file():return None
    state=_json(path);verify_recovery_history(Path(root),state)
    row=state.get("recovery_attempts",{}).get(stage)
    return row["attempt_id"] if row else None

def stage_config(config, stage):
    ident = attempt_id(config.root, stage)
    if ident is None: return config
    evidence = config.base_evidence_dir or config.evidence_dir
    logs = config.base_log_dir or config.log_dir
    return replace(config,evidence_dir=evidence/"attempts"/ident,log_dir=logs/"attempts"/ident,
        base_evidence_dir=evidence,base_log_dir=logs)

def receipt_path(config, stage):
    base = config.base_evidence_dir or config.evidence_dir
    ident = attempt_id(config.root, stage)
    return (base/"attempts"/ident if ident else base)/(config.candidate_id+"-"+stage+".json")

def owner_log_root(config, stage):
    ident = attempt_id(config.root,stage)
    return config.log_root/"attempts"/ident if ident else config.log_root

def _verify_nested_custody(config, stage, started_utc):
    """The root ledger cannot establish closure of per-command managers.

    An unenrolled suspended child can have no quarantine at all. Conservatively
    inspect every native command ledger in the attempt window for this stage;
    an unrelated overlapping command blocks rather than authorizes a retry.
    """
    from .resource_lifecycle import ResourceManager
    from .archive_io import reject_path_links
    from datetime import datetime
    cutoff = datetime.fromisoformat(started_utc.replace("Z", "+00:00"))
    folder = config.root / ".agentic_engineering_os_px/runtime-core/release/processes"
    reject_path_links(folder)
    for path in sorted(folder.glob("*/resources.json")):
        reject_path_links(path)
        manager = ResourceManager(path)
        for record in manager.ledger.load():
            if (record.resource_type != "process" or record.creator != "native-release-owner"
                    or not record.lane_id.startswith(stage + "-")
                    or datetime.fromisoformat(record.created_at.replace("Z", "+00:00")) < cutoff):
                continue
            if (record.active or record.status != "reclaimed"
                    or record.run_state not in {"completed", "failed", "abandoned"}):
                raise RecoveryBlocked("Nested command custody remains unsettled: " + record.resource_id)
            manager.verify_closed_owned_process(record.resource_id, pid=record.pid,
                                                process_identity=record.process_identity)

def _verify_closed(config, failed, row):
    from .resource_lifecycle import ResourceManager
    from .scope_lease import ScopeLeaseStore
    manager = ResourceManager(config.root/".agentic_engineering_os_px/resource-lifecycle/ledger.json")
    # An exception may omit commands from the journal. Recover only the exact
    # canonical native owner record inside this attempt's time window.
    records = [r for r in manager.ledger.load() if r.run_id == config.candidate_id and
        r.creator == "scripts.run_release_candidate" and r.lane_id.startswith(failed+"-") and
        r.created_at >= row["started_utc"].replace("Z","+00:00")]
    if not records: raise RecoveryBlocked("Failed owner has no retained native custody")
    for record in records:
        if record.active or record.status != "reclaimed" or record.run_state not in {"completed","failed","abandoned"}:
            raise RecoveryBlocked("Failed owner has unsettled native custody")
        manager.verify_closed_owned_process(record.resource_id,pid=record.pid,process_identity=record.process_identity)
    # Durable exclusions never expire away. Recovery must authenticate actual
    # signed closure separately before a held scope can be resolved.
    _verify_nested_custody(config, failed, row["started_utc"])
    if ScopeLeaseStore(config.root).quarantines():
        raise RecoveryBlocked("Held physical scope exclusions must be reconciled first")

def _native_stage_config(config):
    """Load the closed native stage-owner configuration for this candidate."""
    from .release_source_identity import release_configuration_relative
    from scripts.run_release_stage_owner import Config as StageConfig
    return StageConfig.load(config.root / release_configuration_relative(config.candidate_id, "stage-owner"))


def verify_reused_prefix(config, stage, journal, state):
    """Revalidate retained passed evidence; never infer reuse from a status label.

    Native stages are re-derived by the stage owner's postcondition gate and
    cross-checked against native campaign state, journal attempt identity, and
    closed command receipts. The three pre-stage steps have journal-only
    evidence and are not indexed in native campaign state. Missing or
    mismatched evidence raises so the caller fails closed.
    """
    from .certification_contract import STEP_ORDER
    from .release_campaign import STAGES as NATIVE_STAGES
    from scripts.run_release_stage_owner import check
    index = STEP_ORDER.index(stage)
    try:
        stage_cfg = _native_stage_config(config)
    except Exception as error:  # missing/refused native config must never bless reuse
        raise RecoveryBlocked("Native stage-owner configuration is unavailable: " + type(error).__name__)
    native_state = state.get("stages") if isinstance(state, dict) else None
    for name in STEP_ORDER[:index]:
        row = journal["steps"][name]
        if (row.get("status") != "passed" or not isinstance(row.get("attempt_id"), str)
                or re.fullmatch("[a-f0-9]{32}", row["attempt_id"]) is None):
            raise RecoveryBlocked("Retained passed prefix is not entirely passed: " + name)
        if name not in NATIVE_STAGES:
            continue
        native = native_state.get(name) if isinstance(native_state, dict) else None
        if not isinstance(native, dict) or native.get("status") != "passed":
            raise RecoveryBlocked("Retained passed prefix is not entirely passed: " + name)
        commands = row.get("details", {}).get("commands")
        if not isinstance(commands, list) or not commands:
            raise RecoveryBlocked("Retained passed stage has no authenticated command receipts: " + name)
        from .hash_utils import file_sha256
        from .archive_io import reject_path_links
        for command in commands:
            if command.get("exit_code") != 0 or command.get("lifecycle", {}).get("process_tree_closed_verified") is not True:
                raise RecoveryBlocked("Retained passed stage lacks a closed zero-exit command: " + name)
            log = config.root / command["log"]
            reject_path_links(log)
            if not log.is_file() or file_sha256(log) != command.get("log_sha256"):
                raise RecoveryBlocked("Retained passed stage log bytes changed: " + name)
        # Native revalidation: the stage owner re-derives the receipt, its claim,
        # the release identity, source equality and any output evidence itself.
        try:
            outcome = check(stage_cfg, name)
        except Exception as error:
            raise RecoveryBlocked("Retained passed stage failed native revalidation: " + name)
        if not isinstance(outcome, dict) or outcome.get("valid") is not True:
            raise RecoveryBlocked("Retained passed stage failed native revalidation: " + name)
    return list(STEP_ORDER[:index])


def plan_resume(config):
    from .release_campaign import release_state_relative, _validate, release_campaign_status
    from .release_repository_context import verify_source_anchor
    from .certification_contract import STEP_ORDER, RELEASE_STAGE_PHASES
    from scripts.run_release_candidate import ReadOnlyOwners
    if config.identity_kind != "standalone_current_campaign":
        raise RecoveryBlocked("Native current campaign required")
    journal = _json(config.automation_state)
    if journal.get("candidate_id") != config.candidate_id:
        raise RecoveryBlocked("Journal belongs to another candidate")
    rows = journal["steps"]
    failed = [s for s in STEP_ORDER if rows.get(s,{}).get("status") in {"failed", "running"}]
    if len(failed) != 1 or failed[0] not in SUPPORTED:
        raise RecoveryBlocked("One failed or interrupted supported stage is required; no restart will be issued")
    stage = failed[0]; index = STEP_ORDER.index(stage)
    if any(rows.get(s,{}).get("status") != "passed" for s in STEP_ORDER[:index]) or any(s in rows for s in STEP_ORDER[index+1:]):
        raise RecoveryBlocked("Journal is not a contiguous passed prefix and failed stage")
    state = _validate(_json(config.root/release_state_relative(config.root)))
    interrupted = rows[stage]["status"] == "running"
    claim = state.get("active_claim")
    if state.get("campaign_id") != config.candidate_id:
        raise RecoveryBlocked("Native campaign belongs to another candidate")
    if stage == "identity":
        if interrupted:
            raise RecoveryBlocked("Identity interruption cannot be inferred from a native stage claim")
        if (
            state.get("state") != "active"
            or state.get("apply_count") != 1
            or not isinstance(state.get("identity"), dict)
            or claim is not None
        ):
            raise RecoveryBlocked("Native identity state does not match terminal failed identity attempt")
    elif interrupted:
        if (state.get("state") != "active" or state["stages"][stage]["status"] != "claimed"
                or not isinstance(claim, dict) or claim.get("stage") != stage
                or claim.get("claim_id") != state["stages"][stage].get("claim_id")):
            raise RecoveryBlocked("Native claim does not match interrupted journal")
    elif state.get("state") != "failed" or claim is not None or state["stages"][stage]["status"] != "failed":
        raise RecoveryBlocked("Native campaign does not match terminal failed journal")
    # This independently authenticates the file-bytes anchor and LIVE source.
    # Failed state must not bypass source verification.
    verify_source_anchor(config.root,config.source_freeze_reference,require_live=True)
    observed = release_campaign_status(config.root,verify_source=True)
    if not observed["valid"]: raise RecoveryBlocked("Inputs changed: "+str(observed["errors"]))
    from .release_campaign import _repair_campaign
    stage_phase = "revision_reconciled" if stage == "identity" else RELEASE_STAGE_PHASES[stage]
    if _repair_campaign(config.root).get("phase") != stage_phase:
        raise RecoveryBlocked("Repair phase differs from failed stage boundary")
    owners = ReadOnlyOwners(config)
    for name in STEP_ORDER[:index]: owners.verify(name)
    reused = verify_reused_prefix(config, stage, journal, state)
    _verify_closed(config,stage,rows[stage])
    if stage == "install":
        from .release_source_identity import release_private_installation_relative
        if (config.root/release_private_installation_relative(config.candidate_id)).exists():
            raise RecoveryBlocked("Partial installation requires separately admitted custody reconciliation; passed stages stay retained")
    return {"schema_version":"px.release-stage-recovery-plan/1.0","valid":True,"candidate_id":config.candidate_id,
        "stage":stage,"reused_stages":reused,"journal_sha256":_sha(config.automation_state),
        "campaign_sha256":_sha(config.root/release_state_relative(config.root)),"source_freeze":config.source_freeze_reference,
        "retry_authorized":False,"recovery_reason":"interrupted-owner" if interrupted else "terminal-failure"}

def prepare_resume(config, *, admission_event_id, gap_id):
    from .release_process_custody import require_release_admission
    from .operational_gap_ledger import read_snapshot
    from .release_campaign import release_state_relative, _validate
    from .file_lock import FileLock
    from .studio_authority import StudioAuthorityStore
    from .wal_transaction import JsonWal,JsonArtifact
    root=config.root
    require_release_admission(root,admission_event_id,(("read",str(root)),("write",".agentic_engineering_os_px/runtime-core"),
        ("write",str(config.automation_state)),("write",str(root/release_state_relative(root)))))
    snapshot=read_snapshot(root);admission=next(x for x in snapshot["work_admissions"] if x["event_id"]==admission_event_id)
    if admission["gap_id"] != gap_id: raise RecoveryBlocked("Recovery gap differs")
    closed={x["admission_event_id"] for x in snapshot["work_session_closures"]}
    if any(x["event_id"] not in closed and x["event_id"]!=admission_event_id for x in snapshot["work_admissions"]):
        raise RecoveryBlocked("Another owner/session is active")
    def assert_admitted():
        from .operational_gap_ledger import guard_work_admission
        live=read_snapshot(root)
        for row in admission["effect_scopes"]:
            checked=guard_work_admission(live,gap_id=gap_id,effect=row["effect"],scope=row["scope"],admission_event_id=admission_event_id)
            if checked.get("valid") is not True:raise RecoveryBlocked("Recovery work admission is no longer current")
    assert_admitted()
    folder=recovery_root(root,config.candidate_id)
    with FileLock(folder/".recovery.lock",timeout_seconds=10):
        wal=JsonWal(folder/"wal",root,precommit_validator=lambda _:assert_admitted())
        wal.recover()
        plan=plan_resume(config);stage=plan["stage"];ident=uuid4().hex
        state_path=root/release_state_relative(root);state=_json(state_path);journal=_json(config.automation_state)
        old_row=journal["steps"][stage]
        old_stage = (
            state["stages"].get(stage)
            if stage in state["stages"]
            else {"status":"failed","step":"identity","identity_sha256":state["identity"]["release_identity_sha256"]}
        )
        preserved=None
        old_id=old_row.get("attempt_id")
        if not isinstance(old_id,str) or re.fullmatch("[a-f0-9]{32}",old_id) is None:
            raise RecoveryBlocked("Original failed attempt ID is malformed")
        if stage=="package":
            target=folder/"artifacts"/(old_id+"-"+config.artifact.name)
            marker=folder/"artifacts"/(old_id+"-preservation.json")
            authority=StudioAuthorityStore.open_existing(root)
            if marker.exists():
                retained=authority.verify_receipt(_json(marker))
                preserved=retained["artifact"]
                if retained.get("candidate_id")!=config.candidate_id or retained.get("failed_attempt_id")!=old_id or preserved.get("original")!=config.relative(config.artifact) or preserved.get("retained")!=config.relative(target):
                    raise RecoveryBlocked("Artifact preservation intent differs")
            if config.artifact.exists():
                require_release_admission(root,admission_event_id,(("write",str(config.artifact)),))
                from .archive_io import reject_path_links
                reject_path_links(config.artifact);target.parent.mkdir(parents=True,exist_ok=True)
                observed={"original":config.relative(config.artifact),"retained":config.relative(target),"sha256":_sha(config.artifact),"size":config.artifact.stat().st_size}
                if preserved is not None and preserved!=observed:raise RecoveryBlocked("Interrupted preservation source changed")
                preserved=observed
                if target.exists():raise RecoveryBlocked("Both original and preserved artifacts exist; reconcile explicitly")
                if not marker.exists():
                    from .studio_authority import write_json_atomic
                    write_json_atomic(marker,authority.sign_receipt({"schema_version":"px.failed-package-preservation/1.0","candidate_id":config.candidate_id,"failed_attempt_id":old_id,"artifact":preserved}))
                assert_admitted();config.artifact.rename(target)
            if preserved is not None and (not target.is_file() or _sha(target)!=preserved["sha256"] or target.stat().st_size!=preserved["size"]):
                raise RecoveryBlocked("Failed artifact preservation differs")
        body={"schema_version":"px.release-stage-recovery/1.0","candidate_id":config.candidate_id,"stage":stage,
            "attempt_id":ident,"release_identity_sha256":state["identity"]["release_identity_sha256"],
            "source_freeze":plan["source_freeze"],"passed_prefix":plan["reused_stages"],
            "original_failed_journal_record":old_row,"original_failed_campaign_record":old_stage,
            "original_active_claim":state.get("active_claim"),"recovery_reason":plan["recovery_reason"],
            "admission_event_id":admission_event_id,"preserved_artifact":preserved}
        signed=StudioAuthorityStore.open_existing(root).sign_receipt(body)
        receipt=folder/(ident+".json")
        image=json.dumps(signed,indent=2,ensure_ascii=False).encode()+b"\n"
        journal.setdefault("attempt_history",{}).setdefault(stage,[]).append(old_row)
        del journal["steps"][stage]
        reference={"stage":stage,"attempt_id":ident,"receipt":config.relative(receipt),"sha256":hashlib.sha256(image).hexdigest()}
        state.setdefault("recovery_attempts",{})[stage]=reference
        state.setdefault("recovery_history",[]).append(reference)
        state.setdefault("failed_attempt_history",{}).setdefault(stage,[]).append(old_stage)
        if stage in state["stages"]:
            state["stages"][stage]={"status":"pending","claim_id":None}
        state["state"]="active";state["active_claim"]=None
        _validate(state)
        # Match JsonWal's exact serialization instead of predicting JSON bytes.
        from .wal_transaction import BytesArtifact
        artifacts=[JsonArtifact("state",state_path,state),JsonArtifact("state",config.automation_state,journal),BytesArtifact("receipt",receipt,image)]
        expected={config.relative(state_path):plan["campaign_sha256"],config.relative(config.automation_state):plan["journal_sha256"],config.relative(receipt):None}
        wal.commit(artifacts,expected_before=expected)
        return {**plan,"retry_authorized":True,"attempt_id":ident,"receipt":config.relative(receipt)}
