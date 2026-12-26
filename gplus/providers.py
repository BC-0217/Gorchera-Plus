"""Operator-only Provider Manager profile; no command or profile edits via MCP."""
from collections import Counter
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time

from .contracts import digest, read_json, require
from .connectors import CLI, adapters
from .scheduler import SPECIALTIES, parse_workers
from .worker import command


def home():
    return Path.home()/".gorchera-plus"/"providers"


def atomic(path, item):
    data = json.dumps(item, ensure_ascii=False, indent=2, allow_nan=False)+"\n"
    atomic_text(path,data)


def atomic_text(path,data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix=".stage-", delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def identity(profile):
    # Do not allow an edit to grant a new destination or change any executable.
    return digest(["providers-v1", sorted(row["id"] for row in profile["workers"]),
                   profile.get("adapters"), profile.get("adapters_pin")])


def validate_profile(profile, expected=None):
    require(isinstance(profile,dict) and set(profile) in (
        {"slots","workers"},{"slots","workers","adapters","adapters_pin"}), "Invalid profile")
    rows = profile["workers"]
    require(type(profile["slots"]) is int and 1 <= profile["slots"] <= 8 and
            isinstance(rows,list) and 1 <= len(rows) <= 16, "전체 슬롯 1~8, 모델 1~16개가 필요합니다.")
    for r in rows:
        require(isinstance(r,dict) and set(r)=={"id","enabled","capacity","priority","specialty"}
                and isinstance(r["id"],str) and r["id"].count(":")==1
                and type(r["enabled"]) is bool and type(r["priority"]) is int and 1 <= r["priority"] <= 9
                and type(r["capacity"]) is int and 1 <= r["capacity"] <= 8
                and r["specialty"] in SPECIALTIES, "모델, 동시 수(1~8), 우선순위(1~9)를 확인하세요.")
    require(not expected or identity(profile)==expected, "Provider list changed; export MCP again")
    if "adapters" in profile:
        path = profile["adapters"]
        require(isinstance(path,str) and Path(path).is_absolute() and
                not path.startswith(("//","\\\\")) and isinstance(profile["adapters_pin"],str),
                "Use a reviewed local adapters file")
    config = adapters(profile.get("adapters"),profile.get("adapters_pin"))
    workers = parse_workers([f"{r['id']}:{r['capacity']}" for r in rows],config)
    for i,(w,row) in enumerate(zip(workers,rows)):
        require(w.provider != "agy" or w.model.startswith("gemini-"), "agy에는 Gemini 모델 ID를 입력하세요.")
        workers[i] = replace(w,enabled=row["enabled"],priority=row["priority"],specialty=row["specialty"])
    return workers, config


def profile_at(folder):
    path = folder/"providers.json"
    require(path.is_file() and path.stat().st_size<=32768, "저장된 모델 설정을 확인하세요.")
    return read_json(path)


def save_profile(folder, profile, revision):
    validate_profile(profile)
    path = folder/"providers.json"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Serialize writers. Never overwrite a different manager's intervening edit.
    lock = folder/"save.lock"
    handle = lock.open("xb")
    try:
        current = digest(profile_at(folder)) if path.exists() else None
        require(current==revision, "다른 창에서 설정을 변경했습니다. 다시 불러오세요.")
        atomic(path,profile)
    finally:
        handle.close()
        lock.unlink(missing_ok=True)
    return digest(profile)


def init_profile(folder, specs, slots=2, enable=False, adapter_file=None):
    """Standalone setup; no GUI, account access, provider calls or overwrites."""
    config = adapters(adapter_file)
    workers = parse_workers(specs,config)
    obj = {"slots":slots, "workers":[dict(id=w.key,capacity=w.capacity,priority=5,
                                         specialty="any",enabled=enable) for w in workers]}
    if config:
        obj.update(adapters=str(Path(adapter_file).resolve(strict=True)),adapters_pin=digest(config))
    save_profile(folder,obj,None)
    return obj


def managed_config(exe, folder=None, plan_path=None):
    """Return a new MCP entry, never edit the user's registered server."""
    folder = folder or home()
    profile = profile_at(folder)
    validate_profile(profile)
    if not plan_path:
        template = read_json(Path(__file__).resolve().parents[1]/"examples"/"plan.json")
        template["policy"]["slots"] = 8
        plan_path = folder/"plan.json"
        if not plan_path.exists():
            atomic(plan_path,template)
        require(read_json(plan_path)==template,"관리용 예제 계획이 변경되었습니다.")
        # The example references review.json next to the plan.
        source = Path(__file__).resolve().parents[1]/"examples"/"review.json"
        target = folder/"review.json"
        if not target.exists():
            with target.open("xb") as out:
                out.write(source.read_bytes())
        require(target.read_bytes()==source.read_bytes(),"관리용 예제 입력이 변경되었습니다.")
    from .contracts import plan
    plan_path = Path(plan_path).resolve(strict=True)
    plan(read_json(plan_path),plan_path.parent)
    if exe:
        launcher = [str(Path(exe).resolve(strict=True))]
    else:
        launcher = [sys.executable,"-I",str(Path(__file__).resolve().parents[1]/"launch.py")]
    args = launcher[1:]+["mcp","--manager-pin",identity(profile),str(plan_path)]
    return {"mcpServers":{"gorchera-plus-managed":{"command":launcher[0],"args":args}}}


def codex_entry(config):
    entry = config["mcpServers"]["gorchera-plus-managed"]
    command_json = json.dumps(entry["command"],ensure_ascii=False)
    args_json = json.dumps(entry["args"],ensure_ascii=False)
    return f"[mcp_servers.gorchera-plus-managed]\ncommand = {command_json}\nargs = {args_json}\n"


class Managed:
    def __init__(self, folder, pin, limit):
        require(isinstance(pin,str) and len(pin)==64,"Invalid manager pin")
        self.folder,self.pin,self.limit = folder,pin,limit
        obj = profile_at(folder)
        self.workers,self.config = validate_profile(obj,pin)
        self.slots = min(limit,obj["slots"])
        self.error = False
        self.disabled = []
        self.revision = None
        self.stop = threading.Event()
        self.thread = None
        self.status_path = folder/("status-"+pin+".json")

    def refresh(self, native, *, check_paths=True):
        # Called under Native.cv immediately before dispatch, including handoffs.
        try:
            profile = profile_at(self.folder)
            rev = digest(profile)
            if not check_paths and self.revision==rev and not self.error and not profile.get("adapters"):
                return False
            workers,_ = validate_profile(profile,self.pin)
            unavailable = []
            for i,w in enumerate(workers):
                if w.enabled and w.provider in CLI:
                    try:
                        command(w.provider,w.model)
                    except (OSError,ValueError):
                        workers[i] = replace(w,enabled=False)
                        unavailable.append(w.key)
            changed = rev!=self.revision or unavailable!=self.disabled or self.error
            native.pool.workers = {w.key:w for w in workers}
            native.slots = min(self.limit,profile["slots"])
            self.disabled,self.revision,self.error = unavailable,rev,False
            return changed
        except (ValueError,OSError,TypeError,KeyError,RecursionError):
            changed = not self.error
            self.error = True
            return changed

    def report(self, native, online=True):
        with native.cv:
            view = native.snapshot()
            attempts = Counter()
            for job in native.jobs.values():
                for ev in job["events"]:
                    if ev["kind"]=="running":
                        attempts[ev["provider"]+":"+ev["model"]] += 1
            # No prompts, responses, job IDs, tickets, executable paths or account IDs.
            payload = {k:view[k] for k in ("slots","states","workers","holds")}
            payload.update(online=online,at=time.time(),revision=self.revision,
                           invalid=self.error,unavailable=self.disabled,attempts=dict(attempts))
        try:
            atomic(self.status_path,payload)
        except OSError:
            pass  # Telemetry must never repeat or fail an accepted job.

    def start(self,native):
        def watch():
            last = probe_at = 0
            while not self.stop.is_set():
                with native.cv:
                    if native.closing:
                        break
                    probe = time.monotonic()>=probe_at
                    changed = self.refresh(native,check_paths=probe)
                    if probe:
                        probe_at = time.monotonic()+5
                    if changed:
                        native.pump()
                        native.cv.notify_all()
                if changed or time.monotonic()-last>=2:
                    self.report(native)
                    last = time.monotonic()
                self.stop.wait(1)
        self.thread = threading.Thread(target=watch,daemon=True)
        self.thread.start()

    def close(self,native):
        self.stop.set()
        if self.thread:
            self.thread.join(3)
        self.report(native,False)
