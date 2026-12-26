"""Explicit user-scoped registration through the host's CLI."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from .contracts import plan, read_json, require, digest
from .scheduler import parse_workers
from .connectors import adapters, CLI, bridge

NAME = "gorchera-plus"


def example():
    source = Path(__file__).resolve().parents[1] / "examples"
    folder = Path.home() / ".gorchera-plus" / "demo"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name in ("review.json", "plan.json"):
        target = folder / name
        data = (source / name).read_bytes()
        if target.exists():
            require(target.read_bytes() == data, f"Modified demo: {target}. Specify --plan instead.")
        else:
            with target.open("xb") as stream:
                stream.write(data)
    return folder / "plan.json"


def routes(provider, model, specs, config=None, share=None):
    from .worker import command as worker_command
    if specs:
        require(provider == "local" and not model, "Use --worker instead of --provider/--model")
        workers = parse_workers(specs, config)
        for w in workers:
            if w.provider in CLI:
                worker_command(w.provider, w.model)
            elif share:
                require(w.provider != "manual" and not bridge(w.provider,config)
                        and config[w.provider]["output"] != "text",
                        "Do not combine text/web routes with shared files; register a separate pool")
        return "pool", digest([specs,config] if config else specs), workers
    require(not config, "Use adapter files only with --worker")
    if provider != "local":
        worker_command(provider, model)
    return provider, model, None


def command(file, provider="local", model="", job=None, instance="manual", specs=None, adapter_file=None):
    file = file.resolve(strict=True)
    plan(read_json(file), file.parent)
    if getattr(sys, "frozen", False):
        prefix = [sys.executable]
    else:
        prefix = [sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "launch.py")]
    from .worker import pin
    config = adapters(adapter_file)
    provider, model, workers = routes(provider, model, specs, config, job)
    extra = ["--instance",instance]
    if config:
        extra.extend(["--adapters",str(Path(adapter_file).resolve(strict=True)),
                      "--adapters-pin",digest(config)])
    if workers:
        for spec in specs:
            extra.extend(["--worker",spec])
    elif provider != "local":
        extra.extend(["--provider",provider,"--model",model])
    if job:
        stamp = pin(read_json(file),file.parent,job,provider,model)
        extra.extend(["--share",job,"--pin",stamp])
    return prefix + ["mcp", *extra, str(file)]


def install(client, file=None, provider="local", model="", job=None, specs=None, adapter_file=None):
    args = command(file if file else example(),provider,model,job,client,specs,adapter_file)
    config = {"mcpServers": {NAME: {"command": args[0], "args": args[1:]}}}
    if client == "json":
        return config
    cli = shutil.which(client)
    require(cli, f"{client} CLI not found on PATH; use install json for manual configuration")
    if os.name == "nt":
        require(not any(set(x) & set('%!^&|<>()"\r\n') for x in [cli, *args]),
                "Unsupported shell characters in path; use install json")
    def invoke(*params):
        return subprocess.run([cli, "mcp", *params], capture_output=True, timeout=30,
                              stdin=subprocess.DEVNULL)
    if client == "codex":
        current = invoke("list", "--json")
        require(current.returncode == 0, "Cannot inspect Codex configuration")
        entries = json.loads(current.stdout)
        require(isinstance(entries, list) and all(x["name"] != NAME for x in entries),
                "Existing gorchera-plus entry: inspect it first; no overwrite")
        add = ("add", NAME, "--", *args)
    else:
        require(client == "claude", "Unknown client")
        current = invoke("get", NAME)
        require(current.returncode != 0, "Existing gorchera-plus entry; no overwrite")
        require(any(msg in (current.stdout+current.stderr).lower() for msg in
                    (b"no mcp server found", b'no mcp server named "gorchera-plus"')),
                "Cannot confirm Claude entry is absent; use install json")
        add = ("add", "--scope", "user", "--transport", "stdio", NAME, "--", *args)
    result = invoke(*add)
    require(result.returncode == 0, "Registration failed; inspect the client before retrying")
    check = invoke("get", NAME)
    require(check.returncode == 0, "Registration sent, but lookup failed; inspect the client")
    return dict(client=client, registered=NAME, plan=args[-1],
                next="Restart client. Call plus_preflight with {}. No jobs have been submitted.")
