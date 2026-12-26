import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import time
from unittest import TestCase
from unittest.mock import patch

from gplus.__main__ import serve
from gplus.native import Native
from gplus.scheduler import parse_workers, QuotaExceeded, check_quota, Pool
from gplus.setup import routes
from gplus.worker import work


def proposal(files):
    return dict(summary="ok", files=files, hashes={})


class SchedulerTests(TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(prefix="pool test ")
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.specs = ["codex:a", "codex:b", "claude:c"]
        self.trace = []
        self.n = None

    def start(self, run, slots=2, **kw):
        def instrument(p,m,g,f,s):
            self.trace.append((p,m,g))
            return run(p,m,g,f,s)
        self.n = Native(self.root, {"x.py":"x=1"}, slots, "pool", "fixture",
                        instrument, workers=parse_workers(self.specs), **kw)

    def tearDown(self):
        if self.n:
            self.n.close()

    def call(self, name, **kw):
        return self.n.call(name if name.startswith("plus_") else "gorchera_"+name, kw)

    def wait(self, i):
        return self.call("status",job_id=i,wait=True,wait_timeout=4)["status"]

    def test_continuous_batch(self):
        release = threading.Event()
        ready = threading.Event()
        def run(p,m,g,f,s):
            if g=="slow":
                release.wait(5)
            if g=="last":
                ready.set()
            return proposal(f)
        self.start(run)
        args = dict(request_id="batch",goals=[{"goal":g} for g in ("slow","b","c","last")])
        try:
            ids = self.call("plus_start_batch",**args)["jobs"]
            self.assertTrue(ready.wait(2))
            self.assertEqual(self.call("status",job_id=ids[0])["status"],"running")
            self.assertEqual(self.wait(ids[-1]),"review")
            self.assertEqual(self.call("plus_start_batch",**args)["jobs"],ids)
            self.assertEqual(len(self.trace),4)
            self.assertEqual(self.call("plus_scheduler")["active"],{ids[0]:"codex:a"})
        finally:
            release.set()

    def test_capacity_and_no_head_of_line_block(self):
        self.specs=["codex:a:2","claude:c"]
        release = threading.Event()
        self.start(lambda p,m,g,f,s: (release.wait(4),proposal(f))[1],slots=4)
        try:
            for _ in range(3):
                self.call("start_job",goal="a",workers=["codex:a"])
            self.call("start_job",goal="b")
            view = self.call("plus_scheduler")
            self.assertEqual([w["active"] for w in view["workers"]],[2,1])
            self.assertEqual(view["states"],{"running":3,"queued":1})
        finally:
            release.set()

    def test_handoff_and_unrelated_work(self):
        release = threading.Event()
        failed = threading.Event()
        def run(p,m,g,f,s):
            if g=="busy":
                release.wait(5)
            elif p=="codex":
                f["x.py"]="not verified"
                failed.set()
                raise QuotaExceeded()
            else:
                self.assertEqual(f["x.py"],"x=1")
            return proposal(f)
        self.start(run)
        try:
            a,b = self.call("plus_start_batch",request_id="two",goals=[
                {"goal":"busy"},{"goal":"move"}])["jobs"]
            self.assertTrue(failed.wait(2))
            self.assertEqual(self.wait(b),"review")
            self.assertEqual(self.call("status",job_id=a)["status"],"running")
            events = self.call("events",job_id=b)
            self.assertEqual([e["model"] for e in events if e["kind"]=="running"],["b","c"])
            self.assertEqual(self.call("plus_scheduler")["holds"],{"codex":None})
            i=self.call("start_job",goal="locked",provider="codex")["id"]
            self.assertEqual(self.wait(i),"quota_wait")
            self.call("cancel",job_id=i)
            self.assertEqual(self.wait(i),"cancelled")
        finally:
            release.set()
        self.assertEqual(self.wait(a),"review")

    def test_chain_preserves_approved_checkpoint(self):
        def run(p,m,g,f,s):
            if g=="first":
                return proposal({"x.py":"x=2"})
            self.assertEqual(f["x.py"],"x=2")
            self.assertEqual(g["approved_previous_step"],{"id":a,"summary":"ok"})
            self.assertEqual(g["current_goal"],"second")
            if p=="codex":
                raise QuotaExceeded()
            return proposal(f)
        self.start(run)
        a,b = self.call("start_chain",workspace_dir=".",goals=[
            {"goal":"first"},{"goal":"second"}])["jobs"]
        self.assertEqual(self.wait(a),"review")
        self.call("approve",job_id=a)
        self.assertEqual(self.wait(b),"review")
        self.assertEqual([x[1] for x in self.trace],["a","b","c"])
        self.assertEqual(self.call("artifacts",job_id=b)["files"],{"x.py":"x=2"})

    def test_reset_without_polling(self):
        self.specs=["codex:a"]
        awake=threading.Event()
        def run(p,m,g,f,s):
            if len(self.trace)==1:
                raise QuotaExceeded(time.time()+.35)
            awake.set()
            return proposal(f)
        self.start(run)
        i = self.call("start_job",goal="wake")["id"]
        self.assertEqual(self.wait(i),"quota_wait")
        self.assertTrue(awake.wait(3))
        self.assertEqual(self.wait(i),"review")
        self.assertEqual(self.call("plus_scheduler")["holds"],{})
        self.assertEqual(len(self.trace),2)

    def test_unknown_reset_persistence(self):
        self.specs=["codex:a"]
        self.start(lambda *a: (_ for _ in ()).throw(QuotaExceeded()))
        i = self.call("start_job",goal="hold")["id"]
        self.assertEqual(self.wait(i),"quota_wait")
        self.n.close()
        self.start(lambda *a: proposal({}))
        self.assertEqual(self.call("plus_scheduler")["holds"],{"codex":None})
        self.assertEqual(self.wait(i),"interrupted")
        self.n.close()
        self.start(lambda *a: proposal({}),recheck="codex")
        self.assertEqual(len(self.trace),1)
        self.call("resume",job_id=i)
        self.assertEqual(self.wait(i),"review")

    def test_no_unsafe_fallback(self):
        def run(p,m,g,f,s):
            raise {"auth":ValueError("not signed in"),"timeout":TimeoutError(),
                   "429":RuntimeError("rate limited")}[g]
        self.start(run)
        for goal in ("auth","timeout","429"):
            i=self.call("start_job",goal=goal)["id"]
            self.assertIn(self.wait(i),("failed","interrupted"))
        self.assertEqual(len(self.trace),3)
        self.assertFalse(self.call("plus_scheduler")["holds"])

    def test_batch_atomic_and_restricted(self):
        self.start(lambda *a: proposal({}))
        with self.assertRaises(ValueError):
            self.call("plus_start_batch",request_id="bad",goals=[
                {"goal":"valid"},{"goal":"bad","workers":["codex:unknown"]}])
        self.assertFalse(self.call("list_jobs"))
        with self.assertRaises(ValueError):
            self.call("start_job",goal="g",workers=["codex:a"],provider="claude")
        for specs in (["codex:a:0"],["cmd:x"],["codex:a","codex:a:2"],["claude:--option"]):
            with self.assertRaises(ValueError):
                parse_workers(specs)
        with self.assertRaises(ValueError):
            routes("local","should-not-switch",self.specs)

    def test_real_subprocess_boundary(self):
        script = """import sys,json
sys.stdin.buffer.read()
if sys.argv[1]=='codex':
 print('ERROR: You\\'ve hit your usage limit. Try again later.',file=sys.stderr)
 sys.exit(1)
print(json.dumps({'is_error':False,'result':json.dumps({'summary':'ok','changes':{}})}))
"""
        self.start(work)
        with patch("gplus.worker.command",side_effect=lambda p,m:[sys.executable,"-I","-c",script,p]):
            i=self.call("start_job",goal="cli")["id"]
            self.assertEqual(self.wait(i),"review")
        self.assertEqual([x[0] for x in self.trace],["codex","claude"])

    def test_quota_boundary(self):
        check_quota("codex","", "HTTP 429: rate limited",1)
        check_quota("codex","", "ERROR: You've hit your usage limit",0)
        check_quota("claude",'{"is_error":false,"result":"You’ve hit your limit"}',"",0)
        with self.assertRaises(QuotaExceeded):
            check_quota("claude",'{"is_error":true,"result":"You’ve hit your limit · resets 9am"}',"",0)
        reset=time.time()+100
        with self.assertRaises(QuotaExceeded) as ex:
            check_quota("codex","",json.dumps({"error":{
                "type":"usage_limit_reached","resets_at":reset}}),1)
        self.assertEqual(ex.exception.reset_at,reset)
        pool=Pool(parse_workers(self.specs),{})
        pool.hold("codex",reset)
        pool.hold("codex",reset-10)
        pool.hold("codex",None)
        self.assertEqual(pool.holds["codex"],reset)
        check_quota("codex","partial", "ERROR: You've hit your usage limit",1)
        check_quota("codex","", "ERROR: You've hit your usage limit\nERROR: auth failed",1)

    def test_shutdown_owns_history_until_runner_returns(self):
        release,entered = threading.Event(),threading.Event()
        def delayed(*args):
            entered.set()
            release.wait(4)
            return proposal({})
        self.start(delayed)
        i=self.call("start_job",goal="slow")["id"]
        self.assertTrue(entered.wait(2))
        try:
            self.n.close(timeout=0)
            with self.assertRaises(sqlite3.OperationalError):
                Native(self.root,{})
        finally:
            release.set()
        self.assertTrue(self.n.closed.wait(2))
        self.start(delayed)
        self.assertEqual(self.wait(i),"interrupted")
        self.assertEqual(len(self.trace),1)

    def test_cancel_during_quota_and_ack(self):
        release = threading.Event()
        entered = threading.Event()
        def run(p,m,g,f,s):
            entered.set()
            release.wait(3)
            raise QuotaExceeded()
        self.start(run,slots=1)
        i = self.call("start_job",goal="cancel")["id"]
        self.assertTrue(entered.wait(2))
        thread = self.n.active[i][0]
        self.call("cancel",job_id=i)
        release.set()
        thread.join(2)
        self.assertEqual(self.wait(i),"cancelled")
        self.assertEqual(len(self.trace),1)
        self.assertEqual(self.call("plus_scheduler")["active"],{})

    def test_revalidate_before_handoff(self):
        changed=threading.Event()
        def run(*args):
            changed.set()
            raise QuotaExceeded()
        self.start(run)
        def guard():
            if changed.is_set():
                raise ValueError("Input drift")
        self.n.guard=guard
        i=self.call("start_job",goal="drift")["id"]
        self.assertEqual(self.wait(i),"failed")
        self.assertEqual(len(self.trace),1)

    def test_setup_freezes_routes_and_pin(self):
        from gplus.setup import command
        from gplus.worker import pin
        path=Path(__file__).resolve().parents[1]/"examples"/"plan.json"
        spec=json.loads(path.read_bytes())
        job=next(j["id"] for j in spec["jobs"] if j["mode"]=="inspect")
        with patch("gplus.worker.command"):
            args=command(path,job=job,specs=self.specs)
            self.assertEqual(args.count("--worker"),3)
            p,m,_=routes("local","",self.specs)
            self.assertEqual(args[args.index("--pin")+1],pin(spec,path.parent,job,p,m))
            self.assertNotEqual(m,routes("local","",self.specs[:2])[1])
            with self.assertRaises(ValueError):
                routes("codex","a",self.specs)

    def test_stdio(self):
        self.start(lambda *a: proposal({}))
        calls=[("tools/list",{}),("tools/call",{"name":"plus_start_batch",
               "arguments":{"goals":[{"goal":"a"}],"request_id":"demo"}}),
               ("tools/call",{"name":"plus_scheduler","arguments":{}})]
        body="".join(json.dumps(dict(method=k,params=v,id=i))+"\n" for i,(k,v) in enumerate(calls))
        with patch("sys.stdin",io.TextIOWrapper(io.BytesIO(body.encode()))), patch("sys.stdout",io.StringIO()) as out:
            serve({},self.root,self.root,self.n)
        tools,batch,status=[json.loads(line)["result"] for line in out.getvalue().splitlines()]
        self.assertEqual(len(tools["tools"]),25)
        self.assertEqual(len(json.loads(batch["content"][0]["text"])["jobs"]),1)
        self.assertEqual(len(json.loads(status["content"][0]["text"])["workers"]),3)
