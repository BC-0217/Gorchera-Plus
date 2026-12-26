"""Operator-approved model pool. All mutable scheduling state belongs to Native's lock."""
from dataclasses import dataclass
from datetime import datetime
import json
import re
import time

from .contracts import NAME, require
from .connectors import CLI, WEB, validate_route


@dataclass(frozen=True)
class Worker:
    provider: str
    model: str
    capacity: int = 1
    enabled: bool = True
    priority: int = 5
    specialty: str = "any"

    @property
    def key(self):
        return f"{self.provider}:{self.model}"


def parse_workers(specs, config=None):
    approved = set(CLI) | set(WEB) | {"manual"} | set(config or {})
    require(1 <= len(specs) <= 16, "Use 1-16 distinct workers")
    result = {}
    for spec in specs:
        parts = spec.split(":")
        require(len(parts) in (2, 3) and parts[0] in approved
                and NAME.fullmatch(parts[1]) and (len(parts) == 2 or re.fullmatch("[1-8]", parts[2])),
                "Use --worker PROVIDER:MODEL[:1-8] with a configured adapter")
        w = Worker(parts[0], parts[1], int(parts[2]) if len(parts) == 3 else 1)
        validate_route(w, config)
        require(w.key not in result, "Duplicate worker; use a capacity instead")
        result[w.key] = w
    return list(result.values())


class QuotaExceeded(Exception):
    """Only a confirmed provider refusal, never a transport/timeout error."""
    def __init__(self, reset_at=None):
        super().__init__("Provider quota exhausted")
        self.reset_at = reset_at


def reset_time(value):
    try:
        if isinstance(value, str) and re.fullmatch("[0-9]{10}", value):
            value = int(value)
        if isinstance(value, str):
            stamp = datetime.fromisoformat(value)
            if stamp.tzinfo is None:
                return None
            value = stamp.timestamp()
        if type(value) in (int, float) and time.time() < value < 253402300800:
            return value
    except (ValueError, OverflowError, OSError):
        pass
    return None


def check_quota(provider, stdout, stderr, code):
    """Never classify model text, generic 429s, or transient rate limits as quota."""
    try:
        envelope = json.loads(stdout)
    except ValueError:
        envelope = None
    if provider == "claude" and isinstance(envelope, dict) and envelope.get("is_error") is True:
        message = envelope.get("result", "")
        if isinstance(message, str) and re.match(
                r"(?i)^you(?:'|’)ve hit your (?:session |weekly |usage )?limit\b", message):
            raise QuotaExceeded(reset_time(envelope.get("resets_at")))
    if provider in ("gemini","agy") and isinstance(envelope,dict) and not envelope.get("response"):
        err = envelope.get("error")
        if isinstance(err,dict) and err.get("code") in ("QUOTA_EXHAUSTED","USAGE_LIMIT_REACHED"):
            raise QuotaExceeded(reset_time(err.get("resets_at")))
    # Prompts may be echoed to stderr. Only accept a final provider diagnostic;
    # any partial model output makes delivery ambiguous, so do not replay it.
    if not code or stdout.strip() or not stderr.strip():
        return
    line = stderr.strip().splitlines()[-1]
    if provider == "codex" and re.match(r"(?i)^ERROR: you(?:'|’)ve hit your usage limit\b", line):
        raise QuotaExceeded()
    try:
        obj = json.loads(line.removeprefix("ERROR: ").strip())
    except ValueError:
        return
    err = obj.get("error") if isinstance(obj, dict) else None
    if isinstance(err, dict) and (err.get("code") or err.get("type")) in (
            "usage_limit_reached", "quota_exhausted", "insufficient_quota"):
        raise QuotaExceeded(reset_time(err.get("resets_at")))


SPECIALTIES = ("any","code","review","research","writing")


class Pool:
    def __init__(self, workers, holds):
        self.workers = {w.key: w for w in workers}
        self.holds = holds
        self.cursor = 0

    def eligible(self, args):
        automatic = [k for k,w in self.workers.items() if w.provider != "manual"]
        defaults = automatic if automatic and args.get("provider") != "manual" else list(self.workers)
        keys = args.get("workers", defaults)
        require(isinstance(keys, list) and keys and all(
            isinstance(k, str) and k in self.workers for k in keys), "Unknown or empty worker set")
        chosen = [k for k in keys if self.workers[k].provider == args.get(
            "provider", self.workers[k].provider)]
        require(chosen, "No approved worker matches provider")
        return list(dict.fromkeys(chosen))

    def hold(self, provider, reset):
        reset = reset_time(reset)
        # Concurrent refusals in one shared group can omit the deadline.
        # Preserve the latest confirmed future deadline, never invent one.
        old = reset_time(self.holds.get(provider))
        self.holds[provider] = max(old, reset) if old and reset else old or reset

    def expire(self):
        expired = [k for k, v in self.holds.items() if v is not None and v <= time.time()]
        for k in expired:
            del self.holds[k]
        return expired

    def matching(self, keys, task_type):
        return [k for k in keys if self.workers[k].enabled and (
            task_type == "any" or self.workers[k].specialty in ("any", task_type))]

    def choose(self, keys, counts):
        workers = list(self.workers.values())
        free = [(w.priority, (i-self.cursor) % len(workers), i)
                for i,w in enumerate(workers) if w.enabled and w.key in keys
                and w.provider not in self.holds and counts[w.key] < w.capacity]
        if not free:
            return None
        idx = min(free)[2]
        self.cursor = (idx + 1) % len(workers)
        return workers[idx]
