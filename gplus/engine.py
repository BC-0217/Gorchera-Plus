"""MCP stdio client for a separately installed Gorchera executable."""
import json
import queue
import subprocess
import threading
from pathlib import Path
from .contracts import require

class Engine:
    def __init__(self, executable, cwd, timeout=25):
        self.timeout=timeout
        self.lock=threading.Lock()
        self.seq=0
        self.responses=queue.Queue()
        exe=Path(executable).resolve(strict=True)
        self.process=subprocess.Popen([str(exe),"mcp"],cwd=cwd,stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        threading.Thread(target=self._reader,daemon=True).start()
        try:
            hello=self.rpc("initialize",dict(protocolVersion="2024-11-05",capabilities={},
                clientInfo=dict(name="gorchera-plus",version="0.2.0")))
            self.info=hello["serverInfo"]
            self._send(dict(jsonrpc="2.0",method="notifications/initialized",params={}))
            self.tools={t["name"] for t in self.rpc("tools/list",{})["tools"]}
            require({"gorchera_list_jobs","gorchera_status","gorchera_start_job"}<=self.tools,"incompatible MCP")
        except BaseException:
            self.close()
            raise

    def _reader(self):
        try:
            for line in self.process.stdout:
                msg=json.loads(line)
                if "id" in msg: self.responses.put(msg)
        finally:
            self.responses.put(None)

    def _send(self,msg):
        self.process.stdin.write((json.dumps(msg,ensure_ascii=False)+"\n").encode())
        self.process.stdin.flush()

    def rpc(self,method,params):
        with self.lock:
            self.seq+=1
            self._send(dict(jsonrpc="2.0",id=self.seq,method=method,params=params))
            try: msg=self.responses.get(timeout=self.timeout)
            except queue.Empty: raise TimeoutError("MCP timeout; check state, do not replay blindly") from None
            require(msg and msg.get("id")==self.seq and "result" in msg,"invalid or interrupted MCP response")
            return msg["result"]

    def call(self,tool,**args):
        name="gorchera_"+tool
        require(name in self.tools,"unsupported tool")
        result=self.rpc("tools/call",dict(name=name,arguments=args))
        require(not result.get("isError"),"MCP "+tool+" failed; inspect upstream state")
        return json.loads(result["content"][0]["text"])

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=10)
        self.process.stdout.close()

    def __enter__(self): return self
    def __exit__(self,*args): self.close()
