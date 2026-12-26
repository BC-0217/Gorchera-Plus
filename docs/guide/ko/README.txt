Gorchera Plus 0.6.0 | 한국어 안내서
GorcheraPlus.exe만 있으면 됩니다. GorcheraProviders.exe는 선택형 관리 화면입니다.
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64: EXE를 고정 폴더에 저장하고 실행하세요. 1은 Codex, 2는 Claude Code, 3은 수동 설정 JSON입니다. 해당 CLI를 설치한 뒤 등록하고 클라이언트를 재시작하세요. 기본값은 예제입니다. 아래 Python 명령은 소스 사용 시에만 필요합니다.
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

원본 Gorchera 없이 MCP 도구 23개를 씁니다. 두 번째 화면에서 Enter는 로컬 검증, 1은 Codex, 2는 Claude Code입니다. AI 작업자는 로그인과 비용 동의가 필요합니다. 기본값은 파일 전송 없음입니다. --share는 지정한 inspect 입력을 전달합니다. 병렬 작업과 순차 체인을 지원합니다. review에서 결과와 차이를 검토하세요. 승인은 다음 단계에만 반영되며 원본을 바꾸지 않습니다. interrupted는 제공자 기록 확인 후에만 재개하세요. 아래 별도 엔진 설명은 기존 run --engine 경로에만 해당합니다.

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

Python 3.11 이상. 저장소 루트에서 아래 명령을 실행하세요. 예제는 외부 모델을 호출하지 않습니다. plan 결과를 검토하고 PLAN_ID를 출력된 id로 바꾸세요.

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. 사전 검사: plan은 입력 경로와 용량, 엔진 작업의 Git 상태·명령·실행 파일을 확인합니다. doctor는 별도 설치한 엔진과 연결을 확인합니다.

2. 규칙: rules에 검토한 지침만 쓰세요. rules_file과 rules_sha256을 지정하면 원문이 바뀔 때 중단합니다. 문서를 자동 해석하지 않습니다.

3. 작업: inspect는 파일 지문을 기록하고 verify는 기대 해시와 비교합니다. implement·fix·integrate는 별도 Gorchera 엔진에 맡깁니다.

4. 경로 선택: 활성화한 Codex·Claude 후보 중 조건에 맞는 첫 경로를 사용합니다. 잔여 한도는 실시간으로 조회하지 않습니다.

5. 실행 순서: needs가 모두 성공해야 다음 작업을 시작합니다. slots는 동시 엔진 작업 수를 1~8개로 제한합니다.

6. 실패 처리: audit는 작업 JSON 배열에서 오류 유형을 집계합니다. submitting에 멈추면 재요청 전에 엔진 기록부터 확인하세요.

7. 사용량: 입력 바이트와 지시문 길이를 제한합니다. 보고되지 않은 토큰은 0으로 보지 않습니다.

8. 인계: handoff는 실행 기록에서 상태별 건수와 해시를 추출합니다. RepoPlane 초안만 만들며 전송하지 않습니다.

9. 상호 검토: review는 제출한 의견의 근거·반박·답변과 모델명 일치를 검사합니다. 미해결 쟁점은 후속 작업을 막습니다. 모델을 호출하지 않습니다.

10. 모니터링: dashboard는 Tk로 1초마다 로컬 상태를 읽습니다. MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

실제 엔진 작업은 비용이 발생할 수 있습니다. 쓰기 목록은 격리 장치가 아닙니다. 신뢰하는 저장소만 사용하세요. 실제 엔진 연결과 모의 작업을 시험했으며 유료 모델 실행은 시험하지 않았습니다.

https://github.com/BC-0217/Gorchera-Plus
