import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Setup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="MCP 테스트 ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.env = dict(os.environ, HOME=temp.name, USERPROFILE=temp.name)

    def config(self, *args):
        return subprocess.run([sys.executable, "-I", "-B", str(ROOT / "launch.py"),
                               "install", "json", *args], cwd=self.home, env=self.env,
                              capture_output=True, timeout=10)

    def test_profile_without_manager(self):
        def cli(*args):
            return subprocess.run([sys.executable, "-I", "-B", str(ROOT / "launch.py"),
                                   "profile", *args], cwd=self.home, env=self.env,
                                  capture_output=True, timeout=10)
        init = cli("init", "--worker", "manual:example", "--slots", "3", "--enable")
        self.assertEqual(init.returncode, 0, init.stderr)
        profile = json.loads(init.stdout)
        self.assertTrue(profile["workers"][0]["enabled"])
        self.assertEqual(profile["slots"], 3)
        self.assertNotEqual(cli("init", "--worker", "manual:other").returncode, 0)
        self.assertEqual(json.loads(cli("show").stdout), profile)
        export = self.config("--managed")
        self.assertEqual(export.returncode, 0, export.stderr)
        self.assertIn("--manager-pin", json.loads(export.stdout)["mcpServers"]["gorchera-plus-managed"]["args"])

    def test_portable_stdio(self):
        r = self.config()
        self.assertEqual(r.returncode, 0, r.stderr)
        cfg = json.loads(r.stdout)["mcpServers"]["gorchera-plus"]
        self.assertTrue(Path(cfg["args"][-1]).is_relative_to(self.home))
        review = json.loads((ROOT / "examples" / "review.json").read_bytes())
        requests = [("plus_audit", {"jobs":[{"status":"failed","failure_reason":"timeout"}]}),
                    ("plus_review", {"packet":review}), ("plus_runs", {"file":"unknown"})]
        raw = b"".join(json.dumps(dict(jsonrpc="2.0", method="tools/call", id=i,
                params=dict(name=k, arguments=v))).encode()+b"\n" for i,(k,v) in enumerate(requests))
        reply = subprocess.check_output([cfg["command"], *cfg["args"]], input=raw,
                                        cwd=self.home, env=self.env, timeout=10)
        a, b, c = map(json.loads, reply.splitlines())
        self.assertEqual(json.loads(a["result"]["content"][0]["text"])["outcomes"], {"timeout":1})
        self.assertEqual(json.loads(b["result"]["content"][0]["text"])["exchanges"], 2)
        self.assertIn("error", c)

    def test_modified_demo_preserved(self):
        path = Path(json.loads(self.config().stdout)["mcpServers"]["gorchera-plus"]["args"][-1])
        path.write_bytes(b"custom")
        self.assertNotEqual(self.config().returncode, 0)
        self.assertEqual(path.read_bytes(), b"custom")

    def test_custom_plan(self):
        p = ROOT / "examples" / "plan.json"
        cfg = json.loads(self.config("--plan", str(p)).stdout)
        self.assertEqual(Path(cfg["mcpServers"]["gorchera-plus"]["args"][-1]), p)
        self.assertFalse((self.home / ".gorchera-plus").exists())

    def test_shared_inputs_and_drift(self):
        cfg = json.loads(self.config("--share","inspect").stdout)["mcpServers"]["gorchera-plus"]
        cmd = [cfg["command"], *cfg["args"]]
        p = Path(cmd[-1]).with_name("review.json")
        def rpc(n, name, args):
            return (json.dumps(dict(jsonrpc="2.0", id=n, method="tools/call",
                    params=dict(name="gorchera_"+name,arguments=args)))+"\n").encode()
        with subprocess.Popen(cmd,env=self.env,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            def request(n,name,args):
                proc.stdin.write(rpc(n,name,args))
                proc.stdin.flush()
                return json.loads(proc.stdout.readline())["result"]
            result=request(1,"start_job",{"goal":"check"})
            i=json.loads(result["content"][0]["text"])["id"]
            status=request(2,"status",{"job_id":i,"wait":True})
            self.assertEqual(json.loads(status["content"][0]["text"])["status"],"done")
            p.write_bytes(b"{}")
            self.assertTrue(request(3,"start_job",{"goal":"changed"})["isError"])
            proc.stdin.close()
            proc.wait(timeout=5)
        r=subprocess.run(cmd,input=b"",env=self.env,capture_output=True,timeout=5)
        self.assertNotEqual(r.returncode,0)
