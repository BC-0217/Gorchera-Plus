"""Small durable scheduler: admit ready work only, never replay uncertain submissions."""
import os
import json
import time
from collections import Counter
from pathlib import Path
from .contracts import canonical, digest, git, plan, read_json, require, bounded

def classify(job):
    status=job.get("status","unknown")
    if status=="done": return "done"
    messages=[job.get("failure_reason") or ""]
    messages.extend(str(x.get("blocked_reason") or "") for x in job.get("steps") or [])
    messages.extend(str(x.get("message") or "") for x in job.get("events") or []
                    if x.get("kind") in ("job_blocked","job_failed","worker_failed"))
    msg="\n".join(messages).lower()
    if "not allowlisted" in msg: return "policy"
    if "executable file not found" in msg: return "environment"
    if "assertionerror" in msg: return "assertion"
    if any(x in msg for x in ("rate limit","usage limit","quota exhausted")): return "quota"
    if "timeout" in msg: return "timeout"
    if "evaluator failed" in msg: return "evaluation"
    if any(x in msg for x in ("검증","빌드","테스트","contract","verification","self-check")): return "contract-review"
    return status

def audit(items):
    counts, usage = Counter(), Counter()
    missing=0
    for job in items:
        code=classify(job)
        counts[code]+=1
        tokens=(job.get("token_usage") or {}).get("total_tokens")
        if isinstance(tokens,int): usage[code]+=tokens
        else: missing+=1
    return {"jobs":len(items),"outcomes":dict(counts),"reported_tokens":dict(usage),
            "missing_usage":missing}

def review(packet):
    """Compare user-supplied rounds; no model is silently called or counted."""
    def evidence(item):
        refs=item["evidence"]
        return isinstance(refs,list) and refs and all(isinstance(x,str) and x.strip() for x in refs)
    votes=packet["opinions"]
    ids={v["id"] for v in votes}
    require(len(ids)==len(votes)>=2,"need independent reviewers")
    for v in votes:
        require(v["position"].strip() and evidence(v) and v["actual_model"].strip() and v["actual_model"]==v["requested_model"],
                "missing evidence or model mismatch")
    for group in ["challenges","responses"]:
        for item in packet[group]:
            require({item["from"],item["to"]}<=ids and item["from"]!=item["to"]
                    and item["text"].strip() and evidence(item),"invalid review exchange")
    questions={(x["from"],x["to"]) for x in packet["challenges"]}
    require({a for a,b in questions}==ids and {b for a,b in questions}==ids,"incomplete cross-review")
    require(len(questions)==len(packet["challenges"]),"combine each pair's questions into one exchange")
    answers={(x["to"],x["from"]) for x in packet["responses"]}
    require(answers==questions and len(answers)==len(packet["responses"]),"unanswered challenge")
    require(packet["decision"].strip() and isinstance(packet.get("unresolved"),list),"record decision and dissent")
    return {"reviewers":len(ids),"exchanges":len(questions),"human_review":bool(packet["unresolved"])}

def save(file,obj):
    stage=file.with_suffix(".tmp")
    with stage.open("w",encoding="utf8") as out:
        out.write(canonical(obj))
        out.flush()
        os.fsync(out.fileno())
    stage.replace(file)

def run(spec,base,folder,approval,engine=None,seconds=120):
    contract=plan(spec,base)
    require(approval==contract["id"],"plan changed: inspect again")
    jobs=contract["jobs"]
    require(engine is not None or not any("args" in j for j in jobs.values()),"engine required")
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    file=folder/(approval+".json")
    lock=folder/"scheduler.lock"
    # A crash leaves a lock deliberately. Reconcile with upstream before removing.
    with lock.open("x") as f: f.write(str(os.getpid()))
    try:
        state=read_json(file) if file.exists() else {i:{"status":"pending"} for i in jobs}
        require(set(state)==set(jobs),"corrupt state")
        until=time.monotonic()+seconds
        while True:
            for i,row in state.items():
                if row["status"]!="running": continue
                result=engine.call("status",job_id=row["upstream"],compact=False)
                require(result["id"]==row["upstream"],"mismatched status")
                if result["status"] in ("done","failed","blocked","cancelled","canceled"):
                    row.update(status=result["status"],reason=classify(result),
                               tokens=(result.get("token_usage") or {}).get("total_tokens"))
                    if result["status"]=="done":
                        # Keep command results separate from the worker's own claims.
                        events={e.get("kind") for e in result.get("events") or []}
                        if "engine_verification_recorded" not in events:
                            row.update(status="blocked",reason="missing-engine-evidence")
                    save(file,state)
            if time.monotonic()>=until: break
            active=sum(r["status"] in ("running","submitting") for r in state.values())
            progress=False
            for i,j in jobs.items():
                row=state[i]
                if row["status"]!="pending" or active>=contract["slots"]: continue
                if not all(state[n]["status"]=="done" for n in j["needs"]): continue
                require(plan(spec,base)["id"]==approval,"inputs changed while waiting")
                if "args" not in j:
                    if j["mode"]=="review":
                        name=next(iter(j["inputs"]))
                        raw=bounded(Path(j["workspace"]),name).read_bytes()
                        import hashlib
                        require(hashlib.sha256(raw).hexdigest()==j["inputs"][name],"review packet changed")
                        packet=json.loads(raw)
                        report=review(packet)
                        row.update(**report,status="blocked" if report["human_review"] else "done")
                    elif j["mode"]=="verify" and j["inputs"]!=j["accept"]:
                        row.update(status="blocked",reason="hash mismatch")
                    else:
                        row.update(status="done",files=len(j["inputs"]),snapshot=digest(j["inputs"]))
                else:
                    for other in engine.call("list_jobs") or []:
                        if other["status"] not in ("done","failed","cancelled","canceled"):
                            for key in ["requested_workspace_dir","workspace_dir"]:
                                if other.get(key):
                                    a,b=Path(other[key]).resolve(),Path(j["workspace"])
                                    require(not a.is_relative_to(b) and not b.is_relative_to(a),"workspace already assigned")
                    row.update(status="submitting")
                    save(file,state)
                    result=engine.call("start_job",**j["args"])
                    require(result.get("id"),"no job id; reconcile manually")
                    row.update(status="running",upstream=result["id"])
                    active+=1
                progress=True
                save(file,state)
            if not progress:
                if not any(r["status"]=="running" for r in state.values()): break
                time.sleep(min(1,max(0,until-time.monotonic())))
        return state
    finally:
        lock.unlink()

def handoff(state):
    # No paths, goals, prompts, account names or file contents.
    return {"goal":"Gorchera Plus verification summary",
            "change_summary":canonical(dict(Counter(r["status"] for r in state.values()))),
            "evidence_refs":["sha256:"+digest(state)],
            "remaining_checks":["Review incomplete jobs"] if any(r["status"]!="done" for r in state.values()) else [],
            "risks":["Status is not a code review."],"next_action":"Check original evidence before accepting."}
