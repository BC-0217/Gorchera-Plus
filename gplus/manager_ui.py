"""Gorchera Plus • Provider Manager. Never edits a live client's registration."""
import json
from pathlib import Path
from queue import Queue, Empty
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from . import __version__
from .availability import check, presence
from .connectors import CLI, WEB, adapters, bridge
from .contracts import digest, read_json
from .providers import (atomic, atomic_text, codex_entry, home, identity, managed_config,
                        profile_at, save_profile, validate_profile)

INK="#14243a"
MUTED="#586c83"
BG="#f1f5fa"
BLUE="#1656cf"
GREEN="#00785a"
NAVY="#112541"
WHITE="#ffffff"
LABELS={"any":"모든 작업","code":"개발","review":"검토","research":"조사","writing":"작성"}


def font(size=10,bold=False):
    return ("Malgun Gothic",-size-3,"bold" if bold else "normal")


def label(box,text="",size=10,bold=False,color=INK,**kw):
    return tk.Label(box,text=text,font=font(size,bold),fg=color,bg=box.cget("bg"),**kw)


def button(box,title,callback,accent=False):
    return tk.Button(box,text=title,command=callback,relief="flat",bd=0,cursor="hand2",
                     padx=13,pady=8,font=font(10,True),fg=WHITE if accent else BLUE,
                     bg=BLUE if accent else "#e7effe",activebackground="#cadaff",activeforeground=INK)


def detail(text, parent):
    messagebox.showerror("Gorchera Plus",str(text),parent=parent)


def status_for(row, snapshot, local):
    name=row["id"].split(":")[0]
    holds=snapshot.get("holds",{})
    if not row["enabled"]:
        return "사용 안 함"
    if snapshot.get("invalid"):
        return "설정 확인"
    if row["id"] in snapshot.get("unavailable",[]):
        return "경로 확인"
    if name in holds:
        deadline=holds[name]
        return "보류 · "+(time.strftime("%m/%d %H:%M",time.localtime(deadline)) if deadline else "시각 미상")
    return local


class Manager:
    def __init__(self, root):
        self.root=root
        self.folder=home()
        self.profile={"slots":2,"workers":[]}
        self.revision=None
        self.config={}
        self.probes={}
        self.snapshot={}
        self.inbox=Queue()
        self.pending=False
        self.local={}
        root.title("Gorchera Plus   /   AI Provider Manager")
        root.geometry("1120x712")
        root.minsize(1030,620)
        root.configure(bg=BG)
        root.option_add("*Font",font())
        style=ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview",background=WHITE,fieldbackground=WHITE,foreground=INK,
                        borderwidth=0,rowheight=39,font=font())
        style.map("Treeview",background=[("selected","#dceaff")],foreground=[("selected",BLUE)])
        style.configure("Treeview.Heading",background="#e8eef7",foreground=MUTED,
                        font=font(10,True),padding=(4,10),borderwidth=0)
        bar=tk.Frame(root,bg=NAVY,padx=25,pady=17)
        bar.pack(fill="x")
        label(bar,"G +",17,True,"#73e1c5").pack(side="left",padx=(0,18))
        label(bar,"AI Provider Manager   ·   선택 도구",18,True,WHITE).pack(side="left")
        label(bar,"Gorchera Plus   /   "+__version__,10,False,"#bcd1e9").pack(side="right")
        self.main=tk.Frame(root,bg=BG,padx=24,pady=17)
        self.main.pack(fill="both",expand=True)
        top=tk.Frame(self.main,bg=BG)
        top.pack(fill="x")
        self.connection=label(top,"Scheduler 연결 대기",13,True)
        self.connection.pack(side="left")
        button(top,"MCP 설정 내보내기",self.export).pack(side="right")
        button(top,"설정 저장",self.save,True).pack(side="right",padx=8)
        ribbon=tk.Frame(self.main,bg=BG)
        ribbon.pack(fill="x",pady=(8,12))
        self.metrics=[]
        for i,(title,color) in enumerate([("사용 모델",INK),("실행 중",BLUE),("배정 대기",INK),
                                          ("수동 인계","#7042ad"),("검토 필요","#a4500a"),("완료",GREEN)]):
            ribbon.columnconfigure(i,weight=1,uniform="metric")
            tile=tk.Frame(ribbon,bg=WHITE,padx=10,pady=4)
            tile.grid(row=0,column=i,sticky="ew",padx=3)
            label(tile,title,9,True,color).pack(anchor="w")
            value=label(tile,"—",16,True,color)
            value.pack(anchor="w")
            self.metrics.append(value)
        strip=tk.Frame(self.main,bg=WHITE,padx=14,pady=12)
        strip.pack(fill="x")
        button(strip,"＋ 모델 추가",self.edit,True).pack(side="left")
        for title,func in [("수정",self.modify),("사용 전환",self.toggle),("목록에서 빼기",self.remove)]:
            button(strip,title,func).pack(side="left",padx=(7,0))
        self.probe_button=button(strip,"연결 · 사용량 확인",self.probe)
        self.probe_button.pack(side="right")
        label(strip,"전체 슬롯",10,True,MUTED).pack(side="left",padx=(23,8))
        self.slots=tk.StringVar(value="2")
        ttk.Spinbox(strip,from_=1,to=8,width=4,textvariable=self.slots,state="readonly",
                    command=self.slot_changed).pack(side="left")
        footer=tk.Frame(self.main,bg=BG)
        footer.pack(side="bottom",fill="x",pady=(14,0))
        button(footer,"어댑터 파일 연결",self.attach).pack(side="left")
        button(footer,"다시 불러오기",self.reload).pack(side="left",padx=8)
        self.notice=label(footer,"",10,False,MUTED,anchor="w",justify="left",wraplength=710)
        self.notice.pack(side="left",padx=5)
        info=tk.Frame(self.main,bg=WHITE,padx=15,pady=10)
        info.pack(side="bottom",fill="x")
        self.usage=label(info,"",10,True,BLUE,anchor="w",justify="left",wraplength=950)
        self.usage.pack(fill="x")
        label(info,"1순위부터 배정  ·  동순위는 순환  ·  사용 OFF는 실행 중인 작업을 중단하지 않습니다.  ·  CLI 설치는 로그인 확인과 다릅니다.",
              9,False,MUTED).pack(anchor="w",pady=(5,0))
        frame=tk.Frame(self.main,bg=WHITE)
        frame.pack(fill="both",expand=True)
        cols=[("route","제공자 / 모델",242),("type","담당 업무",91),("rank","우선순위",74),
              ("on","사용",66),("active","점유 / 한도",97),("attempt","배정 횟수",85),
              ("state","상태",132),("usage","계정 한도",143)]
        self.table=ttk.Treeview(frame,columns=[k for k,_,_ in cols],show="headings",selectmode="browse")
        for key,title,width in cols:
            self.table.heading(key,text=title,anchor="center")
            self.table.column(key,width=width,minwidth=58,anchor="w" if key=="route" else "center")
        for name,color in [("off","#8291a3"),("warning","#a4500a"),("live",GREEN)]:
            self.table.tag_configure(name,foreground=color)
        scroll=ttk.Scrollbar(frame,orient="vertical",command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y")
        self.table.pack(side="left",fill="both",expand=True)
        self.empty=label(frame,"배정할 모델을 추가하세요\n\nCLI, 웹 브리지 또는 수동 웹앱을 선택할 수 있습니다.",12,True,MUTED,justify="center")
        self.table.bind("<Double-1>",lambda e:self.modify() if self.table.identify_row(e.y) else None)
        self.table.bind("<<TreeviewSelect>>",lambda e:self.selection_note())
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.reload()
        self.tick()

    def say(self,text):
        self.notice.config(text=text)

    def dirty(self):
        return bool(self.revision or self.profile["workers"]) and digest(self.profile)!=self.revision

    def close(self):
        if not self.dirty() or messagebox.askyesno("닫기","저장하지 않은 변경을 버릴까요?",parent=self.root):
            self.root.destroy()

    def reload(self):
        if self.dirty() and not messagebox.askyesno("불러오기","저장하지 않은 변경을 버릴까요?",parent=self.root):
            return
        try:
            if (self.folder/"providers.json").exists():
                obj=profile_at(self.folder)
                _,self.config=validate_profile(obj)
                self.profile=obj
                self.revision=digest(obj)
            self.slots.set(str(self.profile["slots"]))
            self.local={}
            self.probes={}
            self.say("새 모델이나 경로를 추가한 뒤에는 MCP 설정을 다시 내보내세요.")
            self.render()
        except Exception as exc:
            detail(exc,self.root)

    def selected(self):
        selection=self.table.selection()
        return next((r for r in self.profile["workers"] if r["id"] in selection),None)

    def selection_note(self):
        row=self.selected()
        if not row:
            self.usage.config(text="모델을 선택한 뒤 연결과 사용량을 확인하세요. AI 작업은 제출하지 않습니다.")
            return
        key=row["id"]
        probe=self.probes.get(key)
        self.usage.config(text=key+"   /   "+(probe[1]+"  ·  "+probe[2] if probe else "한도 미확인"))

    def render(self):
        rows=self.profile["workers"]
        view=self.snapshot
        online=view.get("online",False)
        if view.get("invalid"):
            title,color="설정 불일치 · 신규 배정 보류","#a4500a"
        elif online:
            title,color="● Scheduler 연결됨",GREEN
        else:
            title,color="○ 연결 대기   ·   관리용 MCP 서버 실행 후 상태가 표시됩니다.",MUTED
        self.connection.config(text=title+("   •   저장 전" if self.dirty() else ""),fg=color)
        states=view.get("states",{})
        waiting=sum(states.get(k,0) for k in ("queued","waiting","quota_wait","policy_wait"))
        values=[f"{sum(r['enabled'] for r in rows)} / {len(rows)}"]
        values+=([f"{states.get('running',0)} / {view['slots']}",waiting,states.get("awaiting_reply",0),
                  states.get("review",0),states.get("done",0)] if online else ["—"]*5)
        for widget,value in zip(self.metrics,values):
            widget.config(text=str(value))
        active={v["id"]:v["active"] for v in view.get("workers",[])}
        for key in self.table.get_children():
            if not any(r["id"]==key for r in rows):
                self.table.delete(key)
        for i,row in enumerate(sorted(rows,key=lambda x:x["priority"])):
            key=row["id"]
            p,m=key.split(":")
            if key not in self.local:
                self.local[key]=presence(p,m,self.config)
            probe=self.probes.get(key)
            state=status_for(row,view,probe[0] if probe else self.local[key])
            tag="off" if not row["enabled"] else ("warning" if state.startswith(("경로","보류","설정","조회")) else (
                "live" if active.get(key) else ""))
            values=("  "+key,LABELS[row["specialty"]],row["priority"],"ON" if row["enabled"] else "OFF",
                    f"{active.get(key,'—')} / {row['capacity']}",view.get("attempts",{}).get(key,0) if online else "—",
                    state,probe[1].split(" (")[0].split("  ·  ")[0][:17] if probe else "미확인")
            if self.table.exists(key):
                self.table.item(key,values=values,tags=(tag,))
                self.table.move(key,"",i)
            else:
                self.table.insert("","end",iid=key,values=values,tags=(tag,))
        if rows:
            self.empty.place_forget()
        else:
            self.empty.place(relx=.5,rely=.5,anchor="center")
        self.selection_note()

    def slot_changed(self):
        self.profile["slots"]=int(self.slots.get())
        self.render()

    def modify(self):
        if self.selected():
            self.edit(self.selected())
        else:
            self.say("수정할 모델을 먼저 선택하세요.")

    def toggle(self):
        row=self.selected()
        if row:
            row["enabled"]=not row["enabled"]
            self.render()
        else:
            self.say("모델을 선택해 사용 여부를 바꾸세요.")

    def remove(self):
        row=self.selected()
        if not row:
            return self.say("제외할 모델을 먼저 선택하세요.")
        if len(self.profile["workers"])==1 and self.revision:
            return self.say("마지막 모델의 사용을 끄면 모든 신규 배정을 보류할 수 있습니다.")
        self.profile["workers"].remove(row)
        self.render()

    def edit(self,row=None):
        w=tk.Toplevel(self.root,bg=WHITE)
        w.title("모델 수정" if row else "모델 추가")
        w.transient(self.root)
        w.resizable(False,False)
        panel=tk.Frame(w,bg=WHITE,padx=24,pady=20)
        panel.pack()
        label(panel,w.title(),16,True).grid(row=0,column=0,columnspan=2,sticky="w",pady=(0,14))
        p,m=row["id"].split(":") if row else ("codex","")
        enabled=tk.BooleanVar(value=row["enabled"] if row else False)
        values={}
        providers=(*CLI,*WEB,"manual",*self.config)
        fields=[("제공자","provider",p,providers),("모델 ID / 수동 라벨","model",m,None),
                ("담당 업무","specialty",LABELS[row["specialty"] if row else "any"],list(LABELS.values())),
                ("우선순위  (1 = 최고)","priority",row["priority"] if row else 5,list(range(1,10))),
                ("최대 동시 작업","capacity",row["capacity"] if row else 1,list(range(1,9)))]
        controls={}
        for i,(title,key,initial,options) in enumerate(fields,1):
            label(panel,title,10,True,MUTED).grid(row=i,column=0,sticky="w",padx=(0,16),pady=7)
            v=values[key]=tk.StringVar(value=str(initial))
            ctl=(ttk.Combobox(panel,values=options,state="readonly",textvariable=v,width=32)
                 if options else ttk.Entry(panel,textvariable=v,width=34))
            controls[key]=ctl
            ctl.grid(row=i,column=1,sticky="ew",ipady=4)
        hint=label(panel,"",9,False,MUTED,justify="left",wraplength=430)
        hint.grid(row=6,column=0,columnspan=2,sticky="w",pady=8)
        def adjust(event=None):
            provider=values["provider"].get()
            web=bridge(provider,self.config)
            if event:
                values["model"].set("")
            if web:
                values["model"].set("default")
            if web or provider=="manual":
                values["capacity"].set("1")
            controls["capacity"].config(state="disabled" if web or provider=="manual" else "readonly")
            controls["model"].config(state="disabled" if web else "normal")
            hint.config(text=("웹 브리지의 실제 모델은 확인되지 않습니다." if web else
                "예: chatgpt · 사용자가 질문과 답변을 직접 전달합니다." if provider=="manual" else
                "설치된 CLI에서 지원하는 정확한 모델 ID를 입력하세요."))
        controls["provider"].bind("<<ComboboxSelected>>",adjust)
        adjust()
        tk.Checkbutton(panel,text="배정 허용 (목표 전달 및 구독 사용량 발생 가능)",variable=enabled,
                       bg=WHITE,activebackground=WHITE).grid(row=7,column=0,columnspan=2,sticky="w",pady=7)
        def apply():
            entry=dict(id=values["provider"].get()+":"+values["model"].get().strip(),
                       capacity=int(values["capacity"].get()),priority=int(values["priority"].get()),
                       specialty=next(k for k,v in LABELS.items() if v==values["specialty"].get()),
                       enabled=enabled.get())
            rows=list(self.profile["workers"])
            if row:
                rows[rows.index(row)]=entry
            else:
                rows.append(entry)
            candidate=dict(self.profile,workers=rows)
            try:
                validate_profile(candidate)
            except Exception as exc:
                return detail(exc,w)
            self.profile=candidate
            self.render()
            self.table.selection_set(entry["id"])
            self.table.see(entry["id"])
            self.say("목록에 반영했습니다. 설정 저장을 눌러 적용하세요.")
            w.destroy()
        button(panel,"목록에 반영",apply,True).grid(row=8,column=1,sticky="e",pady=(12,0))
        w.grab_set()
        controls["model"].focus_set()

    def attach(self):
        path=filedialog.askopenfilename(parent=self.root,title="신뢰하는 어댑터 설정",filetypes=[("JSON","*.json")])
        if not path:
            return
        try:
            if not messagebox.askokcancel("실행 경로 확인",
                "이 파일은 로컬 실행 파일과 웹 브리지를 지정합니다.\n직접 검토한 신뢰할 수 있는 파일만 사용하세요.",parent=self.root):
                return
            config=adapters(path)
            obj=dict(self.profile,adapters=str(Path(path).resolve()),adapters_pin=digest(config))
            if obj["workers"]:
                validate_profile(obj)
            self.profile,self.config=obj,config
            self.local.clear()
            self.probes.clear()
            self.say("사용 가능한 추가 제공자: "+", ".join(config))
            self.render()
        except Exception as exc:
            detail(exc,self.root)

    def save(self):
        try:
            validate_profile(self.profile)
            old=identity(profile_at(self.folder)) if self.revision else None
            changed=old!=identity(self.profile)
            warning=("모델 목록/경로가 달라 기존 관리 서버는 신규 배정을 보류합니다.\n다시 내보낸 설정으로 서버를 시작해야 합니다."
                     if old and changed else "관리 서버가 연결된 경우 대기 중인 작업에 바로 적용됩니다.")
            enabled=[r["id"] for r in self.profile["workers"] if r["enabled"]]
            if not messagebox.askokcancel("모델 배정 설정 저장",
                warning+"\n진행 중인 작업은 그대로 둡니다.\n\n사용 허용: "+(", ".join(enabled) or "없음")+
                "\n\n자동 제공자에게 작업 목표·이전 승인 요약이 전송될 수 있습니다.",parent=self.root):
                return False
            self.revision=save_profile(self.folder,self.profile,self.revision)
            self.snapshot={}
            self.say("저장했습니다. MCP 설정을 내보내세요." if changed else "저장했습니다. 연결된 서버에서 새 배정부터 적용합니다.")
            self.render()
            return True
        except Exception as exc:
            detail(exc,self.root)
            return False

    def export(self):
        if (self.dirty() or self.revision is None) and not self.save():
            return
        try:
            if digest(profile_at(self.folder))!=self.revision:
                raise ValueError("설정이 변경되었습니다. 다시 불러오세요.")
            exe=Path(sys.executable).with_name("GorcheraPlus.exe") if getattr(sys,"frozen",False) else None
            item=managed_config(exe,self.folder)
            if item["mcpServers"]["gorchera-plus-managed"]["args"][-2]!=identity(self.profile):
                raise ValueError("설정이 변경되었습니다. 다시 불러오세요.")
            path=self.folder/"mcp.json"
            atomic(path,item)
            atomic_text(self.folder/"codex-managed.toml",codex_entry(item))
            self.say("내보내기 완료 · "+str(path))
            w=tk.Toplevel(self.root,bg=WHITE)
            w.title("관리 서버 연결 설정")
            w.transient(self.root)
            label(w,"기존 MCP 설정을 변경하지 않았습니다. 아래 항목만 클라이언트에 추가하세요.",
                  10,True).pack(padx=15,pady=12)
            notebook=ttk.Notebook(w)
            notebook.pack(padx=15,pady=(0,10),expand=True,fill="both")
            for title,body in (("Codex · codex-managed.toml",codex_entry(item)),
                               ("JSON · mcp.json",json.dumps(item,ensure_ascii=False,indent=2))):
                area=tk.Text(notebook,width=84,height=16,wrap="char",font=("Consolas",-13),
                             bg=BG,fg=INK,bd=0,padx=12,pady=10)
                area.insert("1.0",body)
                area.config(state="disabled")
                notebook.add(area,text=title)
            label(w,str(self.folder),9,False,MUTED).pack(padx=15,pady=(0,12))
        except Exception as exc:
            detail(exc,self.root)

    def probe(self):
        row=self.selected()
        if not row or self.pending:
            return self.say("먼저 한 모델을 선택하세요.")
        key=row["id"]
        p,m=key.split(":")
        config=self.config
        if p in ("agy","claude","gemini-web") and not messagebox.askokcancel(
            "상태 조회","해당 CLI의 구독 한도 또는 로컬 브리지의 상태를 조회합니다.\nAI 작업을 제출하거나 로그인하지 않습니다.",parent=self.root):
            return
        self.pending=True
        self.probe_button.config(state="disabled",text="확인 중…")
        def fetch():
            try:
                info=check(p,m,config)
            except Exception:
                info=("조회 실패","인증·설치·연결 상태를 직접 확인하세요. 소진으로 처리하지 않습니다.")
            self.inbox.put((key,config,info))
        threading.Thread(target=fetch,daemon=True).start()

    def tick(self):
        try:
            key,config,info=self.inbox.get_nowait()
            if config is self.config:
                self.probes[key]=(*info,time.strftime("%H:%M:%S"))
            self.pending=False
            self.probe_button.config(state="normal",text="연결 · 사용량 확인")
        except Empty:
            pass
        try:
            status=self.folder/("status-"+identity(self.profile)+".json")
            data=read_json(status)
            self.snapshot=data if data.get("online") and 0<=time.time()-data["at"]<8 else {}
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            self.snapshot={}
        self.render()
        self.root.after(1200,self.tick)


def main():
    root=tk.Tk()
    Manager(root)
    root.mainloop()
