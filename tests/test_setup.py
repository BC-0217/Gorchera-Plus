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
