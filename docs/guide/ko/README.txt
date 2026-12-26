Gorchera Plus 0.6.0  |  Windows x64  |  한국어

https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0
GorcheraPlus.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraPlus.exe
GorcheraProviders.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraProviders.exe
SHA256SUMS.txt  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/SHA256SUMS.txt

GorcheraPlus.exe 하나로 실행됩니다. 직접 실행하면 설치 메뉴와 선택형 관리 화면 안내가 표시됩니다.
MCP 모드에서는 메뉴를 띄우지 않습니다. GorcheraProviders.exe는 설치하거나 계속 켜 둘 필요가 없습니다.

실행 전에 작업 계획을 검토하고, 실행 후에는 검증 근거와 미해결 이슈를 확인하는 로컬 CLI·MCP 도구입니다.

Gorchera (https://github.com/knewstimek/gorchera)와 함께 사용할 수 있는 독립 Python 도구입니다. API 키나 엔진 없이 로컬 예제를 실행해 보세요. Gorchera의 공식 배포판이나 포크가 아닙니다.

=== Windows 빠른 설치 · v0.6.0

1. EXE를 계속 사용할 폴더에 저장합니다. PowerShell에서 `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` 결과를 배포 해시와 비교합니다.
2. 더블클릭 후 1 = Codex, 2 = Claude Code, 3 = 기타 클라이언트용 설정 JSON 중 선택합니다. 1·2는 해당 CLI가 PATH에 있어야 합니다. 관리자 권한과 별도 Python, 원본 Gorchera는 필요 없습니다.
   두 번째 메뉴는 Enter = 로컬 검증, 1 = Codex, 2 = Claude Code, 3 = Gemini CLI, 4 = agy입니다. AI 사용은 모델 ID와 비용 동의가 필요합니다.
3. 선택한 AI 클라이언트를 완전히 재시작하고 “gorchera-plus의 plus_preflight를 빈 인자로 호출해 작업 순서만 보여 줘”라고 요청하세요. 기본값은 예제 파일이며 실제 프로젝트를 자동으로 읽지 않습니다.
4. EXE는 등록된 위치에서 직접 실행됩니다. 이동하거나 이름을 바꿀 때는 아래 제거 절차 후 다시 등록하세요.

=== 관리 화면 없이 CLI로 사용하기

기본 설치는 아래 Windows 빠른 설치를 따르세요. 고정 모델 풀은 `install json --worker ...`만으로 충분합니다.
관리 프로필이 필요한 경우에도 메인 EXE만으로 만들 수 있습니다. 다음 예시는 외부 AI를 호출하지 않는 수동 인계 경로입니다.

.\GorcheraPlus.exe profile init --worker manual:example --slots 2 --enable
.\GorcheraPlus.exe profile show
.\GorcheraPlus.exe install json --managed

`profile init`은 기존 프로필을 덮어쓰지 않습니다. `--enable`을 생략하면 초기 배정은 OFF입니다.
저장된 `~/.gorchera-plus/providers/providers.json`에서 작업자 설정을 변경할 수 있습니다.
출력된 JSON의 `gorchera-plus-managed` 항목만 클라이언트 설정에 병합하고 재시작하세요.
스케줄러는 MCP 서버 안에서 실행됩니다. 관리 화면은 일반 서버가 아닌 관리 프로필 서버의 상태를 표시합니다.

=== AI Provider Manager · 선택 사항

관리 화면을 쓰려면 GorcheraProviders.exe를 GorcheraPlus.exe와 같은 폴더에 두고 직접 실행하세요.
상단에 사용 모델·실행 중·배정 대기·수동 인계·검토 필요·완료를 따로 표시합니다. 미연결 상태에서 —는 0이 아닙니다.
소스에서 실행할 때는 Windows의 `ProviderManager.vbs`를 엽니다(Python 3.11+, tkinter, pythonw 필요).
기존 MCP나 대시보드는 자동으로 변경되지 않습니다.

1. 모델 추가에서 제공자·정확한 모델 ID·담당 업무·우선순위·동시 수를 선택합니다.
   웹 브리지는 default, 수동 웹앱은 구분용 라벨을 씁니다. 필요시 신뢰하는 어댑터 JSON을 먼저 연결하세요.
2. 배정 허용은 기본 OFF입니다. 목록에 반영한 뒤 설정 저장을 누릅니다.
   모델 1~16개, 전체 1~8 슬롯입니다. ON인 자동 경로는 목표와 이전 승인 요약을 받을 수 있습니다.
   운영자 관리 프로필은 텍스트 전용입니다. 파일 공유는 지원하지 않습니다.
3. MCP 설정 내보내기를 누르면 `~/.gorchera-plus/providers/`에 `codex-managed.toml`과
   `mcp.json`이 생깁니다. Codex에서는 TOML 항목만, JSON 클라이언트에서는 해당 서버 항목만 병합합니다.
   전체 설정을 덮어쓰지 마세요. 클라이언트를 재시작한 뒤 gorchera-plus-managed 서버의
   `plus_scheduler {}`와 관리자 화면을 확인합니다. 동일 프로필에 하나의 서버만 실행하세요.
   저장된 프로필에서 CLI로 JSON만 출력하려면 `GorcheraPlus.exe install json --managed`를 사용합니다.
4. 활성화·우선순위·담당 업무·동시 수는 저장 후 약 1초 간격으로 다시 읽으며 배정 직전에도 확인합니다.
   실행 중인 작업은 유지합니다. 같은 순위는 순환하며 1이 가장 높습니다. 개별 동시 수와 전체 슬롯,
   계획의 슬롯 상한을 모두 지킵니다. 모델 ID·제공자·어댑터 변경 시 기존 관리 서버는 신규 배정을 보류합니다.
   기존 작업과 대기열을 확인하고 설정을 다시 내보내 재연결하세요. 변경 전 기록은 별도이며 이전되지 않습니다.
5. 관리 서버에서만 시작 도구에 `task_type`을 지정할 수 있습니다. `any`(기본)는 업무를 제한하지 않습니다.
   `code`, `review`, `research`, `writing`은 해당 업무 또는 모든 업무를 허용한 모델만 선택합니다.
   자연어에서 난이도나 업무를 추정하지 않습니다. 예: `plus_start_batch` 인자:

{"request_id":"managed-01","goals":[{"goal":"Review the proposal","task_type":"review"},{"goal":"Draft the summary","task_type":"writing"}]}

- `policy_wait`는 설정 불일치 또는 사용 가능한 업무 후보 없음, `quota_wait`는 한도 보류입니다.
  CLI 누락 시 해당 모델을 제외하고 다시 확인합니다. 사용 OFF나 슬롯 축소로 진행 작업을 취소하지 않습니다.
- 연결 · 사용량 확인은 선택 모델에 대한 수동 조회입니다. Claude Code는 /usage, agy는 Gemini Models 그룹의
  usage 메타데이터, Gemini 웹은 로컬 /health만 확인합니다. 다른 자동 경로는 실행 파일/설정만 확인합니다.
  숫자는 조회 당시 표시값이며 실제 배정은 활성 설정과 확인된 거절에 따릅니다. 미확인은 0이 아닙니다.
- 관리 화면은 집계 스냅샷만 읽습니다. 배정 횟수는 재시도 포함, 수동 인계 점유는 자동 슬롯과 별개입니다.
  목표와 답변은 화면용 상태 파일에서 제외되지만 기존 작업 DB에는 저장되므로 개인 폴더를 보호하세요.

=== CLI와 웹앱 연결

기존 설치나 브라우저를 바꾸지 않고, 먼저 `install json`으로 새 서버 설정을 출력하세요.
아래 예제의 MODEL_ID는 해당 CLI가 지원하는 실제 모델명으로 바꿉니다.
`--worker`로 등록한 모든 자동 대상에 목표와 승인된 이전 요약이 전달될 수 있습니다.
허용한 계정·제공자만 등록하세요. 민감한 자료나 인증정보는 보내지 마세요.

# 1. 내장 CLI — Gemini CLI와 Antigravity(agy)는 별도 프로그램입니다.
.\GorcheraPlus.exe install json --worker gemini:MODEL_ID --worker agy:gemini-4-neon-xhigh

# 2. Gemini 웹 브리지와 수동 웹앱 예시 (파일 공유 없는 별도 풀)
.\GorcheraPlus.exe install json --worker gemini-web:default --worker manual:chatgpt --worker manual:claude

- 내장 CLI: `codex`, `claude`, `gemini`, `agy`. 단일 `--provider`와 병렬 `--worker` 모두 지원합니다.
  agy 내장 경로는 Gemini 모델용입니다. Gemini와 agy에는 plan 모드와 JSON 응답을 요청합니다.
  stdin을 읽고 response 필드에 제안 JSON을 반환하는 CLI 버전이 필요합니다. CLI 정책·계정·요금은 별도로 확인하세요.
  실행 모드는 완전한 OS 격리가 아닙니다. 모델 ID 미보고 시 실제 응답 모델은 미확인입니다.
- `gemini-web:default`: 사용자가 별도로 준비한 로컬 웹 브리지 `127.0.0.1:8765/gemini`에 연결합니다.
  브라우저 실행·로그인·모델 지정은 Plus가 하지 않습니다. 웹 요청은 경로당 동시 1개, 직렬화된 본문 32 KiB 이내입니다.
  실패 또는 취소 시 웹에서 이미 실행되었을 수 있으므로 실제 처리 여부를 확인하세요.
- `manual:LABEL`: 전용 연동이 없는 사이트용 수동 방식입니다. 자동 작업자와 섞으면 명시적으로 지정해야 합니다.
  수동 인계는 자동 슬롯을 차지하지 않습니다. 수동 모드에서만 도구 2개가 추가됩니다(총 27개).
  웹 경로와 text CLI는 `--share`와 조합할 수 없습니다. 답변은 12,000자 이내입니다.

--- 수동 웹앱 사용 순서

1. `gorchera_start_job {"goal":"Question","workers":["manual:chatgpt"]}` 호출 후 작업 ID를 받습니다.
2. `plus_scheduler {}`의 manual_pending 또는 `awaiting_reply` 상태를 확인합니다.
3. `plus_web_request {"job_id":"ID"}`에서 prompt만 복사해 웹앱에 전달합니다. ticket은 웹앱에 보내지 않습니다.
4. `plus_web_reply {"job_id":"ID","ticket":"TICKET","answer":"ANSWER"}`을 호출합니다.
   티켓은 30분·해당 작업 시도에 한해 일회용입니다. 서버 재시작/만료 시 새로 조회하세요.
5. 출처와 모델이 자동 검증된 답이 아닙니다. `gorchera_artifacts`로 확인 후 별도로 승인/거절합니다.

--- 추가 프로그램과 웹 브리지

직접 검토한 로컬 JSON 설정 예시입니다. 이름과 절대 경로·인자를 실제 프로그램에 맞추세요.
모델 이름을 그대로 전달할 필요가 없으면 고정 인자만 사용합니다.

{
  "other-cli": {"type":"cli","executable":"D:/AI/worker.exe","args":["--model","{model}"],"output":"text"},
  "other-web": {"type":"web","port":8766,"path":"/ask"}
}

.\GorcheraPlus.exe install json --adapters D:\AI\adapters.json --worker other-cli:MODEL_ID --worker other-web:default

- CLI는 신뢰하는 로컬 실행 파일과 고정 인자 배열만 사용합니다. stdin으로 UTF-8 요청을 전달합니다.
  출력 형식은 일반 텍스트 `text`, 제안 객체 `proposal` (summary·changes),
  제안 JSON 문자열을 감싼 `response` 또는 `result`입니다. 다른 규격은 별도 변환기가 필요합니다.
  Windows는 직접 실행되는 .exe가 필요합니다. 명령 셸·키·프로젝트가 제공한 미검토 설정을 등록하지 마세요.
  설정 JSON은 등록 시 해시로 고정되며 설정 변경 후에는 다시 등록합니다. 실행 파일 자체나 브리지 서버를 인증하는 기능은 아닙니다.
- 웹 브리지는 실제 해당 사이트를 지원하는 별도 로컬 프로그램이 필요합니다. 127.0.0.1 고정,
  POST JSON `{"prompt":"..."}` → HTTP 200 `{"answer":"..."}` 규격입니다. 리디렉션·일반 인터넷 URL은 허용하지 않습니다.
  해당 포트 소유자·계정·브리지 보안은 운영자가 확인하세요. 오류 응답의 임의 재전송은 하지 않습니다.
- 이 버전은 로컬 모의 제공자와 왕복 규격을 검증했습니다. 모든 서비스의 자동화, 실계정 동작 및 한도 인식을 보증하지 않습니다.

=== 작업자 자동 배정 (선택 사항)

기존 단일 모델 구성은 23개 도구를 유지합니다.
새 구성은 등록한 모든 제공자에게 목표·공유 파일·이전 체인 단계의 승인된 요약을 보낼 수 있습니다.
구독 사용량이 발생할 수 있으니 허용한 모델만 등록하세요. 다음은 설정 JSON 출력 예시입니다.
MODEL_A, MODEL_B를 실제 사용 가능한 모델 ID로 바꾸세요. 기존 등록을 덮어쓰지 않습니다.

python -I launch.py install json --worker codex:MODEL_A:2 --worker claude:MODEL_B:1

- `--worker PROVIDER:MODEL[:CAPACITY]`는 반복 가능하며 `--provider/--model`과 함께 쓰지 않습니다.
  전체 상한은 계획의 `policy.slots`(기본 2), 개별 상한은 기본 1입니다. 위 예시에서 3개 동시 실행에는
  slots 3 이상이 필요합니다. 같은 제공자의 모델들은 한도 보류를 공유합니다(동일 서버 기록 내).
- 이 모드는 25개 도구를 제공합니다. `plus_scheduler {}`로 실행 중인 작업·모델별 점유·보류를 봅니다.
  `plus_start_batch`는 독립 목표 1~32개를 검증한 뒤 한 번에 대기열에 넣습니다.
  같은 요청을 재조회할 때는 동일한 request_id와 동일한 인자를 사용하세요.
  작업마다 workers로 후보를 제한할 수 있습니다. 생략 시 등록한 전체 모델이 후보입니다.

{"request_id":"review-001","goals":[{"goal":"Check edge cases","workers":["codex:MODEL_A"]},{"goal":"Review the requirements"}]}

- 단일 작업과 체인은 기존 시작 도구에서 선택적으로 `workers` 목록을 받습니다.
  가능한 모델을 순환 배정하고 응답을 받는 즉시 빈 슬롯을 채웁니다. 체인의 후속 목표는 이전 단계 승인 후에만 실행합니다.
- 명시적 한도 거절을 인식하면 같은 작업 ID로 다른 허용 후보에 현재 단계만 다시 맡깁니다(총 10회 상한).
  완료된 체인 단계의 검증된 파일과 직전 승인 요약은 유지하지만, 중단된 호출 내부의 미반환 결과는 복구하지 못합니다.
  시간 초과·인증 실패·일반 429·불명확한 출력은 자동 재전송하지 않습니다.
- 모든 후보가 보류되면 `quota_wait`입니다. 신뢰할 수 있는 절대 초기화 시각(Unix 초 또는 시간대 포함 ISO)이 있으면
  해당 시각에 후보로 복귀합니다. 이는 잔여량 확인이나 작업 성공 보장이 아닙니다.
  시각 미상(null)이면 직접 제공자의 회복을 확인한 뒤 서버를 종료하고 동일한 mcp 명령에
  `--recheck codex` 또는 `--recheck claude`를 한 번만 추가해 재시작하세요.
  기존 interrupted 작업은 외부 실행 여부를 확인하고 명시적으로 resume하세요. 이 옵션을 상시 등록하지 마세요.
- 모델 풀·순서·동시수 변경 시 별도 기록과 공유 핀이 사용됩니다. 이 기능은 네이티브 제안 모드용이며
  원본 저장소를 자동 편집하거나 실제 빌드하지 않습니다. 실제 제공자별 오류 문구·한도 초기화는 별도 확인이 필요합니다.

=== Gorchera 없이 실행하는 독립 작업 엔진

MCP 도구 23개를 사용하는 데 Gorchera를 별도로 설치할 필요가 없습니다. 계획 및 검토 도구 5개와 작업 및 체인 제어 도구 18개가 Plus 내부에서 실행됩니다. Plus는 독립 구현이며 Gorchera의 모든 옵션과 호환되지는 않습니다. 이 서버에서 제공하는 도구 스키마를 사용하세요. 인식하지 못하는 매개변수는 아무 알림 없이 무시하지 마세요.

--- 1. 호스트와 작업자를 따로 선택하세요

- Host: 등록할 클라이언트입니다. EXE 실행 후 1 Codex, 2 Claude Code, 3 수동 JSON 중 고릅니다.
- Worker: 두 번째 질문에서 Enter는 로컬 검증만, 1은 Codex, 2는 Claude Code, 3은 Gemini CLI, 4는 agy입니다. AI를 선택하면 실제 사용 가능한 모델 ID를 입력하고 비용 및 전송을 확인하세요. 호스트와 작업자는 달라도 됩니다.
- 로컬 모드는 계획을 검증하거나 명시적으로 공유한 파일의 구문과 해시를 확인합니다. 자연어로 요청한 작업을 수행하는 기능은 제공하지 않습니다. 로컬 `done`은 AI가 목표를 달성했다는 뜻이 아닙니다. Windows EXE에서 로컬 검사를 실행하는 데 API 키, Python, AI 작업자가 필요하지 않습니다.
- AI 모드를 사용하려면 제공업체의 CLI를 별도로 설치하고 로그인한 뒤 목표를 전송할 권한을 얻어야 합니다. 제공업체에서 요금을 청구할 수 있습니다. 이 서버에 접근 권한이 있는 모든 클라이언트가 작업을 제출할 수 있으므로 신뢰할 수 있는 호스트를 사용하세요. 출처나 내용을 알 수 없는 프로젝트를 검토할 때는 로컬 모드를 사용하세요. 단일 제공업체 모드에서는 제공업체를 전환하지 않습니다. 제공업체 풀이 구성되어 있으면 할당량 초과로 요청이 거절된 사실을 확인한 뒤 사용 가능한 다른 경로로 재시도할 수 있습니다. 기본적으로 프로젝트 파일은 공유되지 않습니다.

--- 2. 프로젝트 컨텍스트 지정하기(선택 사항)

예제의 MODEL_ID를 계정에서 사용할 수 있는 모델로 바꾸세요. GUI와 명령줄 중 한 가지 방법으로만 등록하세요.

# Codex를 호스트로, Claude Code를 작업자로 사용하고 프로젝트 파일은 공유하지 않기
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# Claude Code를 호스트로, Codex를 작업자로 사용하고 검사 작업 하나의 파일을 고정하기
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source

두 번째 명령에 사용할 최소 계획입니다. 승인된 텍스트 파일과 같은 위치에 저장하세요.

{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}

`engine_allowed`은 기존 방식의 계획 실행 요청만 제어합니다. 운영자가 설정한 `--provider`는 내장 AI 기능의 사용 여부를 제어합니다. 공유에 동의하기 전에 모든 파일을 검사하세요. `--share`을 사용하면 해당 UTF-8 파일이 호스트에 공유되며, AI 모드에서는 선택한 제공업체에도 공유됩니다. 파일은 최대 32개, 직렬화한 입력은 최대 128 KiB입니다. 인증 정보나 운영 환경의 로그를 공유하지 마세요. 고정한 파일 목록이나 파일 내용이 바뀌면 다시 등록해야 합니다. 구성, CLI 권한, 제공업체 인증도 신뢰 경계에 포함됩니다. 임시 작업 디렉터리는 운영체제 수준의 완전한 샌드박스가 아닙니다.

--- 3. AI 에이전트 사용 지침 및 제어 도구 18개

다른 설치본의 도구 대신 이 서버에서 제공하는 `gorchera_*` 도구를 사용하세요. 시작 도구의 설명에서 현재 모드를 확인하세요. 승인 없이 유료 작업을 제출하지 마세요. 반환된 `id`를 복사하고, 요청 내용이 완전히 동일할 때만 같은 `request_id`을 재사용하세요. 단일 작업에서는 `workspace_dir`를 `"."`로 설정하거나 생략하세요. 셸 명령, 임의의 디렉터리, 모델 재정의 값, 기존 역할 옵션은 전달하지 마세요.

| 작업 목적 | 도구 및 인수 예시 |
|---|---|
| 독립 작업 시작 | `gorchera_start_job {"goal":"Review error handling. Return a summary.","request_id":"review-001"}` |
| 이전에 제출한 작업 찾기 | `gorchera_list_jobs {}` |
| 상태 조회(최대 30초 대기) | `gorchera_status {"job_id":"ID","wait":true,"wait_timeout":5,"compact":false}` |
| 시도 이력 확인 | `gorchera_events {"job_id":"ID","last_n":20}` |
| 요약, 제안된 파일 및 해시 확인 | `gorchera_artifacts {"job_id":"ID"}` |
| 특정 파일을 비교하거나 pathspec을 생략해 전체 비교 | `gorchera_diff {"job_id":"ID","pathspec":"main.py"}` |
| 다음 단계에 사용할 제안 승인(원본 파일에는 쓰지 않음) | `gorchera_approve {"job_id":"ID"}` |
| 제안 거절 | `gorchera_reject {"job_id":"ID","reason":"Missed an edge case"}` |
| 실행 중에는 기다렸다가 다음 시도 전에 지침 추가 | `gorchera_steer {"job_id":"ID","message":"Consider empty input"}` |
| 비용을 확인한 뒤 실패했거나 거절된 작업 다시 제출 | `gorchera_retry {"job_id":"ID"}` |
| 실제 처리 상태를 확인하고 기록을 정리한 뒤 중단된 작업 다시 제출 | `gorchera_resume {"job_id":"ID"}` |
| 대기 중이거나 실행 중인 작업 중지 | `gorchera_cancel {"job_id":"ID","reason":"No longer needed"}` |
| 순서대로 제안 생성(승인한 파일만 다음 단계로 전달) | `gorchera_start_chain {"workspace_dir":".","goals":[{"goal":"Propose a fix"},{"goal":"Check the proposed fix"}],"request_id":"chain-001"}` |
| 단계 순서와 현재 작업 확인 | `gorchera_chain_status {"chain_id":"ID"}` |
| CLI 호출이 끝난 뒤 다음 단계 전에 일시 중지 | `gorchera_pause_chain {"chain_id":"ID"}` |
| 일시 중지된 체인 계속 진행 | `gorchera_resume_chain {"chain_id":"ID"}` |
| 현재 단계가 실행 중이 아닐 때 건너뛰기 | `gorchera_skip_chain_goal {"chain_id":"ID"}` |
| 완료되지 않은 단계 취소 | `gorchera_cancel_chain {"chain_id":"ID"}` |

작업 흐름 — 독립 작업은 최대 `policy.slots`개까지 병렬로 실행됩니다(1–8개, 인스턴스당 기본값 2개). 체인은 단계 순서대로 진행됩니다. AI 작업을 승인하거나 거절하기 전에 산출물과 변경 내역에서 `review`를 확인하세요. 실제 동작은 별도로 검증하세요. 검사는 JSON 구조, 허용된 파일 목록, Python 컴파일, JSON 파싱 및 해시를 확인하며, 임의의 빌드, 테스트 모음 실행, 결과의 정확성 검증은 포함하지 않습니다. 결과는 변경 제안으로 제공되며 체크아웃에는 직접 반영되지 않습니다. 체인 입력에는 마지막으로 승인된 파일이 포함되며 전체 대화 기록은 포함되지 않습니다.

복구 — 상태는 `~/.gorchera-plus/runs` 아래의 로컬 SQLite 데이터베이스에 저장됩니다. 목표, 이벤트 및 제안이 평문으로 저장되므로 접근을 제한하세요. 클라이언트, 계획 경로, 제공업체, 모델, 파일 고정 설정의 조합에 따라 사용할 이력이 결정됩니다. 이력 하나에는 한 프로세스만 쓸 수 있으며 네트워크 공유 위치는 사용할 수 없습니다. 이력당 최대 500개 작업, 체인당 최대 32개 목표, 작업당 최대 10회 시도가 허용됩니다. 작업자의 실행 시간은 180초로 제한됩니다. 서버가 종료되면 작업이 중단된 상태로 남을 수 있습니다. 재개하기 전에 제공업체에서 작업 상태를 확인하세요. 작업을 취소해도 제공업체가 이미 부과한 요금은 취소되지 않습니다. 제출 결과가 불확실한 작업을 자동으로 재시도하지 마세요. 대시보드와 `plus_runs`는 기존 방식으로 실행한 계획의 스냅샷만 표시합니다. 내장 엔진의 실행을 확인하려면 `gorchera_list_jobs`을 사용하세요.

=== AI 에이전트 설치 및 사용 지침

사용할 때 — 신뢰할 수 있는 계획을 실행하기 전에 점검하거나, 실패한 작업 기록을 요약하거나, 동료 검토에 답변이 달렸는지 확인하거나, 인계 자료를 준비할 때 사용하세요. 임의의 파일 검색, 코드 실행, 검토자 호출, 테스트의 정확성 입증 또는 AI 제공업체 대체 용도로는 사용하지 마세요. 아래의 plus_* 도구 5개는 읽기 전용이며, 위의 내장 작업 제어 도구는 상태를 변경할 수 있습니다. 사전 점검을 통과했더라도 실행하려면 별도의 승인이 필요합니다.

--- 사용자가 요청한 경우에만 설치하기

- 먼저 사용할 클라이언트와 적용 범위를 확인하세요. 다른 클라이언트를 변경하거나 기존 항목을 덮어쓰거나 보안 설정을 변경하지 마세요. 다운로드 후 체크섬을 확인한 EXE를 계속 사용할 디렉터리에 두고 실행하세요. 명령은 하나만 선택하세요.
  - Codex — `.\GorcheraPlus.exe install codex`
  - Claude Code — `.\GorcheraPlus.exe install claude`
  - 기타 stdio 클라이언트 — `.\GorcheraPlus.exe install json`은 구성 내용을 출력합니다. 클라이언트가 지원하는 형식에 맞춰 새 서버 항목만 추가하세요. 자동으로 등록되지는 않습니다.
- 기존 프로젝트를 연결하려면 선택한 명령 뒤에 `--plan "C:\work\trusted\plan.json"`을 추가하세요. 생략하면 설치 프로그램이 `~/.gorchera-plus/demo`에 데모를 만듭니다. 데모의 해시나 결과를 프로젝트의 검증 자료로 표시하지 마세요. 등록 전에 신뢰할 수 있는 계획, 규칙 및 경로를 점검하세요. plus_runs는 같은 폴더에 있는 다른 실행 기록도 표시할 수 있으므로 전용 디렉터리를 사용하세요.
- 소스에서 실행하는 방법(Python 3.11+ 필요, pip 의존성 없음) — 계속 사용할 체크아웃 디렉터리에서 `python -I launch.py install codex`, `python -I launch.py install claude` 또는 `python -I launch.py install json`을 실행하세요. Python 설치 위치와 체크아웃 경로를 그대로 유지하세요.
- 클라이언트를 다시 시작하고 도구가 구성에 맞게 23개(기본), 25개(모델 풀), 27개(수동 인계 포함) 중 하나로 표시되는지 확인한 뒤 `{}`를 인수로 `plus_preflight`를 호출하세요. 데모에서는 `layers: [["inspect","verify"],["review"]]`과 `slots: 2`가 반환됩니다. 도구를 사용할 수 없으면 `codex mcp get gorchera-plus` 또는 `claude mcp get gorchera-plus`를 확인하고 경로를 점검하세요. 등록 여부와 도구 호출 성공 여부는 각각 보고하세요.

--- 목적에 맞는 도구 선택하기

| 사용자 요청 | MCP 도구 이름 및 인수 | 결과 해석 |
| --- | --- | --- |
| “실행 전에 의존성과 경로 확인” | `plus_preflight {}` | 계획 ID, 계층, 슬롯, 모델 경로를 표시합니다. 작업은 시작되지 않습니다. |
| “어디서 막혔지?” | `plus_runs {}` | 로컬 스냅샷을 표시합니다. 결과가 비어 있으면 기록된 실행이 없는 것입니다. 처리 여부가 불확실한 요청은 다시 제출하지 마세요. |
| “실패 이유와 토큰 합계 알려줘” | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | 예제에서는 시간 초과 1건과 보고된 토큰 42개가 표시됩니다. 분류 결과만으로 근본 원인을 확정할 수는 없습니다. |
| “반박에 답변이 빠졌는지 확인” | `plus_review`에 `{"packet": ...}`를 전달하세요. 값에는 파일 이름 대신 검토 JSON 객체 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json) 전체를 넣으세요. | 예제에서는 검토자 2명과 의견 교환 2건이 반환됩니다. human_review=true이면 사람에게 검토를 요청하세요. 검사는 구조만 확인하며 내용의 사실 여부는 판단하지 않습니다. |
| “인계용 요약 준비” | `plus_checkpoint_draft {}` | 현재 계획의 실행 기록이 필요합니다. 건수와 요약을 반환하며 외부에 게시하지 않습니다. |

승인받고 민감 정보를 제거한 입력만 사용하세요. 키를 요청하거나 비공개 로그 원본을 전송하지 마세요. 실행 기록이 없다면 계획을 실행하기 전에 사용자에게 확인하세요. 기존의 run --engine 연동 기능을 사용할 때만 Gorchera를 별도로 설치해야 합니다. MCP 등록 과정에서는 작업을 실행하지 않습니다.

등록 제거 또는 계획 전환 — 먼저 기존 등록 항목을 확인하세요. 승인받은 뒤 해당하는 명령인 `codex mcp remove gorchera-plus` 또는 `claude mcp remove --scope user gorchera-plus` 중 하나만 실행하세요. JSON을 직접 편집하는 경우 해당 항목만 제거하세요. EXE, 계획, 실행 기록은 보존됩니다. 경로를 바꾸려면 다시 등록하고, 계획을 변경한 뒤에는 클라이언트를 다시 시작하세요.

=== 소스에서 로컬 검증하기

Python 3.11 이상에서 저장소 루트로 이동합니다. 기본 예제에는 외부 패키지·계정·모델이 필요하지 않습니다.

python -m gplus plan examples/plan.json

출력된 경로와 작업 순서를 확인하고 아래 PLAN_ID를 실제 64자리 id로 바꾸세요. 경로와 입력이 다르면 id도 달라집니다.

python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json

예제 계획 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/plan.json)은 모의 검토 기록 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json)의 파일 지문과 기대값을 확인한 뒤 상호 검토 형식을 검사합니다. 정상 결과는 inspect·verify·review 모두 done입니다. 파일 내용이 바뀌면 기존 승인을 거부합니다. 새 계획을 승인해도 기대 해시가 다르면 verify는 blocked, review는 pending입니다. 기대값은 신뢰할 수 있는 원본과 대조한 뒤에만 바꾸세요.

=== 기존 계획 파일 기능과 경계 (run --engine)

1. 사전 검사 — plan은 입력 경로와 용량, 엔진 작업의 Git 상태·명령·실행 파일을 확인합니다. doctor는 별도 설치한 엔진과 연결을 확인합니다.
2. 규칙 — rules에 검토한 지침만 쓰세요. rules_file과 rules_sha256을 지정하면 원문이 바뀔 때 중단합니다. 문서를 자동 해석하지 않습니다.
3. 작업 — inspect는 파일 지문을 기록하고 verify는 기대 해시와 비교합니다. implement·fix·integrate는 별도 Gorchera 엔진에 맡깁니다.
4. 경로 선택 — 활성화한 Codex·Claude 후보 중 조건에 맞는 첫 경로를 사용합니다. 잔여 한도는 실시간으로 조회하지 않습니다.
5. 실행 순서 — needs가 모두 성공해야 다음 작업을 시작합니다. slots는 동시 엔진 작업 수를 1~8개로 제한합니다.
6. 실패 처리 — audit는 작업 JSON 배열에서 오류 유형을 집계합니다. submitting에 멈추면 재요청 전에 엔진 기록부터 확인하세요.
7. 사용량 — 입력 바이트와 지시문 길이를 제한합니다. 보고되지 않은 토큰은 0으로 보지 않습니다.
8. 인계 — handoff는 실행 기록에서 상태별 건수와 해시를 추출합니다. RepoPlane 초안만 만들며 전송하지 않습니다.
9. 상호 검토 — review는 제출한 의견의 근거·반박·답변과 모델명 일치를 검사합니다. 미해결 쟁점은 후속 작업을 막습니다. 모델을 호출하지 않습니다.
10. 모니터링 — dashboard는 Tk로 1초마다 로컬 상태를 읽습니다. MCP의 계획·검토 도구 다섯 개는 작업을 실행하지 않습니다. 별도 작업 제어 도구는 작업을 시작할 수 있습니다.

=== 기존 계획 상태 확인과 MCP 연결

python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

두 명령은 별도 프로세스입니다. 화면에는 Tk가 필요합니다. MCP 호스트에는 작업 폴더를 이 저장소로, 명령을 `python`, 인수를 `["-m","gplus","mcp","examples/plan.json"]`으로 지정합니다. stdio 서버는 입력을 기다립니다. 계획 파일을 수정했다면 다시 시작하세요.

| 도구 | 결과 |
| --- | --- |
| plus_audit | 전달한 작업 배열의 실패 유형과 보고된 토큰 합계 |
| plus_review | 전달한 상호 검토 기록의 형식과 미해결 여부 |
| plus_preflight | 현재 계획 ID, 의존 단계, 동시 작업 상한, 선택 경로 |
| plus_runs | 계획 폴더의 .gplus 실행 기록 전체. 공유 범위별로 폴더를 분리하세요. |
| plus_checkpoint_draft | 현재 계획 실행 후 상태 집계 및 해시. 자동 저장하지 않습니다. |

`python -m gplus audit jobs.json`은 내보낸 작업 배열을 읽습니다. 오류 분류는 메시지 기반 추정입니다. `python -m gplus handoff examples/.gplus/PLAN_ID.json`은 개별 실행 기록을 요약합니다. 기록은 로컬에 보관하고 공개 저장소에 올리지 마세요.

=== 기존 계획용 외부 엔진 연결 (선택 · 실험적)

`python -m gplus doctor ENGINE_PATH`에서 ENGINE_PATH는 별도로 설치한 신뢰할 수 있는 Gorchera 실행 파일 경로입니다. 연결 성공은 모델 인증이나 작업 성공을 보장하지 않습니다.

다음은 형식 예시입니다. 별도 작업 폴더에 plan.json을 두고 그 아래 project에 커밋된 깨끗한 Git 저장소를 준비하세요. 실제 도구와 모델 ID를 확인하고 사용 권한과 비용을 검토한 경우에만 enabled를 true로 바꾸세요.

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

검토 후 `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH`로 실행합니다. 작업별 Git 루트는 겹치면 안 됩니다. needs는 실행 순서만 제어하며 결과를 자동 병합하지 않습니다. effort나 via를 강제할 수 없는 후보는 제외합니다. 역할별 모델은 요청값이며 실제 제공 모델을 증명하지 않습니다.

- 비용·권한: 외부 작업은 코드와 지시문을 제공자에게 보내거나 프로젝트 스크립트를 실행할 수 있습니다. writes는 지시일 뿐 접근 통제가 아닙니다. 신뢰하는 저장소와 도구만 사용하세요.
- 검증: 엔진의 done과 engine_verification_recorded 이벤트 유무를 확인합니다. 개별 테스트 결과나 변경 파일 적합성까지 보증하지는 않습니다. 별도로 검토하세요.
- 복구: --seconds는 관찰 기한(기본 120초)입니다. 종료 후 작업 지속이나 취소를 보장하지 않습니다. 같은 승인으로 재실행하면 running을 조회하며 submitting은 재전송하지 않습니다. 비정상 종료 후 scheduler.lock이 남으면 다른 프로세스와 원래 작업 상태부터 확인하세요.

=== 검증

Windows 빌드: Python 3.11과 PyInstaller 6.22.3에서 저장소 루트 기준으로 실행합니다.

python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
python -m PyInstaller --onefile --windowed --noupx --name GorcheraProviders --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" manager.pyw

python -m unittest discover -s tests -v

0.3.0은 독립 엔진에서 Codex·Claude Code로 각각 실제 텍스트 자문 응답을 확인했습니다. 병렬 검증은 시험용 CLI 두 개로 진행했습니다. 실제 프로젝트의 자동 빌드나 원본 적용은 검증 범위가 아닙니다. 원본 엔진 소스나 실행 파일은 포함하지 않습니다.

v0.6.0: 자동 테스트 66개와 Windows 단독 EXE의 프로필 생성·덮어쓰기 방지, MCP 23/25/27개 도구 구성, 슬롯 변경 및 수동 승인을 확인했습니다. GUI 화면과 실제 계정의 한도 전환은 검증하지 않았습니다.

https://github.com/BC-0217/Gorchera-Plus
