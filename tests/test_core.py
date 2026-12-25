import os
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from gplus.contracts import check_command, choose, layers, plan, read_json
from gplus.workflow import run, review, audit, handoff

EX = Path(__file__).resolve().parents[1] / "examples"


class Fake:
    def __init__(self):
        self.history = []
        self.events = [{"kind": "engine_verification_recorded"}]

    def call(self, tool, **kw):
        self.history.append(tool)
        if tool == "list_jobs":
            return []
        if tool == "start_job":
            return {"id": str(len(self.history))}
        assert tool == "status"
        return dict(id=kw["job_id"], status="done", events=self.events)


class Suite(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.file = self.root / "review.json"
        shutil.copyfile(EX / self.file.name, self.file)
        self.spec = read_json(EX / "plan.json")
        self.state = self.root / ".gplus"

    def key(self):
        return plan(self.spec, self.root)["id"]

    def execute(self, engine=None):
        return run(self.spec, self.root, self.state, self.key(), engine)

    def test_local(self):
        result = self.execute()
        self.assertEqual({v["status"] for v in result.values()}, {"done"})
        self.assertNotIn(str(self.root), str(handoff(result)))

    def test_drift(self):
        key = self.key()
        self.file.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "changed"):
            run(self.spec, self.root, self.state, key)

    def test_policy(self):
        self.spec["policy"].update(rules_file="review.json", rules_sha256="0"*64)
        with self.assertRaisesRegex(ValueError, "policy"):
            self.key()

    def test_dependency(self):
        self.file.write_bytes(b"{}")
        r = self.execute()
        self.assertEqual(r["verify"]["status"], "blocked")
        self.assertEqual(r["review"]["status"], "pending")

    def test_cycle(self):
        with self.assertRaises(ValueError):
            layers([dict(id="a", needs=["a"])])

    def test_escape(self):
        self.spec["jobs"][0]["inputs"] = ["../review.json"]
        with self.assertRaises(ValueError):
            self.key()

    def test_review(self):
        p = read_json(self.file)
        p["unresolved"].append("revisit")
        self.assertTrue(review(p)["human_review"])
        p["responses"].pop()
        with self.assertRaises(ValueError):
            review(p)

    def test_commands(self):
        with self.assertRaisesRegex(ValueError, "policy"):
            check_command("python build.py", "build", self.root)
        with patch("gplus.contracts.shutil.which", side_effect=["npm", None]):
            with self.assertRaisesRegex(ValueError, "node"):
                check_command("npm run build", "build", self.root)

    def test_route(self):
        for field in [dict(effort="high"), dict(metered=True), dict(exhausted=True)]:
            with patch("gplus.contracts.shutil.which", return_value="codex"):
                with self.assertRaises(ValueError):
                    choose({"a":dict({"provider":"codex","model":"m","enabled":True,
                                      "metered":False}, **field)}, {"routes":["a"]})

    def test_usage(self):
        r = audit([dict(status="blocked", failure_reason="not allowlisted")])
        self.assertEqual((r["outcomes"], r["missing_usage"]), ({"policy":1}, 1))

    def setup_engine(self):
        for name in ("a", "b"):
            (self.root / name).mkdir()
        self.spec = dict(policy=dict(engine_allowed=True, commands=["go build", "go test"]),
                         profiles={"r":dict(provider="codex", enabled=True, metered=False, model="sample")},
                         jobs=[dict(id=x, mode="implement", workspace=x, writes=["main.go"],
                                    routes=["r"], goal="example", acceptance="test passes",
                                    build="go build", test="go test") for x in ("a","b")])
        for target, fn in [("git", lambda root, *args: str(root) if args[-1]=="--show-toplevel" else ""),
                           ("shutil.which", lambda x: x)]:
            mock = patch("gplus.contracts."+target, side_effect=fn)
            mock.start()
            self.addCleanup(mock.stop)
        return Fake()

    def test_parallel_and_replay(self):
        f = self.setup_engine()
        result = self.execute(f)
        self.assertEqual(f.history[:4], ["list_jobs","start_job"]*2)
        self.assertEqual(result["a"]["status"], "done")
        self.execute(f)
        self.assertEqual(f.history.count("start_job"), 2)

    def test_evidence(self):
        f = self.setup_engine()
        f.events = []
        self.assertEqual(self.execute(f)["a"]["reason"], "missing-engine-evidence")

    def test_uncertain(self):
        f = self.setup_engine()
        self.spec["jobs"].pop()
        with patch.object(f, "call", side_effect=[[], TimeoutError()]):
            with self.assertRaises(TimeoutError):
                self.execute(f)
        self.assertEqual(self.execute(f)["a"]["status"], "submitting")
        self.assertFalse(f.history)

    def test_stdio(self):
        requests = [dict(jsonrpc="2.0", id=i, method=m, params=p) for i,(m,p) in enumerate([
            ("initialize", {}), ("tools/list", {}), ("tools/call", {"name":"plus_preflight"})])]
        lines = subprocess.check_output([sys.executable,"-B","-m","gplus","mcp",str(EX/"plan.json")],
            env={**os.environ,"HOME":str(self.root),"USERPROFILE":str(self.root)},
            input=b"".join(json.dumps(r).encode()+b"\n" for r in requests), timeout=10)
        hello, listing, result = [json.loads(x)["result"] for x in lines.splitlines()]
        self.assertEqual(len(listing["tools"]), 23)
        self.assertEqual(json.loads(result["content"][0]["text"])["layers"][-1], ["review"])
