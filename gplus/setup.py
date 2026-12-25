"""Explicit user-scoped registration through the host's CLI."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from .contracts import plan, read_json, require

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


def command(file, provider="local", model="", job=None, instance="manual"):
    file = file.resolve(strict=True)
    plan(read_json(file), file.parent)
    if getattr(sys, "frozen", False):
        prefix = [sys.executable]
    else:
        prefix = [sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "launch.py")]
    from .worker import pin, command as worker_command
    extra = ["--instance",instance]
    if provider != "local":
        worker_command(provider,model)
        extra.extend(["--provider",provider,"--model",model])
    if job:
        stamp = pin(read_json(file),file.parent,job,provider,model)
        extra.extend(["--share",job,"--pin",stamp])
    return prefix + ["mcp", *extra, str(file)]


def install(client, file=None, provider="local", model="", job=None):
    args = command(file if file else example(),provider,model,job,client)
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
