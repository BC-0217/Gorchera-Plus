"""Single-writer scheduler. State and evidence commit together before acknowledgement."""
import copy
import json
import os
from pathlib import Path
import sqlite3
import threading
import time
import uuid
from .contracts import canonical, digest, require
from .worker import work, diff

TERMINAL = {"done","cancelled","skipped","rejected"}
ACTIVE = {"queued","running","waiting"}
PREFIX = "gorchera_"


def definitions():
    types = {"goal":"string","workspace_dir":"string","job_id":"string","chain_id":"string",
             "message":"string","reason":"string","pathspec":"string","last_n":"integer",
             "wait":"boolean","wait_timeout":"integer","compact":"boolean","provider":"string",
             "request_id":"string","goals":"array"}
    tools = {}
    def add(name, desc, required="", optional=""):
        fields = {k:{"type":types[k]} for k in (required+" "+optional).split()}
        if "goals" in fields:
            fields["goals"]["items"] = {"type":"object","properties":{"goal":{"type":"string"}},
                                          "required":["goal"],"additionalProperties":False}
        tools[PREFIX+name] = dict(name=PREFIX+name, description=desc, inputSchema=dict(
            type="object", properties=fields, required=required.split(), additionalProperties=False))
    add("start_job","Queue a job on the configured provider. May incur costs. Use a unique request_id.", "goal",
        "workspace_dir provider request_id")
    add("start_chain","Sequential goals; accepted proposals feed the next goal. Use '.' for workspace_dir.",
        "goals workspace_dir","request_id")
    add("list_jobs","List local scheduler jobs, newest first.")
    add("status","Job state; wait_timeout in seconds, maximum 30.","job_id","wait wait_timeout compact")
    add("chain_status","Chain state and ordered job IDs.","chain_id","wait wait_timeout")
    for name, text in [("pause_chain","Pause between goals."),("resume_chain","Resume a paused chain."),
                       ("cancel_chain","Cancel unfinished goals."),("skip_chain_goal","Skip next non-running goal.")]:
        add(name,text,"chain_id","reason" if name=="cancel_chain" else "")
    for name,text,other in [
        ("events","Job transition log.","last_n"),("artifacts","Validated proposal, file contents and hashes.",""),
        ("approve","Accept verified proposal in memory only. Does not apply files.",""),
        ("reject","Reject a proposal.","reason"),("retry","Explicit new attempt after failure or rejection.",""),
        ("cancel","Cancel an unfinished job.","reason"),
        ("resume","Requeue an interrupted job only after reconciling external effects.",""),
        ("diff","View proposed unified diff for all or one exact path.","pathspec")]:
        add(name,text,"job_id",other)
    add("steer","Append an instruction before the next attempt.","job_id message")
    return tools


TOOLS = definitions()


def validate(name, args):
    schema = TOOLS[name]["inputSchema"]
    require(isinstance(args,dict) and set(schema["required"]) <= args.keys() <= schema["properties"].keys(),
            "Missing or unsupported argument; inspect tools/list")
    for key,value in args.items():
        kind = schema["properties"][key]["type"]
        require(type(value) is {"string":str,"array":list,"integer":int,"boolean":bool}[kind],
                "Wrong argument type")
        if kind == "string":
            require(0 < len(value.strip()) <= 8000, "Empty or oversized argument")
    require(1 <= args.get("last_n",50) <= 500 and 0 <= args.get("wait_timeout",5) <= 30,
            "Invalid event or wait limit")


class Native:
    def __init__(self, root, files, slots=2, provider="local", model="", runner=work, guard=None):
        self.root = Path(root)
        self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        self.files, self.provider, self.model = files, provider, model
        self.runner, self.guard = runner, guard
        self.slots = slots
        self.active = {}
        self.epoch = uuid.uuid4().hex
        self.cv = threading.Condition()
        self.closing = False
        self.db = sqlite3.connect(self.root/"scheduler.db", timeout=0, check_same_thread=False)
        try:
            self.db.execute("pragma locking_mode=exclusive")
            self.db.execute("pragma synchronous=full")
            self.db.execute("begin exclusive")
            self.db.execute("create table if not exists state (id integer primary key, data text)")
            row = self.db.execute("select data from state where id=1").fetchone()
            self.state = json.loads(row[0]) if row else {"jobs":{}, "chains":{}, "keys":{}}
            for j in self.jobs.values():
                if j["status"] in ("queued","running"):
                    self.mark(j,"interrupted","server restarted; reconcile before resume")
            self.save()
        except BaseException:
            self.db.close()
            raise

    @property
    def jobs(self):
        return self.state["jobs"]

    def save(self):
        try:
            self.db.execute("insert or replace into state values(1,?)",
                            (json.dumps(self.state,allow_nan=False),))
            self.db.commit()
        except Exception:
            self.closing = True
            raise

    def mark(self,j,status,reason=""):
        j["status"] = status
        j["events"].append(dict(kind=status,at=time.time(),attempt=j["attempt"],token=j.get("token"),reason=reason))

    def view(self,j,compact=True):
        result = {k:j[k] for k in ("id","chain_id","status","attempt","goal","provider","model")}
        result["reason"] = j["events"][-1]["reason"]
        if not compact:
            result["events"] = j["events"]
        return result

    def chain(self,c):
        rows = [self.jobs[i] for i in c["jobs"]]
        first = next((j for j in rows if j["status"] not in ("done","skipped")),None)
        status = "cancelled" if c["cancelled"] else "done" if not first else (
            "paused" if c["paused"] else first["status"])
        return dict(id=c["id"],status=status,jobs=c["jobs"],current=first["id"] if first else None)

    def before(self,j):
        if j["chain_id"]:
            ids = self.state["chains"][j["chain_id"]]["jobs"]
            for prev in reversed(ids[:ids.index(j["id"])]):
                if self.jobs[prev]["status"] == "done":
                    return self.jobs[prev]["result"]["files"]
        return self.files

    def pump(self):
        if self.closing:
            return
        for j in self.jobs.values():
            if len(self.active) >= self.slots:
                break
            if j["status"] not in ("waiting","queued"):
                continue
            if j["chain_id"]:
                c = self.state["chains"][j["chain_id"]]
                if c["paused"] or c["cancelled"] or self.chain(c)["current"] != j["id"]:
                    continue
            j["attempt"] += 1
            j["token"] = self.epoch + ":" + uuid.uuid4().hex
            self.mark(j,"running")
            self.save()
            stop = threading.Event()
            t = threading.Thread(target=self.execute,args=(j,stop,j["token"]),daemon=True)
            self.active[j["id"]] = (t,stop)
            t.start()

    def execute(self,j,stop,token):
        try:
            if self.guard:
                self.guard()
            with self.cv:
                inputs = self.before(j)
            result = self.runner(self.provider,self.model,j["goal"],inputs,stop)
            if self.guard:
                self.guard()
            status = "done" if self.provider=="local" else "review"
            reason = ""
        except Exception as exc:
            status = "interrupted" if isinstance(exc,(TimeoutError,OSError,RuntimeError)) else "failed"
            reason = type(exc).__name__ + (": "+str(exc)[:160] if type(exc) is ValueError else "")
        with self.cv:
            if token!=j.get("token") or not token.startswith(self.epoch+":"):
                return
            self.active.pop(j["id"])
            if not stop.is_set() and j["status"]=="running":
                if status in ("done","review"):
                    j["result"] = result
                    self.mark(j,"engine_verification_recorded","file set, SHA-256, Python syntax and JSON where applicable")
                self.mark(j,status,reason)
                self.save()
            self.pump()
            self.cv.notify_all()

    def start(self,kind,a):
        require(a.get("workspace_dir",".")==".","Only the configured workspace '.' is allowed")
        require(a.get("provider",self.provider)==self.provider,"Provider is operator-pinned")
        key = a.get("request_id")
        keys = self.state["keys"]
        if key and key in keys:
            sig, ident = keys[key]
            require(sig==digest([kind,a]),"request_id already used for another payload")
            return ident
        group = kind=="start_chain"
        goals = a["goals"] if group else [{"goal":a["goal"]}]
        require(1 <= len(goals) <= 32 and len(self.jobs)+len(goals)<=500,"Job limit reached")
        for item in goals:
            require(isinstance(item,dict) and set(item)=={"goal"} and isinstance(item["goal"],str)
                    and 0<len(item["goal"].strip())<=8000,"Invalid goal")
        ids = [uuid.uuid4().hex for _ in goals]
        cid = uuid.uuid4().hex if group else None
        if group:
            self.state["chains"][cid] = dict(id=cid,jobs=ids,paused=False,cancelled=False)
        for n,(ident,item) in enumerate(zip(ids,goals)):
            j = dict(id=ident,goal=item["goal"],chain_id=cid,attempt=0,events=[],
                     provider=self.provider,model=self.model)
            self.mark(j,"waiting" if n else "queued")
            self.jobs[ident] = j
        if key:
            keys[key] = [digest([kind,a]),cid or ids[0]]
        return cid or ids[0]

    def cancel(self,j,reason):
        if j["id"] in self.active:
            self.active[j["id"]][1].set()
        self.mark(j,"cancelled",reason)

    def control(self,k,a):
        chains = self.state["chains"]
        if k=="list_jobs":
            return [self.view(j) for j in reversed(list(self.jobs.values()))]
        if k.startswith("start_"):
            if self.guard:
                self.guard()
            ident = self.start(k,a)
            return self.chain(chains[ident]) if k=="start_chain" else self.view(self.jobs[ident])
        if "chain_id" in a:
            c = chains[a["chain_id"]]
            current = self.chain(c)
            if k=="chain_status":
                return current
            require(current["current"] and not c["cancelled"],"Chain already closed")
            j = self.jobs[current["current"]]
            if k=="cancel_chain":
                c["cancelled"] = True
                for i in c["jobs"]:
                    if self.jobs[i]["status"] not in ("done","skipped"):
                        self.cancel(self.jobs[i],a.get("reason",""))
            elif k=="skip_chain_goal":
                require(j["id"] not in self.active,"Pause or cancel the running goal first")
                self.mark(j,"skipped")
            else:
                c["paused"] = k=="pause_chain"
            return self.chain(c)
        j = self.jobs[a["job_id"]]
        status = j["status"]
        if k=="status":
            return self.view(j,a.get("compact",True))
        if k=="events":
            return j["events"][-a.get("last_n",50):]
        if k in ("diff","artifacts"):
            require("result" in j,"No verified result yet")
            if k=="artifacts":
                return j["result"]
            return {"diff":diff(self.before(j),j["result"]["files"],a.get("pathspec"))}
        if k=="cancel":
            require(status not in TERMINAL,"Job already closed")
            self.cancel(j,a.get("reason",""))
        elif k in ("approve","reject"):
            require(status=="review","Expected verified proposal")
            if k=="approve" and self.guard:
                self.guard()
            self.mark(j,"done" if k=="approve" else "rejected",a.get("reason",""))
        elif k=="steer":
            require(status in ("queued","waiting","interrupted","failed","rejected")
                    and len(j["goal"])+len(a["message"])<8000,"Not steerable")
            j["goal"] += "\n"+a["message"]
            self.mark(j,status,"steered")
        else:
            require(status in (("failed","rejected") if k=="retry" else ("interrupted",)),
                    "Check current state; resume interrupted jobs, retry failed/rejected jobs")
            require(j["attempt"]<10,"Attempt cap reached")
            j.pop("result",None)
            self.mark(j,"queued")
        return self.view(j)

    def call(self,name,args):
        validate(name,args)
        k = name[len(PREFIX):]
        with self.cv:
            require(not self.closing,"Scheduler closing")
            result = self.control(k,args)
            if k not in ("list_jobs","status","chain_status","events","diff","artifacts"):
                self.save()
                self.pump()
                self.cv.notify_all()
            elif args.get("wait"):
                end = time.monotonic()+args.get("wait_timeout",5)
                while result["status"] in ("queued","running") and time.monotonic()<end:
                    self.cv.wait(max(0,end-time.monotonic()))
                    result = self.control(k,args)
            return copy.deepcopy(result)

    def close(self):
        with self.cv:
            self.closing = True
            active = list(self.active.values())
            for t,stop in active:
                stop.set()
            for j in self.jobs.values():
                if j["status"] in ("queued","running"):
                    self.mark(j,"interrupted","server shutdown")
            self.save()
        for t,stop in active:
            t.join(10)
        self.db.close()
