import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from gplus.native import Native, TOOLS
from gplus.worker import verify, invoke, work


def simulate(provider,model,goal,files,stop):
    return dict(summary="proposal",files={"x.py":files["x.py"]+"# edit\n"},hashes={})


class NativeTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(prefix="native 작업 ")
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.n = Native(self.root,{"x.py":"x=1\n"},2,"sim","fixture",simulate)

    def tearDown(self):
        self.n.close()

    def call(self,tool,**kw):
        return self.n.call("gorchera_"+tool,kw)

    def wait(self,i):
        return self.call("status",job_id=i,wait=True,wait_timeout=4)["status"]

    def test_ownership(self):
        self.assertEqual(len(TOOLS),18)
        self.call("start_job",goal="test")
        with self.assertRaises(sqlite3.OperationalError):
            Native(self.root,{})

    def test_replay(self):
        i = self.call("start_job",goal="one",request_id="alpha")["id"]
        self.assertEqual(self.wait(i),"review")
        self.n.close()
        self.n = Native(self.root,{"x.py":"x=1\n"},2,"sim","fixture",simulate)
        self.assertEqual(i,self.call("start_job",goal="one",request_id="alpha")["id"])
        with self.assertRaises(ValueError):
            self.call("start_job",goal="two",request_id="alpha")
        self.assertEqual(len(self.call("list_jobs")),1)

    def test_decisions(self):
        i=self.call("start_job",goal="test")["id"]
        self.assertEqual(self.wait(i),"review")
        self.assertIn("+# edit",self.call("diff",job_id=i,pathspec="x.py")["diff"])
        self.call("reject",job_id=i,reason="revise")
        self.call("steer",job_id=i,message="explain")
        self.call("retry",job_id=i)
        self.assertEqual(self.wait(i),"review")
        self.assertEqual(self.call("approve",job_id=i)["status"],"done")
        events=self.call("events",job_id=i)
        self.assertEqual(len({x["token"] for x in events if x["kind"]=="running"}),2)
        self.assertEqual(self.n.files["x.py"],"x=1\n")

    def test_chain(self):
        c=self.call("start_chain",goals=[dict(goal=k) for k in "abc"],workspace_dir=".")
        a,b,d=c["jobs"]
        self.assertEqual(self.wait(a),"review")
        self.call("pause_chain",chain_id=c["id"])
        self.call("approve",job_id=a)
        self.assertEqual(self.wait(b),"waiting")
        self.call("skip_chain_goal",chain_id=c["id"])
        self.call("resume_chain",chain_id=c["id"])
        self.assertEqual(self.wait(d),"review")
        self.assertEqual(self.call("artifacts",job_id=d)["files"]["x.py"].count("# edit"),2)
        self.call("approve",job_id=d)
        self.assertEqual(self.call("chain_status",chain_id=c["id"])["status"],"done")
        c=self.call("start_chain",goals=[{"goal":"new"}],workspace_dir=".")
        self.assertEqual(self.call("cancel_chain",chain_id=c["id"])["status"],"cancelled")

    def test_late_callback(self):
        event=threading.Event()
        self.n.runner=lambda *args: (event.wait(3),simulate(*args))[1]
        i=self.call("start_job",goal="test")["id"]
        t=self.n.active[i][0]
        self.call("cancel",job_id=i)
        event.set()
        t.join(3)
        self.assertEqual(self.wait(i),"cancelled")
        with self.assertRaises(ValueError):
            self.call("artifacts",job_id=i)

    def test_interruption(self):
        self.n.runner=lambda *args: (_ for _ in ()).throw(TimeoutError())
        i=self.call("start_job",goal="test")["id"]
        self.assertEqual(self.wait(i),"interrupted")
        with self.assertRaises(ValueError):
            self.call("retry",job_id=i)
        self.n.runner=simulate
        self.call("resume",job_id=i)
        self.assertEqual(self.wait(i),"review")

    def test_parallel_cli(self):
        self.n.runner=work
        script = """import sys,json,time
from pathlib import Path
data=json.loads(sys.stdin.read().split('\\n',1)[1])
p=Path(sys.argv[1])
(p/data['goal']).touch()
for i in range(100):
 if (p/'one').exists() and (p/'two').exists(): break
 time.sleep(.02)
else: sys.exit(3)
print(json.dumps({'summary':'ok','changes':{'x.py':'x=2'}}))
"""
        with patch("gplus.worker.command",return_value=[sys.executable,"-I","-c",script,str(self.root)]):
            jobs=[self.call("start_job",goal=k)["id"] for k in ("one","two")]
            self.assertEqual([self.wait(i) for i in jobs],["review","review"])
        self.assertEqual(self.call("artifacts",job_id=jobs[0])["files"]["x.py"],"x=2")

    def test_boundaries(self):
        for x in [dict(workspace_dir=".."),dict(provider="codex"),dict(engine_test_cmd="anything")]:
            with self.assertRaises(ValueError):
                self.call("start_job",goal="test",**x)
        with self.assertRaises(ValueError):
            verify({},{"new":""})
        with self.assertRaises(SyntaxError):
            verify({"a.py":""},{"a.py":"if"})
        with self.assertRaises(TimeoutError):
            invoke([sys.executable,"-c","import time; time.sleep(10)"],b"x",threading.Event(),.1)

    def test_crash(self):
        script="""import os,sys,time
from gplus.native import Native
n=Native(sys.argv[1],{},runner=lambda *a:time.sleep(12))
n.call('gorchera_start_job',{'goal':'test'})
os._exit(7)
"""
        db=self.root/"crash"
        r=subprocess.run([sys.executable,"-B","-c",script,str(db)],timeout=5)
        self.assertEqual(r.returncode,7)
        n=Native(db,{})
        try:
            self.assertEqual(n.call("gorchera_list_jobs",{})[0]["status"],"interrupted")
            self.assertFalse(n.active)
        finally:
            n.close()
