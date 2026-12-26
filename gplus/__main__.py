"""python -m gplus --help"""
import argparse
from functools import partial
import json
import sys
import tempfile
from pathlib import Path

from . import __version__
from .contracts import read_json, plan, digest, require
from .workflow import audit, run, handoff, review
from .engine import Engine
from .setup import install, routes
from .providers import Managed, home, managed_config, init_profile, profile_at
from .native import Native
from .worker import pin, scope, work
from .connectors import CLI, adapters

def output(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def summary(folder):
    return {p.stem:read_json(p) for p in Path(folder).glob("*.json") if len(p.stem)==64}

def monitor(folder):
    import tkinter as tk
    from tkinter import ttk
    w=tk.Tk()
    w.title("Gorchera Plus   /   Local runs")
    w.geometry("890x450")
    head=ttk.Label(w,font=("Segoe UI",14),padding=12)
    head.pack(anchor="w")
    keys=("Plan","Task","State","Evidence / blocker","Reported tokens")
    table=ttk.Treeview(w,columns=keys,show="headings")
    for k,width in zip(keys,(115,160,120,295,135)):
        table.heading(k,text=k)
        table.column(k,width=width)
    table.pack(expand=True,fill=tk.BOTH,padx=12)
    ttk.Label(w,text="Local snapshots • refresh 1 s • unknown usage is not zero",padding=10).pack()
    def tick():
        try:
            data=summary(folder)
            rows=[(p[:10],k,v["status"],v.get("reason") or v.get("upstream") or "",
                   v.get("tokens") if v.get("tokens") is not None else "—")
                  for p,state in data.items() for k,v in state.items()]
            head.configure(text=f"{len(data)} plans    {len(rows)} jobs    {sum(x[2]=='done' for x in rows)} done")
            if table.get_children(): table.delete(*table.get_children())
            for row in rows: table.insert("","end",values=row)
        except (OSError,ValueError,KeyError):
            head.configure(text="Cannot read local state")
        w.after(1000,tick)
    tick()
    w.mainloop()

def serve(spec,base,folder,native):
    # The agent sees a single operator-selected plan; no arbitrary filesystem or shell tools.
    tools={"plus_preflight":lambda:dict(preflight(spec,base),slots=native.slots),
           "plus_runs":lambda:summary(folder),
           "plus_checkpoint_draft":lambda:handoff(read_json(folder/(plan(spec,base)["id"]+".json")))}
    for raw in sys.stdin.buffer:
        ident=None
        try:
            req=json.loads(raw)
            ident=req.get("id")
            if ident is None: continue
            method=req["method"]
            if method=="initialize":
                result={"protocolVersion":"2024-11-05","capabilities":{"tools":{}},
                        "serverInfo":{"name":"gorchera-plus","version":__version__}}
            elif method=="ping": result={}
            elif method=="tools/list":
                result={"tools":[{"name":k,"description":desc,"inputSchema":{"type":"object",
                          "properties":{},"additionalProperties":False}} for k,desc in zip(tools,
                          ["Validate fixed plan (no execution)","Read local job states","Draft a redacted RepoPlane checkpoint"])]}
                for name,field,kind,desc in [
                    ("plus_audit","jobs","array","Group supplied job failures and token totals. No files or providers accessed."),
                    ("plus_review","packet","object","Check supplied review exchanges, not factual correctness. No model calls.")]:
                    result["tools"].append({"name":name,"description":desc,"inputSchema":{
                        "type":"object","properties":{field:{"type":kind}},
                        "required":[field],"additionalProperties":False}})
                for tool in native.tools.values():
                    item=tool.copy()
                    if item["name"] in ("gorchera_start_job","gorchera_start_chain","plus_start_batch"):
                        mode="Local validation only; no goal implementation." if native.provider=="local" else (
                            "Uses "+native.provider+" "+native.model+"; obtain consent before submitting.")
                        if native.pool:
                            mode = ("Configured workers: " + ", ".join(native.pool.workers)
                                    + ". Obtain consent for each selected destination before submitting.")
                            if "plus_web_request" in native.tools:
                                mode += (" manual: labels require a user to transfer text with plus_web_request "
                                         "and plus_web_reply; select explicitly in mixed pools.")
                        item["description"]=mode+" "+item["description"]
                    result["tools"].append(item)
            elif method=="tools/call":
                params=req["params"]
                args=params.get("arguments",{})
                name=params["name"]
                require(isinstance(args,dict),"expected object")
                if name in native.tools:
                    try:
                        data=native.call(name,args)
                    except (KeyError,ValueError) as exc:
                        message="Unknown ID" if isinstance(exc,KeyError) else str(exc)
                        print(json.dumps({"jsonrpc":"2.0","id":ident,"result":{"isError":True,
                            "content":[{"type":"text","text":message}]}}),flush=True)
                        continue
                elif name=="plus_audit":
                    require(set(args)=={"jobs"} and isinstance(args["jobs"],list),"expected jobs")
                    data=audit(args["jobs"])
                elif name=="plus_review":
                    require(set(args)=={"packet"},"expected packet")
                    data=review(args["packet"])
                else:
                    require(not args,"no arguments accepted")
                    data=tools[name]()
                result={"content":[{"type":"text","text":json.dumps(data)}]}
            else: raise ValueError("unknown method")
            reply={"jsonrpc":"2.0","id":ident,"result":result}
        except Exception:
            reply={"jsonrpc":"2.0","id":ident,"error":{"code":-32602,"message":"Invalid request or plan; check locally"}}
        print(json.dumps(reply),flush=True)

def preflight(spec,base):
    p=plan(spec,base)
    return {"id":p["id"],"layers":p["layers"],"slots":p["slots"],
            "routes":{i:j["args"]["role_overrides"] for i,j in p["jobs"].items() if "args" in j}}

def server_options(p):
    p.add_argument("--provider",choices=("local",*CLI),default="local")
    p.add_argument("--model",default="")
    p.add_argument("--worker",action="append",metavar="PROVIDER:MODEL[:SLOTS]",
                   help="Repeat to authorize a parallel AI pool, including quota handoffs")
    p.add_argument("--adapters",type=Path,help="Trusted operator JSON: fixed CLI or local web bridge routes")
    p.add_argument("--share",help="Pin and share text files of one inspect job")

def main():
    parser=argparse.ArgumentParser(description="Local-first Gorchera companion")
    sub=parser.add_subparsers(dest="cmd",required=True)
    profiles=sub.add_parser("profile",help="Configure workers without the optional GUI")
    actions=profiles.add_subparsers(dest="action",required=True)
    create=actions.add_parser("init",help="Create a new profile, never replace one")
    create.add_argument("--worker",action="append",required=True,metavar="PROVIDER:MODEL[:SLOTS]")
    create.add_argument("--slots",type=int,choices=range(1,9),default=2)
    create.add_argument("--adapters",type=Path)
    create.add_argument("--enable",action="store_true",
                        help="Allow these destinations when managed jobs are submitted (may incur costs)")
    actions.add_parser("show",help="Show saved worker settings, not account or CLI credentials")
    setup=sub.add_parser("install",help="Register a local MCP server or print JSON")
    server_options(setup)
    setup.add_argument("client",choices=("codex","claude","json"))
    setup.add_argument("--managed",action="store_true",help="Emit JSON for the saved Provider Manager profile")
    setup.add_argument("--plan",type=Path,help="Use a trusted plan instead of the local demo")
    sub.add_parser("doctor").add_argument("engine")
    for name in ("audit","review","handoff"):
        sub.add_parser(name).add_argument("file",type=Path)
    for name in ("plan","run","dashboard","mcp","status"):
        p=sub.add_parser(name)
        p.add_argument("file",type=Path,help="plan JSON")
        if name=="mcp":
            server_options(p)
            p.add_argument("--pin")
            p.add_argument("--adapters-pin")
            p.add_argument("--manager-pin",help="Operator profile identity from install json --managed")
            p.add_argument("--recheck",choices=CLI,
                           help="Only after independently verifying recovery of an undated quota hold")
            p.add_argument("--instance",default="manual",choices=("manual","codex","claude","json"))
        if name=="run":
            p.add_argument("--approve",required=True)
            p.add_argument("--engine",help="separately installed Gorchera binary")
            p.add_argument("--seconds",type=int,default=120,choices=range(1,3601),metavar="1..3600")
    a=parser.parse_args()
    if a.cmd=="profile":
        folder=home()
        profile=(init_profile(folder,a.worker,a.slots,a.enable,a.adapters)
                 if a.action=="init" else profile_at(folder))
        print(json.dumps(dict(file=str(folder/"providers.json"),slots=profile["slots"],
                              workers=profile["workers"]),indent=2))
        return 0
    if getattr(a,"managed",False) or getattr(a,"manager_pin",None) is not None:
        require(not any((a.share,a.worker,a.model,a.adapters,getattr(a,"pin",None),
                         getattr(a,"adapters_pin",None))) and a.provider=="local",
                "Managed mode cannot be combined with explicit routes or file sharing")
    if a.cmd=="install":
        if a.managed:
            require(a.client=="json","Review managed settings using install json --managed")
            # Keep redirected Windows CLI JSON UTF-8 compatible even on legacy code pages.
            cfg=managed_config(sys.executable if getattr(sys,"frozen",False) else None,plan_path=a.plan)
            print(json.dumps(cfg,indent=2))
            return 0
        print(json.dumps(install(a.client,a.plan,a.provider,a.model,a.share,a.worker,a.adapters), indent=2))
        return 0
    if a.cmd=="doctor":
        with tempfile.TemporaryDirectory() as root, Engine(a.engine,root) as eng:
            output({"server":eng.info,"tools":len(eng.tools),"fresh_jobs":len(eng.call("list_jobs") or [])})
        return 0
    obj=read_json(a.file)
    if a.cmd in ("audit","review","handoff"):
        output({"audit":audit,"review":review,"handoff":handoff}[a.cmd](obj))
        return 0
    base=a.file.resolve().parent
    folder=base/".gplus"
    if a.cmd=="plan": output(plan(obj,base))
    elif a.cmd=="mcp":
        require(not a.adapters or a.adapters_pin, "Use install json to pin the trusted adapter file")
        slots=obj["policy"].get("slots",2)
        require(type(slots)==int and 1<=slots<=8,"Invalid slots")
        manager = None
        if a.manager_pin is not None:
            require(a.instance=="manual","Use one managed server per profile")
            manager = Managed(home(),a.manager_pin,slots)
            config = manager.config
            a.provider,a.model,workers = "managed",a.manager_pin,manager.workers
            slots = manager.slots
        else:
            config = adapters(a.adapters, a.adapters_pin)
            a.provider,a.model,workers = routes(a.provider,a.model,a.worker,config,a.share)
        def guard():
            if config and not manager:
                adapters(a.adapters,a.adapters_pin)
            if a.provider=="local" and not a.share:
                require(read_json(a.file)==obj,"Plan changed")
                plan(obj,base)
            if a.share:
                require(a.pin and a.pin==pin(read_json(a.file),base,a.share,a.provider,a.model),
                        "Input drift: recheck files and register again")
        files,entry=scope(obj,base,a.share)
        if a.share:
            require(a.pin==digest([str(base),a.share,entry,files,a.provider,a.model]),"Input pin mismatch")
        key=(digest(["managed",a.manager_pin]) if manager else
             digest([str(a.file.resolve()),a.provider,a.model,a.instance,a.share,a.pin]))
        root=Path.home()/".gorchera-plus"/"runs"/key
        native=Native(root,files,slots,a.provider,a.model,runner=partial(work,config=config),
                      guard=guard,workers=workers,recheck=a.recheck,manager=manager)
        try:
            if manager:
                manager.start(native)
            serve(obj,base,folder,native)
        finally:
            if manager:
                manager.close(native)
            native.close()
    elif a.cmd=="dashboard": monitor(folder)
    elif a.cmd=="status": output(summary(folder))
    else:
        contract=plan(obj,base)
        require(a.approve==contract["id"],"review plan ID first")
        if any("args" in j for j in contract["jobs"].values()):
            require(a.engine,"--engine required; workers may consume your provider budget")
            folder.mkdir(exist_ok=True)
            with Engine(a.engine,folder) as eng:
                state=run(obj,base,folder,a.approve,eng,a.seconds)
        else: state=run(obj,base,folder,a.approve,seconds=a.seconds)
        output(state)
        return 0 if all(x["status"]=="done" for x in state.values()) else 2
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}",file=sys.stderr)
        sys.exit(1)
