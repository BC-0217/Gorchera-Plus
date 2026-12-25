# Gorchera Plus

**실행 전에 작업 계획을 검토하고, 실행 후에는 검증 근거와 미해결 이슈를 확인하는 로컬 CLI·MCP 도구입니다.**

An independent Python companion for [Gorchera](https://github.com/knewstimek/gorchera). Try the local example without API keys or an engine. This is not an upstream fork or distribution.

| Language | Plain-text guide |
| --- | --- |
| 한국어 | [한국어 안내서](docs/guide/ko/README.txt) |
| English | [English guide](docs/guide/en/README.txt) |
| 日本語 | [日本語ガイド](docs/guide/ja/README.txt) |
| 简体中文 | [简体中文使用指南](docs/guide/zh-CN/README.txt) |
| Русский | [Руководство на русском](docs/guide/ru/README.txt) |
| Français | [Guide en français](docs/guide/fr/README.txt) |
| हिन्दी | [हिन्दी मार्गदर्शिका](docs/guide/hi/README.txt) |

## 독립 작업 엔진 · Native jobs without Gorchera

**Windows x64: [GorcheraPlus.exe](https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.3.0/GorcheraPlus.exe) · [SHA-256](https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.3.0/SHA256SUMS.txt)**

**No upstream Gorchera installation needed for the 23 MCP tools.** Five planning and review tools plus 18 job and chain controls run inside Plus. This is an independent implementation, **not** a drop-in implementation of every upstream option. Use the tool schemas from this server. Never silently discard unrecognized parameters.

### 1. 호스트와 작업자를 구분하세요 / Choose host and worker separately

- **Host:** 등록할 클라이언트입니다. EXE 실행 후 1 Codex, 2 Claude Code, 3 수동 JSON 중 고릅니다.
- **Worker:** 두 번째 질문에서 Enter는 로컬 검증만, 1은 Codex, 2는 Claude Code입니다. AI를 선택하면 실제 사용 가능한 모델 ID를 입력하고 비용 및 전송을 확인하세요. 호스트와 작업자는 달라도 됩니다.
- **Local** means plan validation (or syntax and hashes of explicitly shared files), not natural-language task implementation. A local `done` does **not** mean an AI fulfilled a goal. No API key, Python or AI worker is needed for local checks in the Windows EXE.
- **AI** requires a separately installed, signed-in provider CLI and permission to send goals. The provider may bill you. Use a trusted host; every authorized client of this server can submit work. Use local mode when reviewing unknown projects. No automatic provider switching. No project files are shared by default.

### 2. Optional project context · 프로젝트 파일 지정

Example only: replace MODEL_ID with a model available to your account. Choose **one** registration path, not both the GUI and the command line.

```powershell
# Codex host, Claude Code worker, no shared project files
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# Claude Code host, Codex worker; pin files from one inspect job
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source
```

Minimal plan for the second command, saved alongside the approved text files:

```json
{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}
```

`engine_allowed` only controls legacy plan dispatch. The operator's `--provider` controls native AI use. Inspect every file before opting in. `--share` exposes those UTF-8 files to the host and, in AI mode, the selected provider. Maximum 32 files and 128 KiB of serialized input. Do not share credentials or production logs. Changing the pinned file set or contents requires re-registration. Configurations, CLI permissions and provider authentication are still part of the trust boundary. A temporary working directory is **not** a full OS sandbox.

### 3. AI agent playbook · 18개 제어 도구

Use the `gorchera_*` tools **from this server**, not another installation. Check the start tool description for the active mode. Never submit paid work without authorization. Copy the returned `id`; reuse the same `request_id` only for the identical request. Set `workspace_dir` to `"."` or omit it for single jobs. Do not pass shell commands, arbitrary directories, model overrides or legacy role options.

| Intent | Tool and sample arguments |
|---|---|
| Start an independent task | `gorchera_start_job {"goal":"Review error handling. Return a summary.","request_id":"review-001"}` |
| Find a previous submission | `gorchera_list_jobs {}` |
| Poll; wait up to 30 seconds | `gorchera_status {"job_id":"ID","wait":true,"wait_timeout":5,"compact":false}` |
| Inspect attempt history | `gorchera_events {"job_id":"ID","last_n":20}` |
| Inspect summary, proposed files and hashes | `gorchera_artifacts {"job_id":"ID"}` |
| Compare exact file or omit pathspec for all | `gorchera_diff {"job_id":"ID","pathspec":"main.py"}` |
| Accept for the next step, never write to the source | `gorchera_approve {"job_id":"ID"}` |
| Decline a proposal | `gorchera_reject {"job_id":"ID","reason":"Missed an edge case"}` |
| Add guidance before the next attempt, not mid-run | `gorchera_steer {"job_id":"ID","message":"Consider empty input"}` |
| Re-submit failed or rejected work after checking costs | `gorchera_retry {"job_id":"ID"}` |
| Re-submit interrupted work only after reconciliation | `gorchera_resume {"job_id":"ID"}` |
| Stop a pending or running job | `gorchera_cancel {"job_id":"ID","reason":"No longer needed"}` |
| Sequential proposals; only accepted files flow forward | `gorchera_start_chain {"workspace_dir":".","goals":[{"goal":"Propose a fix"},{"goal":"Check the proposed fix"}],"request_id":"chain-001"}` |
| Inspect sequence and current job | `gorchera_chain_status {"chain_id":"ID"}` |
| Pause between steps, not in the middle of the CLI call | `gorchera_pause_chain {"chain_id":"ID"}` |
| Continue a paused sequence | `gorchera_resume_chain {"chain_id":"ID"}` |
| Skip the current non-running step | `gorchera_skip_chain_goal {"chain_id":"ID"}` |
| Cancel unfinished steps | `gorchera_cancel_chain {"chain_id":"ID"}` |

**Workflow:** independent submissions run in parallel up to `policy.slots` (1–8, default 2 per instance). A chain advances in order. For AI jobs, inspect `review` via artifacts and diff before approving or rejecting. Validate the actual behavior separately. Checks cover JSON shape, allowed file set, Python compilation, JSON parsing and hashes, **not** arbitrary builds, test suites or correctness. The result is a proposal, not a checkout edit. Chain inputs contain the last accepted files, not a full chat transcript.

**Recovery:** state lives under `~/.gorchera-plus/runs` in a local SQLite database. Keep it private: goals, events and proposals are plain text. Client, plan path, provider, model and pin select a history. One writer per history; no network shares. Maximum 500 jobs per history, 32 goals per chain and 10 attempts per job. A worker has a 180-second time limit. A server exit may leave an interrupted job. Check the provider before resuming. Cancellation cannot undo upstream charges. Never auto-retry unknown submissions. The dashboard and `plus_runs` cover legacy plan snapshots only; use `gorchera_list_jobs` for native runs.

## Windows 빠른 설치 · v0.3.0

**[GorcheraPlus.exe 다운로드](https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.3.0/GorcheraPlus.exe)** · [SHA-256](https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.3.0/SHA256SUMS.txt) · Windows x64

1. EXE를 계속 사용할 폴더에 저장합니다. PowerShell에서 `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` 결과를 배포 해시와 비교합니다.
2. 더블클릭 후 **1 = Codex**, **2 = Claude Code**, **3 = 기타 클라이언트용 설정 JSON** 중 선택합니다. 1·2는 해당 CLI가 PATH에 있어야 합니다. 관리자 권한과 별도 Python, 원본 Gorchera는 필요 없습니다.
3. 선택한 AI 클라이언트를 완전히 재시작하고 **“gorchera-plus의 plus_preflight를 빈 인자로 호출해 작업 순서만 보여 줘”**라고 요청하세요. 기본값은 예제 파일이며 실제 프로젝트를 자동으로 읽지 않습니다.
4. EXE는 등록된 위치에서 직접 실행됩니다. 이동하거나 이름을 바꿀 때는 아래 제거 절차 후 다시 등록하세요.

## Instructions for AI agents · AI 설치 및 사용 계약

**When to use:** check a trusted plan before dispatch, summarize failed job records, check whether peer reviews have replies, or prepare a handoff. **Do not use** for arbitrary file search, running code, invoking reviewers, proving test correctness, or replacing an AI provider. The five plus_* tools below are read-only; native job controls above are not. A successful preflight is not permission to execute.

### Install only when the user requests it

- Identify the intended client and scope first. Do not change other clients, overwrite an existing entry or change security settings. Use the downloaded, checksum-verified EXE from its permanent directory. Choose **one** command:
  - Codex: `.\GorcheraPlus.exe install codex`
  - Claude Code: `.\GorcheraPlus.exe install claude`
  - Other stdio clients: `.\GorcheraPlus.exe install json` prints configuration. Merge only the new server entry into the client's supported format. It does not register automatically.
- To connect an existing project, append `--plan "C:\work\trusted\plan.json"` to the selected command. Otherwise the installer creates a demo in `~/.gorchera-plus/demo`. Never label demo hashes or results as project evidence. Inspect the trusted plan, rules and paths before registration. Use a dedicated directory: plus_runs can expose other run records in the same folder.
- **Source alternative** (Python 3.11+, no pip dependencies): from a permanent checkout run `python -I launch.py install codex`, `python -I launch.py install claude` or `python -I launch.py install json`. Keep both Python and the checkout in place.
- Restart the client, check that all 23 tools appear, then call `plus_preflight` with `{}`. For the demo expect `layers: [["inspect","verify"],["review"]]` and `slots: 2`. If tools are unavailable, check `codex mcp get gorchera-plus` or `claude mcp get gorchera-plus` and verify paths. Report registration separately from a successful tool call.

### Choose a tool by intent

| User intent | MCP name and arguments | Interpret the result |
| --- | --- | --- |
| “실행 전에 의존성과 경로 확인” | `plus_preflight {}` | Plan ID, layers, slots, model routes. No jobs started. |
| “어디서 막혔지?” | `plus_runs {}` | Local snapshots. Empty means no recorded runs. Never replay an uncertain submission. |
| “실패 이유와 토큰 합계 알려줘” | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | Expect one timeout and 42 reported tokens. A classification is not a confirmed root cause. |
| “반박에 답변이 빠졌는지 확인” | `plus_review` with `{"packet": ...}` where the value is the full [review JSON object](examples/review.json), not a filename | The example returns 2 reviewers and 2 exchanges. Escalate human_review=true. This checks structure, not truth. |
| “인계용 요약 준비” | `plus_checkpoint_draft {}` | Requires a recorded run for the current plan. Returns counts and digest; never publishes them. |

Use only approved, sanitized inputs. Do not request keys or send raw private logs. If no run exists, ask before running a plan. Only the legacy run --engine bridge requires separate Gorchera. MCP registration itself runs no jobs.

**제거·교체 / Remove or switch plans:** inspect the existing entry first. With approval run only the relevant command: `codex mcp remove gorchera-plus` or `claude mcp remove --scope user gorchera-plus`. For manual JSON, remove only that entry. This leaves the EXE, plans and run history intact. Register again to switch paths; restart after plan changes.

## 소스에서 로컬 검증하기


Python 3.11 이상에서 저장소 루트로 이동합니다. 기본 예제에는 외부 패키지·계정·모델이 필요하지 않습니다.

```sh
python -m gplus plan examples/plan.json
```

출력된 경로와 작업 순서를 확인하고 아래 **PLAN_ID**를 실제 64자리 id로 바꾸세요. 경로와 입력이 다르면 id도 달라집니다.

```sh
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
```

[예제 계획](examples/plan.json)은 [모의 검토 기록](examples/review.json)의 파일 지문과 기대값을 확인한 뒤 상호 검토 형식을 검사합니다. 정상 결과는 inspect·verify·review 모두 **done**입니다. 파일 내용이 바뀌면 기존 승인을 거부합니다. 새 계획을 승인해도 기대 해시가 다르면 verify는 blocked, review는 pending입니다. 기대값은 신뢰할 수 있는 원본과 대조한 뒤에만 바꾸세요.

## 기존 계획 파일 기능과 경계 (run --engine)

1. **사전 검사** — plan은 입력 경로와 용량, 엔진 작업의 Git 상태·명령·실행 파일을 확인합니다. doctor는 별도 설치한 엔진과 연결을 확인합니다.
2. **규칙** — rules에 검토한 지침만 쓰세요. rules_file과 rules_sha256을 지정하면 원문이 바뀔 때 중단합니다. 문서를 자동 해석하지 않습니다.
3. **작업** — inspect는 파일 지문을 기록하고 verify는 기대 해시와 비교합니다. implement·fix·integrate는 별도 Gorchera 엔진에 맡깁니다.
4. **경로 선택** — 활성화한 Codex·Claude 후보 중 조건에 맞는 첫 경로를 사용합니다. 잔여 한도는 실시간으로 조회하지 않습니다.
5. **실행 순서** — needs가 모두 성공해야 다음 작업을 시작합니다. slots는 동시 엔진 작업 수를 1~8개로 제한합니다.
6. **실패 처리** — audit는 작업 JSON 배열에서 오류 유형을 집계합니다. submitting에 멈추면 재요청 전에 엔진 기록부터 확인하세요.
7. **사용량** — 입력 바이트와 지시문 길이를 제한합니다. 보고되지 않은 토큰은 0으로 보지 않습니다.
8. **인계** — handoff는 실행 기록에서 상태별 건수와 해시를 추출합니다. RepoPlane 초안만 만들며 전송하지 않습니다.
9. **상호 검토** — review는 제출한 의견의 근거·반박·답변과 모델명 일치를 검사합니다. 미해결 쟁점은 후속 작업을 막습니다. 모델을 호출하지 않습니다.
10. **모니터링** — dashboard는 Tk로 1초마다 로컬 상태를 읽습니다. mcp는 사전 검사·기록·인계 초안과 입력 데이터 분석·상호 검토를 제공하며 작업을 실행하지 않습니다.

## 기존 계획 상태 확인과 MCP 연결

```sh
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json
```

두 명령은 별도 프로세스입니다. 화면에는 Tk가 필요합니다. MCP 호스트에는 작업 폴더를 이 저장소로, 명령을 `python`, 인수를 `["-m","gplus","mcp","examples/plan.json"]`으로 지정합니다. stdio 서버는 입력을 기다립니다. 계획 파일을 수정했다면 다시 시작하세요.

| 도구 | 결과 |
| --- | --- |
| plus_audit | 전달한 작업 배열의 실패 유형과 보고된 토큰 합계 |
| plus_review | 전달한 상호 검토 기록의 형식과 미해결 여부 |
| plus_preflight | 현재 계획 ID, 의존 단계, 동시 작업 상한, 선택 경로 |
| plus_runs | 계획 폴더의 .gplus 실행 기록 전체. 공유 범위별로 폴더를 분리하세요. |
| plus_checkpoint_draft | 현재 계획 실행 후 상태 집계 및 해시. 자동 저장하지 않습니다. |

`python -m gplus audit jobs.json`은 내보낸 작업 배열을 읽습니다. 오류 분류는 메시지 기반 추정입니다. `python -m gplus handoff examples/.gplus/PLAN_ID.json`은 개별 실행 기록을 요약합니다. 기록은 로컬에 보관하고 공개 저장소에 올리지 마세요.

## 기존 계획용 외부 엔진 연결 (선택 · 실험적)

`python -m gplus doctor ENGINE_PATH`에서 ENGINE_PATH는 별도로 설치한 신뢰할 수 있는 Gorchera 실행 파일 경로입니다. 연결 성공은 모델 인증이나 작업 성공을 보장하지 않습니다.

다음은 **형식 예시**입니다. 별도 작업 폴더에 plan.json을 두고 그 아래 project에 커밋된 깨끗한 Git 저장소를 준비하세요. 실제 도구와 모델 ID를 확인하고 사용 권한과 비용을 검토한 경우에만 enabled를 true로 바꾸세요.

```json
{
  "policy": {
    "rules": ["Only change the declared file."],
    "engine_allowed": true, "slots": 1,
    "commands": ["go build ./...", "go test ./..."]
  },
  "profiles": {
    "local": {"provider":"codex","model":"REPLACE_ME","enabled":false,"metered":true}
  },
  "jobs": [{
    "id":"fix", "mode":"fix", "workspace":"project",
    "goal":"Correct empty input handling", "acceptance":"Empty input returns an error",
    "writes":["parse.go"], "routes":["local"], "allow_metered":true,
    "build":"go build ./...", "test":"go test ./..."
  }]
}
```

검토 후 `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH`로 실행합니다. 작업별 Git 루트는 겹치면 안 됩니다. needs는 실행 순서만 제어하며 결과를 자동 병합하지 않습니다. effort나 via를 강제할 수 없는 후보는 제외합니다. 역할별 모델은 요청값이며 실제 제공 모델을 증명하지 않습니다.

- **비용·권한:** 외부 작업은 코드와 지시문을 제공자에게 보내거나 프로젝트 스크립트를 실행할 수 있습니다. writes는 지시일 뿐 접근 통제가 아닙니다. 신뢰하는 저장소와 도구만 사용하세요.
- **검증:** 엔진의 done과 engine_verification_recorded 이벤트 유무를 확인합니다. 개별 테스트 결과나 변경 파일 적합성까지 보증하지는 않습니다. 별도로 검토하세요.
- **복구:** --seconds는 관찰 기한(기본 120초)입니다. 종료 후 작업 지속이나 취소를 보장하지 않습니다. 같은 승인으로 재실행하면 running을 조회하며 submitting은 재전송하지 않습니다. 비정상 종료 후 scheduler.lock이 남으면 다른 프로세스와 원래 작업 상태부터 확인하세요.

## 검증

Windows 빌드: Python 3.11과 PyInstaller 6.22.3에서 저장소 루트 기준으로 실행합니다.

```powershell
python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
```

```sh
python -m unittest discover -s tests -v
```

0.3.0은 독립 엔진에서 Codex·Claude Code로 각각 실제 텍스트 자문 응답을 확인했습니다. 병렬 검증은 시험용 CLI 두 개로 진행했습니다. 실제 프로젝트의 자동 빌드나 원본 적용은 검증 범위가 아닙니다. 원본 엔진 소스나 실행 파일은 포함하지 않습니다.
