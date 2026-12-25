"""Deterministic preflight. Never execute project commands during planning."""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

BUILD = set("go cargo dotnet make cmake mvn gradle npm pnpm yarn".split())
TEST = set("go cargo dotnet pytest npm pnpm yarn python".split())
NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}")
MODES = {"implement", "fix", "integrate", "inspect", "verify", "review"}
ENGINE = {"implement", "fix", "integrate"}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text("utf-8-sig"))

def bounded(root, name):
    sub = Path(name)
    require(bool(name) and not sub.is_absolute() and ".." not in sub.parts
            and ":" not in name and "\\" not in name, "unsafe path")
    target = (root / sub).resolve(strict=True)
    require(target.is_relative_to(root), "path escapes workspace")
    return target

def snapshot(root, members, budget):
    records = {}
    used = 0
    for name in members:
        p = bounded(root, name)
        require(p.is_file(), "input must be a file")
        used += p.stat().st_size
        require(used <= budget, "input budget exceeded")
        records[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return records

def check_command(cmd, phase, root):
    require(isinstance(cmd, str) and re.fullmatch(r"[a-zA-Z0-9_./ =:@+-]+", cmd), "unsafe command syntax")
    args = cmd.split()
    require(args and args[0] in (BUILD if phase == "build" else TEST),
            phase + " executable not in upstream policy")
    prog = args[0]
    require(shutil.which(prog), prog + " missing from PATH")
    if prog in {"npm", "pnpm", "yarn"}:
        require(shutil.which("node"), "node missing from PATH")
        require((root/"package.json").is_file(), "missing package.json")
        script = args[2] if len(args)>2 and args[1]=="run" else args[1] if len(args)>1 else ""
        require(script in read_json(root/"package.json").get("scripts", {}), "missing package script")
    if prog=="python":
        require(len(args)>1 and all(arg in ("-B","-I","-u") for arg in args[1:-1])
                and args[-1].endswith(".py") and bounded(root,args[-1]).is_file(), "expected a local Python test script")
    return cmd

def git(root, *args):
    r = subprocess.run(["git","-C",str(root),*args],capture_output=True,timeout=8)
    require(r.returncode==0,"isolated jobs require a Git repository with HEAD")
    return r.stdout.decode("utf8","replace").strip()

def choose(profiles, task):
    for name in task["routes"]:
        p = profiles[name]
        if p.get("enabled") is not True or p.get("exhausted",False) is not False: continue
        if p.get("metered",True) is not False and task.get("allow_metered") is not True: continue
        if p.get("effort") or p.get("via"): continue  # upstream cannot pin these
        if p.get("provider") not in ("codex","claude"): continue
        if not shutil.which(p["provider"]): continue
        require(NAME.fullmatch(p["model"]), "invalid model ID")
        return {"provider":p["provider"],"model":p["model"]}
    raise ValueError("no eligible route; unsupported effort/path must use explicit direct supervision")

def layers(jobs):
    todo = {j["id"]:set(j.get("needs",[])) for j in jobs}
    require(len(todo)==len(jobs) and all(NAME.fullmatch(k) for k in todo),"invalid/duplicate job ID")
    result=[]
    while todo:
        ready=sorted(k for k,v in todo.items() if not v)
        require(ready,"cyclic or unknown dependency")
        result.append(ready)
        for k in ready: del todo[k]
        for deps in todo.values(): deps.difference_update(ready)
    return result

def plan(spec, base):
    root = Path(base).resolve(strict=True)
    policy=spec["policy"]
    rules=policy.get("rules",[])
    require(isinstance(rules,list) and all(isinstance(s,str) for s in rules), "bad rules")
    if policy.get("rules_file"):
        text=(root / Path(policy["rules_file"]).expanduser()).read_bytes()
        require(hashlib.sha256(text).hexdigest()==policy.get("rules_sha256"),
                "policy document changed: review mapped rules before dispatch")
    require(isinstance(policy.get("commands",[]),list),"expected command list")
    jobs=spec["jobs"]
    require(0<len(jobs)<=100,"expected 1..100 jobs")
    waves=layers(jobs)
    entries={}
    roots=[]
    for j in jobs:
        mode=j["mode"]
        require(mode in MODES,"unknown mode")
        ws=bounded(root,j.get("workspace","."))
        require(ws.is_dir(),"missing workspace")
        inputs=snapshot(ws,j.get("inputs",[]),min(16777216,policy.get("max_input_bytes",1048576)))
        data={"id":j["id"],"mode":mode,"needs":j.get("needs",[]),"workspace":str(ws),
              "inputs":inputs,"accept":j.get("expected",{})}
        if mode in ENGINE:
            require(policy.get("engine_allowed") is True,"engine disabled by policy")
            require(j.get("verifier","engine")=="engine","executor must not own engine checks")
            require(not any(ws.is_relative_to(p) or p.is_relative_to(ws) for p in roots),
                    "use disjoint engine workspaces")
            roots.append(ws)
            require(Path(git(ws,"rev-parse","--show-toplevel")).resolve()==ws,"use the repository root")
            require(not git(ws,"status","--porcelain"),"commit or isolate dirty inputs before dispatch")
            data["head"]=git(ws,"rev-parse","HEAD")
            require(isinstance(j.get("writes"),list) and j["writes"] and all(re.fullmatch(r"[\w./-]+",x) and not Path(x).is_absolute()
                    and ".." not in Path(x).parts and ".git" not in Path(x).parts for x in j["writes"]),
                    "declare relative owned files")
            for cmd,phase in [(j["build"],"build"),(j["test"],"test")]:
                check_command(cmd,phase,ws)
                require(cmd in policy.get("commands",[]),"command not in local contract")
            routes={r:choose(spec["profiles"],dict(j,routes=j.get("role_routes",{}).get(r,j["routes"])))
                    for r in ("executor","evaluator")}
            require(j["goal"].strip() and j["acceptance"].strip(),"missing goal or acceptance")
            goal="\n".join([j["goal"],"Acceptance: "+j["acceptance"],
                "Owned files: "+canonical(j["writes"]),"Engine owns build and test; worker must not run them.",
                "Report implementation separately from engine evidence.",*rules])
            require(len(goal)<=policy.get("max_prompt_chars",5000),"prompt budget exceeded")
            data["args"]=dict(workspace_dir=str(ws),workspace_mode="isolated",goal=goal,
                provider=routes["executor"]["provider"],role_overrides=routes,
                skip_planning=True,skip_leader=True,strictness_level="normal",
                pipeline_mode={"fix":"balanced","integrate":"full","implement":"light"}[mode],
                max_eval_retries=0,context_mode="minimal",engine_build_cmd=j["build"],engine_test_cmd=j["test"])
        else:
            require(inputs and not any(k in j for k in ("build","test","writes")),
                    "local-only work requires inputs and forbids engine commands/writes")
            if mode=="verify":
                require(set(inputs)==set(data["accept"]) and all(re.fullmatch("[a-f0-9]{64}",x)
                        for x in data["accept"].values()),"expected hashes required")
            if mode=="review": require(len(inputs)==1,"one review packet required")
        entries[j["id"]]=data
    slots=policy.get("slots",2)
    require(type(slots) is int and 1<=slots<=8,"slots must be 1..8")
    return {"id":digest([list(entries),entries,policy]),"jobs":entries,"layers":waves,"slots":slots}
