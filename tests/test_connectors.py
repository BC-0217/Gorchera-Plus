import http.server
import json
from pathlib import Path
import sys
import time
import tempfile
import threading
import unittest
from unittest.mock import patch

from gplus.connectors import adapters, web_answer
from gplus.contracts import digest
from gplus.native import Native
from gplus.scheduler import check_quota, QuotaExceeded, parse_workers
from gplus.setup import routes, command as register
from gplus.worker import command, work


class Connectors(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(prefix="gplus 연결 ")
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.stop = threading.Event()
        self.plan = Path(__file__).resolve().parents[1]/"examples"/"plan.json"

    def test_cli_flags_and_envelopes(self):
        for provider,mode in (("gemini","--approval-mode"), ("agy","--mode")):
            with patch("gplus.worker.shutil.which",return_value=sys.executable):
                argv=command(provider,"gemini-test")
                self.assertEqual(argv[argv.index("--model")+1],"gemini-test")
                self.assertEqual(argv[argv.index(mode)+1],"plan")
                self.assertIn("json",argv)
            program = """import json,sys
p=json.loads(sys.stdin.buffer.read().split(b'\\n',1)[1])
print(json.dumps(dict(status='SUCCESS',response=json.dumps(dict(summary=p['goal'],changes={})))) )
"""
            with patch("gplus.worker.command",return_value=[sys.executable,"-I","-c",program]):
                self.assertEqual(work(provider,"gemini-test","확인",{},self.stop)["summary"],"확인")
            with patch("gplus.worker.invoke",return_value='{"response":"{}","model":"other"}'):
                with self.assertRaisesRegex(ValueError,"different model"):
                    work(provider,"gemini-test","input",{},self.stop)
            with self.assertRaises(QuotaExceeded):
                check_quota(provider,'{"error":{"code":"QUOTA_EXHAUSTED"}}',"",1)
            check_quota(provider,'{"response":"partial","error":{"code":"QUOTA_EXHAUSTED"}}',"",1)
            check_quota(provider,'{"error":{"code":429}}',"",1)

    def test_adapter_setup_and_real_stdin(self):
        cfg={"sample":{"type":"cli","executable":sys.executable,"output":"text",
             "args":["-I","-c","import sys;sys.stdout.buffer.write(sys.argv[1].encode()+sys.stdin.buffer.read())","{model}"]}}
        file=self.root/"connector.json"
        file.write_text(json.dumps(cfg),"utf8")
        cmd=register(self.plan,specs=["sample:v1"],adapter_file=file)
        stamp=cmd[cmd.index("--adapters-pin")+1]
        self.assertEqual(stamp,digest(cfg))
        custom=adapters(file,stamp)
        literal=' & | < $(x) 한글'
        result=work("sample","v1",literal,{},self.stop,custom)
        self.assertEqual(result["summary"],"v1"+literal)
        cfg["sample"]["args"]=[]
        file.write_text(json.dumps(cfg),"utf8")
        with self.assertRaisesRegex(ValueError,"changed"):
            adapters(file,stamp)

    def test_untrusted_routes(self):
        file=self.root/"bad.json"
        for cfg in ({"codex":{"type":"web","port":3823,"path":"/ask"}},
                    {"bot":{"type":"web","port":9123,"path":"//example.invalid"}},
                    {"bot":{"type":"web","port":9123,"path":"/ask","host":"example.invalid"}},
                    {"bot":{"type":"cli","executable":"relative","args":[],"output":"text"}}):
            file.write_text(json.dumps(cfg),"utf8")
            with self.assertRaises(ValueError):
                adapters(file)
        for spec in ("manual:app:2","gemini-web:named-model","gemini-web:default:2","unregistered:model"):
            with self.assertRaises(ValueError):
                parse_workers([spec])
        for spec in ("manual:chat","gemini-web:default"):
            with self.assertRaisesRegex(ValueError,"shared files"):
                routes("local","",[spec],share="source")

    def test_local_bridge(self):
        seen=[]
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append((self.path,body))
                self.send_response({"/ask":200,"/busy":409,"/redirect":302}[self.path])
                self.send_header("Location","/ask")
                self.end_headers()
                self.wfile.write(json.dumps({"answer":"테스트","sources":[]}).encode())
        with http.server.HTTPServer(("127.0.0.1",0),Handler) as server:
            t=threading.Thread(target=server.serve_forever,args=(.04,),daemon=True)
            t.start()
            try:
                item={"type":"web","port":server.server_port,"path":"/ask"}
                reply=work("browser","default","질문",{},self.stop,{"browser":item})
                self.assertEqual(reply["summary"],"테스트")
                self.assertEqual(seen,[("/ask",{"prompt":"질문"})])
                for path in ["/busy","/redirect"]:
                    with self.assertRaises(RuntimeError):
                        web_answer(dict(item,path=path),"once",self.stop)
                with self.assertRaises(ValueError):
                    web_answer(item,"x"*32768,self.stop)
                self.stop.set()
                with self.assertRaises(InterruptedError):
                    web_answer(item,"cancel",self.stop)
                self.assertEqual(len(seen),3)
            finally:
                server.shutdown()
                t.join(1)

    def test_cancel_before_submission(self):
        with patch("gplus.connectors.http.client.HTTPConnection") as factory:
            factory.return_value.connect.side_effect=self.stop.set
            with self.assertRaisesRegex(InterruptedError,"did not start"):
                web_answer({"port":9999,"path":"/ask"},"question",self.stop)
            factory.return_value.request.assert_not_called()

    def test_slow_bridge_deadline(self):
        class Slow(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                try:
                    for c in b"HTTP/1.0 200 OK\r\nContent-Type: application/json":
                        self.wfile.write(bytes([c]))
                        time.sleep(.04)
                except OSError:
                    pass
        with http.server.HTTPServer(("127.0.0.1",0),Slow) as server:
            t=threading.Thread(target=server.handle_request,daemon=True)
            t.start()
            start=time.monotonic()
            with self.assertRaises(RuntimeError):
                web_answer({"port":server.server_port,"path":"/ask"},"once",self.stop,timeout=.25)
            self.assertLess(time.monotonic()-start,1.4)
            t.join(1)

    def manual(self, specs=None, runner=work):
        n=Native(self.root,{},slots=1,provider="pool",runner=runner,
                 workers=parse_workers(specs or ["manual:chat"]))
        self.addCleanup(n.close)
        return n.call

    def test_manual_review_replay_and_expiry(self):
        call=self.manual()
        i=call("gorchera_start_job",{"goal":"example"})["id"]
        args={"job_id":i}
        request=call("plus_web_request",args)
        self.assertEqual(request["prompt"],"example")
        answer=dict(args,ticket=request["ticket"],answer="external response")
        with patch("gplus.native.time.monotonic",return_value=1e16):
            with self.assertRaises(ValueError):
                call("plus_web_reply",answer)
        self.assertEqual(call("plus_web_reply",answer)["status"],"review")
        with self.assertRaises(ValueError):
            call("plus_web_reply",answer)
        self.assertEqual(call("gorchera_approve",args)["status"],"done")

    def test_late_reply_not_applied_to_next_job(self):
        call=self.manual()
        i,j=call("plus_start_batch",{"goals":[{"goal":"a"},{"goal":"b"}],"request_id":"q"})["jobs"]
        first=call("plus_web_request",{"job_id":i})
        self.assertEqual(call("gorchera_status",{"job_id":j})["status"],"queued")
        call("gorchera_cancel",{"job_id":i})
        self.assertEqual(call("plus_web_request",{"job_id":j})["prompt"],"b")
        for job in (i,j):
            with self.assertRaises(ValueError):
                call("plus_web_reply",dict(job_id=job,ticket=first["ticket"],answer="late"))

    def test_manual_does_not_use_automatic_slot(self):
        def fake(p,m,g,f,s):
            self.assertEqual(p,"codex")
            return dict(summary="ok",files={},hashes={})
        call=self.manual(["manual:site","codex:a"],fake)
        a,b=call("plus_start_batch",{"request_id":"id","goals":[
            {"goal":"web","workers":["manual:site"]},{"goal":"auto"}]})["jobs"]
        self.assertEqual(call("gorchera_status",{"job_id":b,"wait":True})["status"],"review")
        self.assertEqual(call("plus_scheduler",{})["manual_pending"],{a:"manual:site"})

    def test_manual_retry_invalidates_ticket(self):
        call=self.manual()
        i=call("gorchera_start_job",{"goal":"g"})["id"]
        args=dict(job_id=i)
        ticket=call("plus_web_request",args)["ticket"]
        call("plus_web_reply",dict(args,ticket=ticket,answer="r1"))
        call("gorchera_reject",args)
        call("gorchera_retry",args)
        self.assertNotEqual(ticket,call("plus_web_request",args)["ticket"])
        with self.assertRaises(ValueError):
            call("plus_web_reply",dict(args,ticket=ticket,answer="stale"))
