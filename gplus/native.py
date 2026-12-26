"""Single-writer scheduler. State and evidence commit together before acknowledgement."""
import copy
from collections import Counter
from .scheduler import Pool, QuotaExceeded, SPECIALTIES
import json
import os
from pathlib import Path
import sqlite3
import threading
import time
import uuid
from .contracts import canonical, digest, require
from .worker import work, diff, plain_result
from .connectors import text_prompt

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


def pool_tools(workers, managed=False):
    tools = copy.deepcopy(TOOLS)
    if any(w.provider == "manual" for w in workers):
        for name,fields,desc in [
            ("plus_web_request",["job_id"],"Retrieve a manual web handoff for user transfer. No network I/O."),
            ("plus_web_reply",["job_id","ticket","answer"],
             "Record an actual manually retrieved answer for separate review. Never invent a reply.")]:
            tools[name] = dict(name=name,description=desc,inputSchema={"type":"object",
                "required":fields,"properties":{f:{"type":"string"} for f in fields},
                "additionalProperties":False})
    for name in ("start_job","start_chain"):
        tools[PREFIX+name]["inputSchema"]["properties"]["workers"] = {
            "type":"array", "items":{"type":"string"}, "minItems":1,
            "description":"Restrict this job or chain to approved provider:model IDs."}
    tools["plus_start_batch"] = dict(name="plus_start_batch",
        description="Queue independent goals atomically. May incur costs. Approve all destinations first.",
        inputSchema={"type":"object", "required":["request_id","goals"], "additionalProperties":False,
                     "properties":{"request_id":{"type":"string"},
                         "goals":{"type":"array","minItems":1,"maxItems":32,"items":{
                             "type":"object", "required":["goal"], "additionalProperties":False,
                             "properties":{"goal":{"type":"string"},
                                           "workers":{"type":"array","items":{"type":"string"}}}}}}})
    if managed:
        field = {"type":"string","enum":list(SPECIALTIES),
                 "description":"Match this assignment to the configured specialty. Defaults to any."}
        for name in ("gorchera_start_job","gorchera_start_chain"):
            tools[name]["inputSchema"]["properties"]["task_type"] = field
        tools["plus_start_batch"]["inputSchema"]["properties"]["goals"]["items"]["properties"]["task_type"] = field
    tools["plus_scheduler"] = dict(name="plus_scheduler",
        description="Read worker capacities, active jobs and provider holds (Unix seconds; null = unknown).",
        inputSchema={"type":"object", "properties":{}, "required":[], "additionalProperties":False})
    return tools


def validate(name, args, tools=TOOLS):
    schema = tools[name]["inputSchema"]
    require(isinstance(args,dict) and set(schema["required"]) <= args.keys() <= schema["properties"].keys(),
            "Missing or unsupported argument; inspect tools/list")
    for key,value in args.items():
        kind = schema["properties"][key]["type"]
        require(type(value) is {"string":str,"array":list,"integer":int,"boolean":bool}[kind],
                "Wrong argument type")
        if kind == "string":
            limit = 12000 if key == "answer" else 8000
            require(0 < len(value.strip()) <= limit, "Empty or oversized argument")
    require(1 <= args.get("last_n",50) <= 500 and 0 <= args.get("wait_timeout",5) <= 30,
            "Invalid event or wait limit")


class Native:
    def __init__(self, root, files, slots=2, provider="local", model="", runner=work, guard=None, workers=None, recheck=None, manager=None):
        self.root = Path(root)
        self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        self.files, self.provider, self.model = files, provider, model
        self.runner, self.guard = runner, guard
        self.slots = slots
        self.active = {}
        self.manager = manager
        self.tools = pool_tools(workers,manager is not None) if workers else TOOLS
        self.tickets = {}
        self.timer = None
        self.deadline = None
        self.epoch = uuid.uuid4().hex
        self.cv = threading.Condition()
        self.closing = False
        self.closed = threading.Event()
        self.db = sqlite3.connect(self.root/"scheduler.db", timeout=0, check_same_thread=False)
        try:
            self.db.execute("pragma locking_mode=exclusive")
            self.db.execute("pragma synchronous=full")
            self.db.execute("begin exclusive")
            self.db.execute("create table if not exists state (id integer primary key, data text)")
            row = self.db.execute("select data from state where id=1").fetchone()
            self.state = json.loads(row[0]) if row else {"jobs":{}, "chains":{}, "keys":{}}
            self.pool = Pool(workers, self.state.setdefault("holds", {})) if workers else None
            if recheck:
                require(self.pool and recheck in self.pool.holds and self.pool.holds[recheck] is None,
                        "Only recheck a provider with an unknown reset after verifying recovery")
                del self.pool.holds[recheck]
            if self.pool:
                self.pool.expire()
            if self.manager:
                self.manager.refresh(self)
            for j in self.jobs.values():
                if j["status"] in ("queued","running","quota_wait","policy_wait"):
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
        j["events"].append(dict(kind=status,at=time.time(),attempt=j["attempt"],token=j.get("token"),reason=reason,
                                provider=j["provider"],model=j["model"]))

    def view(self,j,compact=True):
        result = {k:j[k] for k in ("id","chain_id","status","attempt","goal","provider","model")}
        result["reason"] = j["events"][-1]["reason"]
        if self.pool:
            result["workers"] = j["workers"]
            if self.manager:
                result["task_type"] = j["task_type"]
        if not compact:
            result["events"] = j["events"]
        return result

    def chain(self,c):
        rows = [self.jobs[i] for i in c["jobs"]]
        first = next((j for j in rows if j["status"] not in ("done","skipped")),None)
        status = "cancelled" if c["cancelled"] else "done" if not first else (
            "paused" if c["paused"] else first["status"])
        return dict(id=c["id"],status=status,jobs=c["jobs"],current=first["id"] if first else None)

    def checkpoint(self,j):
        if j["chain_id"]:
            ids = self.state["chains"][j["chain_id"]]["jobs"]
            for prev in reversed(ids[:ids.index(j["id"])]):
                if self.jobs[prev]["status"] == "done":
                    return self.jobs[prev]
        return None

    def before(self,j):
        prev = self.checkpoint(j)
        return prev["result"]["files"] if prev else self.files

    def counts(self):
        counts = Counter(self.jobs[i]["worker"] for i in self.active)
        counts.update(j["worker"] for j in self.jobs.values() if j["status"]=="awaiting_reply")
        return counts

    def snapshot(self):
        counts = self.counts()
        return dict(slots=self.slots, holds=dict(self.pool.holds),
                    policy_error=bool(self.manager and self.manager.error),
                    workers=[dict(id=k, capacity=w.capacity, active=counts[k],
                                  enabled=w.enabled, priority=w.priority, specialty=w.specialty)
                             for k,w in self.pool.workers.items()],
                    active={i:self.jobs[i]["worker"] for i in self.active},
                    manual_pending={i:j["worker"] for i,j in self.jobs.items() if j["status"]=="awaiting_reply"},
                    states=dict(Counter(j["status"] for j in self.jobs.values())))

    def wake_at_reset(self):
        # A single deadline, not a polling loop. Never touch the DB after close.
        with self.cv:
            if self.closing or threading.current_thread() is not self.timer:
                return
            self.timer = None
            self.deadline = None
            self.pump()
            self.cv.notify_all()

    def schedule_reset(self):
        deadline = min((x for x in self.pool.holds.values() if x is not None), default=None)
        if self.deadline == deadline:
            return
        self.deadline = deadline
        if self.timer:
            self.timer.cancel()
            self.timer = None
        if deadline is not None:
            delay = min(threading.TIMEOUT_MAX / 2, max(0, deadline - time.time()))
            self.timer = threading.Timer(delay, self.wake_at_reset)
            self.timer.daemon = True
            self.timer.start()

    def pump(self):
        if self.closing:
            return
        if self.manager:
            self.manager.refresh(self)
        if self.pool:
            if self.pool.expire():
                self.save()
            counts = self.counts()
            self.schedule_reset()
        for j in self.jobs.values():
            full = len(self.active) >= self.slots
            if full and "plus_web_request" not in self.tools:
                break
            if j["status"] not in ("waiting","queued","quota_wait","policy_wait"):
                continue
            if j["chain_id"]:
                c = self.state["chains"][j["chain_id"]]
                if c["paused"] or c["cancelled"] or self.chain(c)["current"] != j["id"]:
                    continue
            if self.pool:
                eligible = self.pool.matching(j["workers"],j.get("task_type","any"))
                if (self.manager and self.manager.error) or not eligible:
                    if j["status"]!="policy_wait":
                        self.mark(j,"policy_wait","no enabled matching worker or profile changed")
                        self.save()
                    continue
                matching = eligible
                if full:
                    eligible = [k for k in eligible if self.pool.workers[k].provider == "manual"]
                    if not eligible:
                        continue
                worker = self.pool.choose(eligible, counts)
                if not worker:
                    held = all(self.pool.workers[k].provider in self.pool.holds for k in matching)
                    state = "quota_wait" if held else "queued"
                    if j["status"] != state:
                        self.mark(j,state,"provider quota" if held else "waiting for capacity")
                        self.save()
                    continue
                j.update(provider=worker.provider, model=worker.model, worker=worker.key)
                counts[worker.key] += 1
            j["attempt"] += 1
            j["token"] = self.epoch + ":" + uuid.uuid4().hex
            manual = j["provider"]=="manual"
            self.mark(j,"awaiting_reply" if manual else "running")
            prev = self.checkpoint(j)
            if self.pool and prev:
                j["events"][-1]["checkpoint"] = prev["id"]
            self.save()
            if manual:
                continue
            stop = threading.Event()
            t = threading.Thread(target=self.execute,args=(j,stop,j["token"]),daemon=True)
            self.active[j["id"]] = (t,stop)
            try:
                t.start()
            except (RuntimeError,OSError):
                if t.ident is not None:
                    raise
                self.active.pop(j["id"],None)
                if self.pool:
                    counts[j["worker"]] -= 1
                self.mark(j,"failed","worker thread could not start; no submission")
                self.save()
                self.cv.notify_all()

    def task_goal(self,j):
        prev = self.checkpoint(j)
        if self.pool and prev:
            return {"current_goal":j["goal"],
                    "approved_previous_step":{"id":prev["id"],"summary":prev["result"]["summary"]}}
        return j["goal"]

    def manual_exchange(self,name,args):
        j = self.jobs[args["job_id"]]
        require(j["status"]=="awaiting_reply" and j["provider"]=="manual" and not self.files,
                "Expected a pending text-only web job")
        if self.guard:
            self.guard()
        now = time.monotonic()
        ticket = self.tickets.get(j["id"])
        if name=="plus_web_request":
            if not ticket or ticket[1] <= now or ticket[2]!=j["token"]:
                ticket = (uuid.uuid4().hex, now+1800, j["token"])
                self.tickets[j["id"]] = ticket
            return dict(job_id=j["id"],label=j["model"],ticket=ticket[0],prompt=text_prompt(self.task_goal(j)))
        require(ticket and ticket[1]>now and ticket[2]==j["token"] and ticket[0]==args["ticket"],
                "Mismatched or expired handoff; retrieve this job again")
        j["result"] = plain_result(args["answer"],{})
        del self.tickets[j["id"]]
        self.mark(j,"review","Manual response; origin and model not verified")
        self.save()
        self.pump()
        self.cv.notify_all()
        return self.view(j)

    def execute(self,j,stop,token):
        quota = None
        try:
            if self.guard:
                self.guard()
            with self.cv:
                if self.closing or stop.is_set():
                    self.active.pop(j["id"],None)
                    self.pump()
                    self.cv.notify_all()
                    return
                inputs = self.before(j)
                goal,provider,model = self.task_goal(j),j["provider"],j["model"]
            result = self.runner(provider,model,goal,copy.deepcopy(inputs),stop)
            if self.guard:
                self.guard()
            status = "done" if provider=="local" else "review"
            reason = ""
        except QuotaExceeded as exc:
            quota = exc
            status,reason = "failed","provider quota exhausted"
        except Exception as exc:
            status = "interrupted" if isinstance(exc,(TimeoutError,OSError,RuntimeError)) else "failed"
            reason = type(exc).__name__ + (": "+str(exc)[:160] if type(exc) is ValueError else "")
        with self.cv:
            if token!=j.get("token") or not token.startswith(self.epoch+":"):
                return
            self.active.pop(j["id"])
            if self.closing:
                return
            if self.pool and quota is not None:
                self.pool.hold(j["provider"],quota.reset_at)
                if stop.is_set():
                    self.save()
            if not stop.is_set() and j["status"]=="running":
                if self.pool and quota is not None and j["attempt"] < 10:
                    self.mark(j,"quota_exhausted",reason)
                    j["events"][-1]["reset_at"] = self.pool.holds[j["provider"]]
                    status,reason = "queued","handoff after quota refusal"
                if status in ("done","review"):
                    j["result"] = result
                    self.mark(j,"engine_verification_recorded","file set, SHA-256, Python syntax and JSON where applicable")
                self.mark(j,status,reason)
                self.save()
            self.pump()
            self.cv.notify_all()

    def start(self,kind,a):
        require(a.get("workspace_dir",".")==".","Only the configured workspace '.' is allowed")
        if self.pool:
            eligible = self.pool.eligible(a)
        else:
            require(a.get("provider",self.provider)==self.provider,"Provider is operator-pinned")
        key = a.get("request_id")
        keys = self.state["keys"]
        if key and key in keys:
            sig, ident = keys[key]
            require(sig==digest([kind,a]),"request_id already used for another payload")
            return ident
        group = kind=="start_chain"
        batch = kind == "start_batch"
        goals = a["goals"] if group or batch else [{"goal":a["goal"]}]
        require(1 <= len(goals) <= 32 and len(self.jobs)+len(goals)<=500,"Job limit reached")
        choices = []
        for item in goals:
            allowed = {"goal","workers"} if batch else {"goal"}
            if self.manager:
                if batch:
                    allowed.add("task_type")
                row = item if batch else a
                require(isinstance(row,dict) and row.get("task_type","any") in SPECIALTIES,
                        "Unknown task_type")
            require(isinstance(item,dict) and set(item)<=allowed and isinstance(item.get("goal"),str)
                    and 0<len(item["goal"].strip())<=8000,"Invalid goal")
            if self.pool:
                choices.append(self.pool.eligible(item) if batch else eligible)
        ids = [uuid.uuid4().hex for _ in goals]
        cid = uuid.uuid4().hex if group else None
        if group:
            self.state["chains"][cid] = dict(id=cid,jobs=ids,paused=False,cancelled=False)
        for n,(ident,item) in enumerate(zip(ids,goals)):
            j = dict(id=ident,goal=item["goal"],chain_id=cid,attempt=0,events=[],
                     provider=self.provider,model=self.model)
            if self.pool:
                j.update(workers=choices[n],provider=None,model=None)
                if self.manager:
                    j["task_type"] = (item if batch else a).get("task_type","any")
            self.mark(j,"waiting" if group and n else "queued")
            self.jobs[ident] = j
        result = ids if batch else cid or ids[0]
        if key:
            keys[key] = [digest([kind,a]),result]
        return result

    def cancel(self,j,reason):
        self.tickets.pop(j["id"],None)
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
            if k=="start_batch":
                return {"jobs":ident}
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
                self.tickets.pop(j["id"],None)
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
        validate(name,args,self.tools)
        k = "start_batch" if name=="plus_start_batch" else name[len(PREFIX):]
        with self.cv:
            require(not self.closing,"Scheduler closing")
            if name == "plus_scheduler" and self.manager and self.manager.refresh(self):
                self.pump()
                self.cv.notify_all()
            if name == "plus_scheduler":
                return self.snapshot()
            if name in ("plus_web_request","plus_web_reply"):
                return copy.deepcopy(self.manual_exchange(name,args))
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

    def close(self, timeout=10):
        with self.cv:
            if self.closed.is_set() or getattr(self, "_draining", False):
                return
            self._draining = True
            self.closing = True
            if self.timer:
                self.timer.cancel()
            active = list(self.active.values())
            for t,stop in active:
                stop.set()
            for j in self.jobs.values():
                if j["status"] in ("queued","running","quota_wait","policy_wait"):
                    self.mark(j,"interrupted","server shutdown")
            self.save()
            self.cv.notify_all()
        end = time.monotonic() + timeout
        for t,_ in active:
            t.join(max(0, end - time.monotonic()))

        def release():
            for t,_ in active:
                t.join()
            self.db.close()
            self.closed.set()

        if any(t.is_alive() for t,_ in active):
            # Keep exclusive ownership until even a slow runner returns.
            threading.Thread(target=release,daemon=True).start()
        else:
            release()
