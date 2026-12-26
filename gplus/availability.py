"""Non-generating checks. Only query subscription metadata on an explicit UI action."""
from datetime import datetime
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from .connectors import CLI, bridge
from .worker import command


def presence(provider, model, config):
    if provider=="manual":
        return "수동 전달"
    if bridge(provider,config):
        return "브리지 설정"
    try:
        if provider in CLI:
            command(provider,model)
        elif not Path(config[provider]["executable"]).is_file():
            return "경로 확인"
    except (ValueError,OSError,KeyError):
        return "경로 확인"
    return "CLI 설치"


def limits(provider, body):
    """Parse only known numeric fields; never display the raw account response."""
    lines=[]
    if provider=="agy":
        groups=body["command"]["data"]["groups"]
        for group in groups:
            if group.get("name")!="Gemini Models":
                continue
            for bucket in group["buckets"]:
                title={"5h":"5시간","weekly":"주간"}.get(bucket.get("window"))
                fraction=bucket.get("remaining_fraction")
                if title and type(fraction) in (int,float) and 0<=fraction<=1:
                    label = f"{title} 잔여 {fraction*100:.1f}%"
                    if bucket.get("reset_time"):
                        try:
                            dt=datetime.fromisoformat(bucket["reset_time"])
                            if dt.tzinfo:
                                label += dt.astimezone().strftime(" (%m/%d %H:%M)")
                        except (TypeError,ValueError,OverflowError):
                            pass
                    lines.append(label)
    elif provider=="claude" and body.get("local_command")=="usage" and not body.get("is_error"):
        for line in body["result"].splitlines():
            match=re.match(r"Current (session|week \(all models\)):\s*(\d{1,3})% used",line)
            if match and int(match[2])<=100:
                name="세션" if match[1]=="session" else "주간"
                label=f"{name} 사용 {match[2]}%"
                reset=re.search(r"resets ([A-Za-z]{3} \d{1,2}, [0-9:]+[ap]m)",line)
                if reset:
                    label+=f" ({reset[1]})"
                lines.append(label)
    return "  ·  ".join(lines) or "한도 미확인"


def check(provider,model,config):
    # No user-supplied model, goal or credentials on the metadata command line.
    state=presence(provider,model,config)
    if state=="경로 확인":
        return state,"설치 경로를 확인하세요."
    if provider=="manual":
        return state,"로그인 및 모델을 해당 웹앱에서 직접 확인하세요."
    if provider=="gemini-web":
        conn=http.client.HTTPConnection("127.0.0.1",8765,timeout=3)
        try:
            conn.request("GET","/health")
            resp=conn.getresponse()
            if resp.status==200 and json.loads(resp.read(1024)).get("status")=="ok":
                return "브리지 응답","로그인·잔여량 미확인"
            return "응답 미확인","브리지 상태를 확인하세요."
        finally:
            conn.close()
    if provider not in ("agy","claude"):
        return state,"경로만 확인했습니다. 로그인·잔여량 미확인"
    base=command(provider,model)
    if provider=="agy":
        argv=[base[0],"usage","--json"]
    else:
        argv=[base[0],"-p","/usage","--output-format","json","--tools","",
              "--strict-mcp-config","--no-session-persistence"]
    with tempfile.TemporaryDirectory() as cwd:
        proc=subprocess.run(argv,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL,timeout=15,
                            creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
    if proc.returncode or len(proc.stdout)>262144:
        return state,"한도 조회 실패"
    caption=limits(provider,json.loads(proc.stdout))
    return ("한도 응답" if caption!="한도 미확인" else state),caption
