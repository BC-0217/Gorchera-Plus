"""python -m gplus --help"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

from .contracts import read_json, plan, digest, require
from .workflow import audit, run, handoff, review
from .engine import Engine
from .setup import install
from .native import Native, TOOLS
from .worker import pin, scope, command as worker_command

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
    tools={"plus_preflight":lambda:preflight(spec,base),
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
                        "serverInfo":{"name":"gorchera-plus","version":"0.3.0"}}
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
                for tool in TOOLS.values():
                    item=tool.copy()
                    if item["name"] in ("gorchera_start_job","gorchera_start_chain"):
                        mode="Local validation only; no goal implementation." if native.provider=="local" else (
                            "Uses "+native.provider+" "+native.model+"; obtain consent before submitting.")
                        item["description"]=mode+" "+item["description"]
                    result["tools"].append(item)
            elif method=="tools/call":
                params=req["params"]
                args=params.get("arguments",{})
                name=params["name"]
                require(isinstance(args,dict),"expected object")
                if name in TOOLS:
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
    p.add_argument("--provider",choices=("local","codex","claude"),default="local")
    p.add_argument("--model",default="")
    p.add_argument("--share",help="Pin and share text files of one inspect job")

def main():
    parser=argparse.ArgumentParser(description="Local-first Gorchera companion")
    sub=parser.add_subparsers(dest="cmd",required=True)
    setup=sub.add_parser("install",help="Register a local MCP server or print JSON")
    server_options(setup)
    setup.add_argument("client",choices=("codex","claude","json"))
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
            p.add_argument("--instance",default="manual",choices=("manual","codex","claude","json"))
        if name=="run":
            p.add_argument("--approve",required=True)
            p.add_argument("--engine",help="separately installed Gorchera binary")
            p.add_argument("--seconds",type=int,default=120,choices=range(1,3601),metavar="1..3600")
    a=parser.parse_args()
    if a.cmd=="install":
        print(json.dumps(install(a.client,a.plan,a.provider,a.model,a.share), indent=2))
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
        if a.provider!="local":
            worker_command(a.provider,a.model)
        def guard():
            if a.provider=="local" and not a.share:
                require(read_json(a.file)==obj,"Plan changed")
                plan(obj,base)
            if a.share:
                require(a.pin and a.pin==pin(read_json(a.file),base,a.share,a.provider,a.model),
                        "Input drift: recheck files and register again")
        files,entry=scope(obj,base,a.share)
        if a.share:
            require(a.pin==digest([str(base),a.share,entry,files,a.provider,a.model]),"Input pin mismatch")
        slots=obj["policy"].get("slots",2)
        require(type(slots)==int and 1<=slots<=8,"Invalid slots")
        key=digest([str(a.file.resolve()),a.provider,a.model,a.instance,a.share,a.pin])
        root=Path.home()/".gorchera-plus"/"runs"/key
        native=Native(root,files,slots,a.provider,a.model,guard=guard)
        try:
            serve(obj,base,folder,native)
        finally:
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
