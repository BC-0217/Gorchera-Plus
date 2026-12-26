import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import tomllib
import threading
import time
import unittest
from unittest.mock import patch

from gplus.availability import limits
from gplus.contracts import digest, read_json
from gplus.native import Native
from gplus.providers import Managed, codex_entry, identity, managed_config, save_profile, validate_profile
from gplus.scheduler import QuotaExceeded


def row(name, priority=5, enabled=True, capacity=1, specialty="any"):
    return dict(id=name, enabled=enabled, capacity=capacity, priority=priority, specialty=specialty)


def answer(*args):
    return dict(summary="private reply",files={},hashes={})


class ManagerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="매니저 ")
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        present=patch("gplus.providers.command",return_value=["fixture"])
        present.start()
        self.addCleanup(present.stop)
        self.profile={"slots":2,"workers":[row("codex:first",5),row("claude:second",2)]}
        self.rev=None
        self.trace=[]

    def save(self):
        self.rev=save_profile(self.folder,self.profile,self.rev)

    def create(self, runner=answer, watch=False, limit=8):
        self.save()
        self.m=Managed(self.folder,identity(self.profile),limit)
        def log(p,m,g,f,s):
            self.trace.append((p,m,g))
            return runner(p,m,g,f,s)
        self.n=Native(self.folder/"db",{},self.m.slots,"managed",self.m.pin,runner=log,
                      workers=self.m.workers,manager=self.m)
        self.addCleanup(self.n.close)
        if watch:
            self.m.start(self.n)
            self.addCleanup(self.m.close,self.n)

    def job(self,goal="example",**args):
        return self.n.call("gorchera_start_job",dict(goal=goal,**args))["id"]

    def wait(self,i):
        return self.n.call("gorchera_status",dict(job_id=i,wait=True,wait_timeout=3))

    def test_order_and_live_reroute(self):
        self.create()
        self.assertEqual(self.wait(self.job())["model"],"second")
        self.profile["workers"][0]["priority"]=1
        self.save()
        self.assertEqual(self.wait(self.job())["model"],"first")
        self.profile["workers"][0]["enabled"]=False
        self.save()
        self.assertEqual(self.wait(self.job())["model"],"second")
        self.assertEqual(self.wait(self.job(workers=["codex:first"]))["status"],"policy_wait")

    def test_specialty_and_batch(self):
        self.profile["workers"]=[row("codex:first",specialty="code"),row("claude:second",1,specialty="review")]
        self.create()
        ids=self.n.call("plus_start_batch",dict(request_id="batch",
                        goals=[dict(goal=k,task_type=k) for k in ("code","review","writing")]))["jobs"]
        a,b,c=map(self.wait,ids)
        self.assertEqual((a["model"],b["model"],c["status"]),("first","second","policy_wait"))
        with self.assertRaises(ValueError):
            self.job(task_type="unknown")

    def test_watcher_releases_blocked_without_request(self):
        self.profile["workers"][0]["enabled"]=False
        started=threading.Event()
        def run(*args):
            started.set()
            return answer()
        self.create(run,watch=True)
        i=self.job(provider="codex")
        self.assertEqual(self.wait(i)["status"],"policy_wait")
        self.profile["workers"][0]["enabled"]=True
        self.save()
        self.assertTrue(started.wait(3))
        self.assertEqual(self.wait(i)["status"],"review")
        self.assertEqual(len(self.trace),1)

    def test_slot_and_disable_during_work(self):
        release=threading.Event()
        entered=threading.Event()
        def run(p,m,g,f,s):
            if g=="one":
                entered.set()
                release.wait(4)
            return answer()
        self.create(run,limit=1)
        try:
            a=self.job("one")
            self.assertTrue(entered.wait(2))
            b=self.job("two")
            self.profile["workers"][1]["enabled"]=False
            self.profile["slots"]=7
            self.save()
            self.assertEqual(self.n.call("plus_scheduler",{})["slots"],1)
            self.assertEqual(self.n.call("gorchera_status",dict(job_id=a))["status"],"running")
        finally:
            release.set()
        self.assertEqual(self.wait(b)["model"],"first")
        self.assertEqual(self.wait(a)["status"],"review")
        self.assertEqual(len(self.trace),2)

    def test_bad_profile_fails_closed(self):
        self.create()
        original=identity(self.profile)
        self.profile["workers"].append(row("manual:new"))
        self.save()
        self.assertNotEqual(identity(self.profile),original)
        i=self.job()
        self.assertTrue(self.n.call("plus_scheduler",{})["policy_error"])
        self.assertEqual(self.wait(i)["status"],"policy_wait")
        self.assertEqual(self.trace,[])
        self.profile["workers"].pop()
        self.save()
        self.n.call("plus_scheduler",{})
        self.assertEqual(self.wait(i)["status"],"review")

    def test_quota_priority_and_usage_redaction(self):
        def run(p,m,g,f,s):
            if p=="claude":
                raise QuotaExceeded()
            return answer()
        self.create(run)
        i=self.job("private goal")
        self.assertEqual(self.wait(i)["model"],"first")
        self.m.report(self.n)
        data=read_json(self.m.status_path)
        self.assertEqual(data["attempts"],{"codex:first":1,"claude:second":1})
        self.assertIsNone(data["holds"]["claude"])
        for fragment in ("private",i,"ticket","token"):
            self.assertNotIn(fragment,json.dumps(data))

    def test_invalid_capacity_and_stale_writer(self):
        self.save()
        with self.assertRaises(ValueError):
            save_profile(self.folder,self.profile,None)
        self.profile["workers"][1]["capacity"]=0
        with self.assertRaises(ValueError):
            self.save()
        self.assertEqual(self.rev,digest(read_json(self.folder/"providers.json")))

    def test_missing_cli_and_restrictions(self):
        with patch("gplus.providers.command",side_effect=ValueError("not installed")):
            self.create()
            self.assertEqual(self.wait(self.job())["status"],"policy_wait")
            self.assertEqual(len(self.m.disabled),2)
        bad={"slots":1,"workers":[row("manual:test",capacity=2)]}
        with self.assertRaises(ValueError):
            validate_profile(bad)

    def test_export(self):
        self.save()
        cfg=managed_config(None,self.folder)
        entry=cfg["mcpServers"]["gorchera-plus-managed"]
        self.assertEqual(entry["args"][-2],identity(self.profile))
        self.assertEqual(read_json(entry["args"][-1])["policy"]["slots"],8)
        self.assertNotIn("--share",entry["args"])
        self.assertEqual(tomllib.loads(codex_entry(cfg))["mcp_servers"],cfg["mcpServers"])

    def test_lost_cli_rechecks_without_profile_change(self):
        self.create()
        with patch("gplus.providers.command",side_effect=OSError()):
            i=self.job()
            self.assertEqual(self.wait(i)["status"],"policy_wait")
            self.assertEqual(self.trace,[])
        self.n.call("plus_scheduler",{})
        self.assertEqual(self.wait(i)["status"],"review")
        self.assertEqual(len(self.trace),1)

    def test_no_zombie_slot_after_launch_failure(self):
        self.create()
        with patch("threading.Thread.start",side_effect=RuntimeError("no threads")):
            i=self.job()
        self.assertFalse(self.n.active)
        self.assertEqual(self.wait(i)["status"],"failed")
        self.assertEqual(self.trace,[])
        self.n.call("gorchera_retry",dict(job_id=i))
        self.assertEqual(self.wait(i)["status"],"review")
        self.assertEqual(len(self.trace),1)

    def test_korean_profile_export_with_legacy_stdout(self):
        folder=self.folder/".gorchera-plus"/"providers"
        save_profile(folder,self.profile,None)
        env=dict(os.environ,USERPROFILE=str(self.folder),HOME=str(self.folder),PYTHONIOENCODING="cp949")
        out=subprocess.check_output([sys.executable,"-B","-m","gplus","install","json","--managed"],
                                    env=env,timeout=8)
        entry=json.loads(out.decode("utf8"))["mcpServers"]["gorchera-plus-managed"]
        self.assertEqual(Path(entry["args"][-1]),folder/"plan.json")

    def test_limits_whitelist(self):
        out=limits("claude",dict(local_command="usage",
            result="Current session: 17% used · resets Dec 29, 2pm\nCurrent week (all models): 48% used\nprivate@email"))
        self.assertIn("17%",out)
        self.assertIn("48%",out)
        self.assertNotIn("private",out)
        data=dict(command=dict(data=dict(groups=[dict(name="Gemini Models",
                  buckets=[dict(window="5h",remaining_fraction=.75),dict(window="weekly",remaining_fraction=.8)])])))
        self.assertIn("75.0%",limits("agy",data))
        self.assertIn("80.0%",limits("agy",data))
        self.assertEqual(limits("claude",dict(result="Current session: 90% used")),"한도 미확인")
