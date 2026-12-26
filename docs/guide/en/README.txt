Gorchera Plus 0.6.0  |  Windows x64  |  English

https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0
GorcheraPlus.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraPlus.exe
GorcheraProviders.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraProviders.exe
SHA256SUMS.txt  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/SHA256SUMS.txt

GorcheraPlus.exe runs on its own. When you launch it directly, it shows the installation menu and explains how to open the optional management interface.
MCP mode runs without a menu. You can use it without installing or keeping GorcheraProviders.exe running.

A local CLI and MCP tool for reviewing work plans before execution and checking verification evidence and unresolved issues afterward.

An independent Python companion for Gorchera (https://github.com/knewstimek/gorchera). Try the local example without API keys or an engine. This is not an upstream fork or distribution.

=== Windows quick setup · v0.6.0

1. Save the EXE in the folder you plan to keep it in. In PowerShell, compare the output of `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` with the published release hash.
2. Double-click the EXE and choose 1 = Codex, 2 = Claude Code, or 3 = Configuration JSON for other clients. Options 1 and 2 require the corresponding CLI on PATH. Administrator privileges, a separate Python installation, and the original Gorchera are optional for this setup.
   In the second menu, Enter = local verification, 1 = Codex, 2 = Claude Code, 3 = Gemini CLI, and 4 = agy. Using an AI worker requires a model ID and agreement to the costs.
3. Fully restart the selected AI client and ask “Call plus_preflight on gorchera-plus with no arguments and show me only the task order.” The default uses sample files. Reading your actual project requires explicit configuration.
4. The client launches the EXE directly from its registered location. Before moving or renaming it, follow the removal procedure below, then register it again.

=== Using the CLI only

For a standard installation, follow the Windows quick setup below. For a fixed model pool, all you need is `install json --worker ...`.
You can also create a managed profile using the main EXE alone. The following example uses a manual handoff without calling an external AI service.

.\GorcheraPlus.exe profile init --worker manual:example --slots 2 --enable
.\GorcheraPlus.exe profile show
.\GorcheraPlus.exe install json --managed

`profile init` preserves existing profiles. If you omit `--enable`, assignments start OFF.
You can change worker settings in the saved `~/.gorchera-plus/providers/providers.json`.
Merge only the `gorchera-plus-managed` entry from the generated JSON into your client configuration, then restart the client.
The scheduler runs inside the MCP server. The management interface shows the status of the server running the managed profile.

=== AI Provider Manager (optional)

To use the management interface, put GorcheraProviders.exe in the same folder as GorcheraPlus.exe and launch it directly.
The top of the window shows separate counts for models in use, running jobs, jobs awaiting assignment, manual handoffs, jobs requiring review, and completed jobs. When disconnected, — indicates that the count is unavailable.
When running from source on Windows, open `ProviderManager.vbs`. This requires Python 3.11+, tkinter, and pythonw.
Your existing MCP configuration and dashboard stay as configured.

1. Under Add model, select the provider, exact model ID, assigned role, priority, and concurrency limit.
   Use default for the web bridge and a distinct label for each manual web app. Connect a trusted adapter JSON file first if needed.
2. Allow assignments defaults to OFF. Apply your changes to the list, then click Save settings.
   You can configure 1–16 models and 1–8 total slots. Automated routes set to ON can receive goals and previously approved summaries.
   Operator-managed profiles support text only. File sharing is unavailable.
3. Click Export MCP settings. In `~/.gorchera-plus/providers/` the manager creates `codex-managed.toml` and
   `mcp.json`. In Codex, merge only the TOML entry. In JSON clients, merge only the corresponding server entry.
   Keep the rest of your configuration intact. After restarting the client, check the gorchera-plus-managed server's
   `plus_scheduler {}` and the management interface. Run only one server per profile.
   To print only JSON from a saved profile using the CLI, use `GorcheraPlus.exe install json --managed`.
4. After you save, the scheduler reloads the enabled status, priority, role, and concurrency limits about once a second and checks them again just before assignment.
   Running jobs continue. The scheduler rotates among models with equal priority, with 1 as the highest priority. It respects each model's concurrency limit, the total slot count,
   and the plan's slot limit. Changing a model ID, provider, or adapter pauses new assignments on the existing managed server.
   Check existing jobs and the queue, then export the settings again and reconnect. History from before the change is stored separately and does not carry over.
5. Only on a managed server can you specify `task_type` in a start tool. `any` (the default) allows all roles.
   `code`, `review`, `research`, and `writing` select only models configured for the specified role or for all roles.
   The scheduler does not infer difficulty or role from natural language. Example arguments for `plus_start_batch`:

{"request_id":"managed-01","goals":[{"goal":"Review the proposal","task_type":"review"},{"goal":"Draft the summary","task_type":"writing"}]}

- `policy_wait` indicates a configuration mismatch or no available candidates for the role. `quota_wait` indicates a usage-limit hold.
  If a CLI is missing, exclude its model and check again. Turning a model OFF or reducing the slot count leaves running jobs in progress.
- Check connection and usage runs a manual check for the selected model. Claude Code uses /usage, agy reads the Gemini Models group's
  usage metadata, and Gemini web checks only the local /health endpoint. Other automated routes check only their executable and configuration.
  Figures reflect what the provider displayed at the time of the check. Assignments follow the active settings and confirmed provider rejections. Unknown values are distinct from 0.
- The management interface reads aggregate snapshots only. Assignment counts include retries, and pending manual handoffs are counted separately from automated slots.
  The status files used by the interface omit goals and responses. The job database stores them, so protect your personal folders.

=== Connecting CLIs and web apps

First, use `install json` to print a new server configuration while keeping your current installation and browser setup.
Replace MODEL_ID in the examples below with an actual model name supported by the corresponding CLI.
Every automated worker registered with `--worker` may receive your goals and previously approved summaries.
Register only accounts and providers you have authorized. Keep sensitive material and credentials out of requests.

# 1. Built-in CLI integrations — Gemini CLI and Antigravity (agy) are separate programs.
.\GorcheraPlus.exe install json --worker gemini:MODEL_ID --worker agy:gemini-4-neon-xhigh

# 2. Gemini web bridge and manual web app examples (separate pool without file sharing)
.\GorcheraPlus.exe install json --worker gemini-web:default --worker manual:chatgpt --worker manual:claude

- Built-in CLIs include `codex`, `claude`, `gemini`, and `agy`. Both single-worker `--provider` and parallel `--worker` are supported.
  The built-in agy route is for Gemini models. Gorchera Plus requests plan mode and JSON responses from both Gemini and agy.
  Use a CLI version that reads stdin and returns proposal JSON in the response field. Check CLI policies, account requirements, and pricing separately.
  Execution mode provides limited OS isolation. If the provider does not report a model ID, the model that generated the response remains unverified.
- `gemini-web:default` connects to the local web bridge `127.0.0.1:8765/gemini` that you set up separately.
  You handle browser launch, sign-in, and model selection. Each web route allows one request at a time, with a serialized body of up to 32 KiB.
  After a failure or cancellation, check whether the web service already processed the request.
- `manual:LABEL` provides a manual workflow for sites without a dedicated integration. Select it explicitly when using it alongside automated workers.
  Manual handoffs do not occupy automated slots. Manual mode adds 2 tools, for a total of 27.
  Web routes and text CLI cannot be combined with `--share`. Responses are limited to 12,000 characters.

--- Using a manual web app

1. Call `gorchera_start_job {"goal":"Question","workers":["manual:chatgpt"]}` and save the returned job ID.
2. Check whether `plus_scheduler {}` shows manual_pending or `awaiting_reply`.
3. Copy only the prompt from `plus_web_request {"job_id":"ID"}` into the web app. Keep the ticket out of the web app.
4. Call `plus_web_reply {"job_id":"ID","ticket":"TICKET","answer":"ANSWER"}`.
   Each ticket is valid for 30 minutes and can be used once, for that job attempt only. Request a new ticket after a server restart or expiration.
5. The response's source and model are unverified. Check it with `gorchera_artifacts`, then approve or reject it separately.

--- Additional programs and web bridges

This example shows a local JSON configuration for you to review. Set the name, absolute path, and arguments to match your program.
Use only fixed arguments if the program does not need the model name passed through.

{
  "other-cli": {"type":"cli","executable":"D:/AI/worker.exe","args":["--model","{model}"],"output":"text"},
  "other-web": {"type":"web","port":8766,"path":"/ask"}
}

.\GorcheraPlus.exe install json --adapters D:\AI\adapters.json --worker other-cli:MODEL_ID --worker other-web:default

- The CLI integration uses only trusted local executables and fixed argument arrays. It sends UTF-8 requests through stdin.
  Supported output formats are plain text `text`, a proposal object `proposal` (summary and changes),
  or `response` or `result` wrapping a proposal JSON string. Other formats require a separate converter.
  On Windows, use a directly executable .exe. Keep command shells, keys, and unreviewed project-provided configurations out of registrations.
  Registration pins the configuration JSON by hash. Register it again after any changes. The hash covers the configuration JSON only.
- The web bridge requires a separate local program that supports the specific site. It uses the fixed address 127.0.0.1 and
  the format POST JSON `{"prompt":"..."}` → HTTP 200 `{"answer":"..."}`. Redirects and public internet URLs are disallowed.
  The operator is responsible for verifying who owns the port, which account is in use, and whether the bridge is secure. Error responses do not trigger automatic retries.
- This version verifies the round-trip protocol with a local mock provider. Automation support, live-account behavior, and usage-limit detection may vary by service.

=== Automatic worker assignment (optional)

The existing single-model configuration retains 23 tools.
The new configuration can send goals, shared files, and approved summaries from earlier chain steps to every registered provider.
Requests can count toward subscription usage, so register only authorized models. The following example prints the configuration JSON.
Replace MODEL_A and MODEL_B with model IDs you can use. Existing registrations are preserved.

python -I launch.py install json --worker codex:MODEL_A:2 --worker claude:MODEL_B:1

- You can specify `--worker PROVIDER:MODEL[:CAPACITY]` multiple times. It is mutually exclusive with `--provider/--model`.
  The plan's `policy.slots` sets the overall limit (default 2), and each model defaults to 1. Running 3 jobs at once in the example above
  requires a slots value of 3 or higher. Models from the same provider share usage-limit holds within the same server history.
- This mode provides 25 tools. Use `plus_scheduler {}` to view running jobs, slot usage by model, and holds.
  `plus_start_batch` validates 1–32 independent goals and queues them as a batch.
  To look up the same request again, use the same request_id and identical arguments.
  Use workers to restrict the candidates for each job. If omitted, all registered models are eligible.

{"request_id":"review-001","goals":[{"goal":"Check edge cases","workers":["codex:MODEL_A"]},{"goal":"Review the requirements"}]}

- For individual jobs and chains, the existing start tools accept an optional `workers` list.
  The scheduler rotates among eligible models and fills open slots as soon as responses arrive. Each subsequent goal in a chain runs only after the previous step is approved.
- If a provider explicitly rejects a request because of a usage limit, the scheduler reassigns only the current step to another eligible candidate under the same job ID, with a maximum of 10 attempts in total.
  Verified files from completed chain steps and the most recent approved summary are retained. Results that an interrupted call never returned are unrecoverable.
  Timeouts, authentication failures, generic 429 responses, and ambiguous output do not trigger automatic retries.
- If all candidates are on hold, the status is `quota_wait`. If a reliable absolute reset time is available (Unix seconds or ISO with a time zone),
  the candidates become eligible again at that time. Eligibility alone confirms neither remaining quota nor job success.
  If the reset time is unknown (null), verify directly with the provider that access has recovered, then stop the server and restart it with the same mcp command,
  adding `--recheck codex` or `--recheck claude` for that restart only.
  For existing interrupted jobs, check whether they ran externally, then explicitly resume them. Use the restart option only once.
- Changes to the model pool, model order, or concurrency use separate history and shared pins. This feature is for native proposal mode,
  where changes are proposed without editing the original repository or running a build. Verify each provider's error messages and usage-limit reset behavior separately.

=== Native jobs without Gorchera

No upstream Gorchera installation needed for the 23 MCP tools. Five planning and review tools plus 18 job and chain controls run inside Plus. This is an independent implementation, not a drop-in implementation of every upstream option. Use the tool schemas from this server. Never silently discard unrecognized parameters.

--- 1. Choose the host and worker separately

- Host is the client to register with. After launching the EXE, choose 1 for Codex, 2 for Claude Code, or 3 for manual JSON configuration.
- Worker is selected at the second prompt. Press Enter for local verification only, or choose 1 for Codex, 2 for Claude Code, 3 for Gemini CLI, or 4 for agy. If you choose an AI worker, enter a model ID you can use and confirm the costs and data transmission. The host and worker can differ.
- Local means plan validation (or syntax and hashes of explicitly shared files), not natural-language task implementation. A local `done` does not mean an AI fulfilled a goal. No API key, Python or AI worker is needed for local checks in the Windows EXE.
- AI requires a separately installed, signed-in provider CLI and permission to send goals. The provider may bill you. Use a trusted host; every authorized client of this server can submit work. Use local mode when reviewing unknown projects. Single-provider mode does not switch providers. A configured pool may retry confirmed quota refusals on other eligible routes. No project files are shared by default.

--- 2. Optional project context and file selection

Example only: replace MODEL_ID with a model available to your account. Choose one registration path, not both the GUI and the command line.

# Codex host, Claude Code worker, no shared project files
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# Claude Code host, Codex worker; pin files from one inspect job
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source

Minimal plan for the second command, saved alongside the approved text files:

{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}

`engine_allowed` only controls legacy plan dispatch. The operator's `--provider` controls native AI use. Inspect every file before opting in. `--share` exposes those UTF-8 files to the host and, in AI mode, the selected provider. Maximum 32 files and 128 KiB of serialized input. Do not share credentials or production logs. Changing the pinned file set or contents requires re-registration. Configurations, CLI permissions and provider authentication are still part of the trust boundary. A temporary working directory is not a full OS sandbox.

--- 3. AI agent playbook with 18 control tools

Use the `gorchera_*` tools from this server, not another installation. Check the start tool description for the active mode. Never submit paid work without authorization. Copy the returned `id`; reuse the same `request_id` only for the identical request. Set `workspace_dir` to `"."` or omit it for single jobs. Do not pass shell commands, arbitrary directories, model overrides or legacy role options.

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

Workflow: independent submissions run in parallel up to `policy.slots` (1–8, default 2 per instance). A chain advances in order. For AI jobs, inspect `review` via artifacts and diff before approving or rejecting. Validate the actual behavior separately. Checks cover JSON shape, allowed file set, Python compilation, JSON parsing and hashes, not arbitrary builds, test suites or correctness. The result is a proposal, not a checkout edit. Chain inputs contain the last accepted files, not a full chat transcript.

Recovery: state lives under `~/.gorchera-plus/runs` in a local SQLite database. Keep it private: goals, events and proposals are plain text. Client, plan path, provider, model and pin select a history. One writer per history; no network shares. Maximum 500 jobs per history, 32 goals per chain and 10 attempts per job. A worker has a 180-second time limit. A server exit may leave an interrupted job. Check the provider before resuming. Cancellation cannot undo upstream charges. Never auto-retry unknown submissions. The dashboard and `plus_runs` cover legacy plan snapshots only; use `gorchera_list_jobs` for native runs.

=== Instructions for AI agents on installation and use

When to use: check a trusted plan before dispatch, summarize failed job records, check whether peer reviews have replies, or prepare a handoff. Do not use for arbitrary file search, running code, invoking reviewers, proving test correctness, or replacing an AI provider. The five plus_* tools below are read-only; native job controls above are not. A successful preflight is not permission to execute.

--- Install only when the user requests it

- Identify the intended client and scope first. Do not change other clients, overwrite an existing entry or change security settings. Use the downloaded, checksum-verified EXE from its permanent directory. Choose one command:
  - Codex: `.\GorcheraPlus.exe install codex`
  - Claude Code: `.\GorcheraPlus.exe install claude`
  - Other stdio clients: `.\GorcheraPlus.exe install json` prints configuration. Merge only the new server entry into the client's supported format. It does not register automatically.
- To connect an existing project, append `--plan "C:\work\trusted\plan.json"` to the selected command. Otherwise the installer creates a demo in `~/.gorchera-plus/demo`. Never label demo hashes or results as project evidence. Inspect the trusted plan, rules and paths before registration. Use a dedicated directory: plus_runs can expose other run records in the same folder.
- Source alternative (Python 3.11+, no pip dependencies): from a permanent checkout run `python -I launch.py install codex`, `python -I launch.py install claude` or `python -I launch.py install json`. Keep both Python and the checkout in place.
- Restart the client, check for 23 tools in the default configuration (25 in a pool, 27 with manual handoff), then call `plus_preflight` with `{}`. For the demo expect `layers: [["inspect","verify"],["review"]]` and `slots: 2`. If tools are unavailable, check `codex mcp get gorchera-plus` or `claude mcp get gorchera-plus` and verify paths. Report whether registration succeeded and whether the tool call succeeded as two separate results.

--- Choose a tool by intent

| User intent | MCP name and arguments | Interpret the result |
| --- | --- | --- |
| “Check dependencies and paths before running.” | `plus_preflight {}` | Plan ID, layers, slots, model routes. No jobs started. |
| “Where did it get stuck?” | `plus_runs {}` | Local snapshots. Empty means no recorded runs. Never replay an uncertain submission. |
| “Tell me why it failed and give me the total token count.” | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | Expect one timeout and 42 reported tokens. A classification is not a confirmed root cause. |
| “Check for objections that received no reply.” | `plus_review` with `{"packet": ...}` where the value is the full review JSON object (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json), not a filename | The example returns 2 reviewers and 2 exchanges. Escalate human_review=true. This checks structure, not truth. |
| “Prepare a handoff summary.” | `plus_checkpoint_draft {}` | Requires a recorded run for the current plan. Returns counts and digest; never publishes them. |

Use only approved, sanitized inputs. Do not request keys or send raw private logs. If no run exists, ask before running a plan. Only the legacy run --engine bridge requires separate Gorchera. MCP registration itself runs no jobs.

Remove or switch plans: Inspect the existing entry first. With approval, run only the applicable command: `codex mcp remove gorchera-plus` or `claude mcp remove --scope user gorchera-plus`. For manual JSON configurations, remove only that entry. The EXE, plans, and run history are preserved. Register again to switch paths. Restart after plan changes.

=== Local verification from source

Use Python 3.11 or later and change to the repository root. The default example runs without external packages, accounts, or models.

python -m gplus plan examples/plan.json

Check the reported paths and task order, then replace PLAN_ID below with the actual 64-character id. Changing the paths or inputs changes the id.

python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json

The example plan (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/plan.json) checks the file fingerprint and expected values for the mock review record (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json), then validates the cross-review format. On success, inspect, verify, and review are all done. Changing the file contents invalidates existing approval. Even with approval for a new plan, a hash mismatch leaves verify blocked and review pending. Change expected values only after checking them against a trusted original.

=== Existing plan file features and limits (run --engine)

1. Preflight — plan checks input paths and sizes, plus Git status, commands, and executables for engine jobs. doctor checks connectivity to the separately installed engine.
2. Rules — Put only reviewed instructions in rules. If you specify rules_file and rules_sha256, execution stops when the source changes. Documents require explicit instructions to be used as rules.
3. Tasks — inspect records file fingerprints and verify compares them with the expected hashes. implement, fix, and integrate are delegated to the separate Gorchera engine.
4. Route selection — The first eligible route among enabled Codex and Claude candidates is used. Remaining quota is not queried in real time.
5. Execution order — All dependencies listed in needs must succeed before the next task starts. slots limits concurrent engine jobs to 1–8.
6. Failure handling — audit groups errors by type in a JSON array of jobs. If a job stays in submitting, check the engine records before sending another request.
7. Usage — Input bytes and instruction length are limited. Unreported token counts remain unknown rather than being counted as 0.
8. Handoff — handoff extracts counts by status and hashes from run history. It creates a RepoPlane draft for review without sending it.
9. Cross-review — review checks submitted comments for evidence, objections, replies, and matching model names. Unresolved issues block subsequent tasks. The check runs locally without calling a model.
10. Monitoring — dashboard uses Tk to read local status every second. The five MCP planning and review tools only inspect or validate data. Separate job control tools can start jobs.

=== Checking existing plan status and connecting MCP

python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

The two commands run in separate processes. The interface requires Tk. In the MCP host, set the working directory to this repository, the command to `python`, and the arguments to `["-m","gplus","mcp","examples/plan.json"]`. The stdio server waits for input. Restart it after editing the plan file.

| Tool | Result |
| --- | --- |
| plus_audit | Failure types and total reported tokens for the supplied job array |
| plus_review | Format of the supplied cross-review record and whether it contains unresolved issues |
| plus_preflight | Current plan ID, dependency layers, concurrency limit, and selected routes |
| plus_runs | All .gplus run history in the plan folder. Use separate folders for different sharing scopes. |
| plus_checkpoint_draft | Status totals and hashes after running the current plan. Save the result manually if needed. |

`python -m gplus audit jobs.json` reads the exported job array. Error classifications are inferred from error messages. `python -m gplus handoff examples/.gplus/PLAN_ID.json` summarizes individual run records. Keep records local and out of public repositories.

=== Connecting an external engine for existing plans (optional and experimental)

In `python -m gplus doctor ENGINE_PATH`, ENGINE_PATH is the path to a trusted Gorchera executable installed separately. A successful connection checks engine connectivity only. Model authentication and job execution are separate checks.

The following is a format example. Put plan.json in a separate working folder and prepare a clean Git repository with committed changes in its project subfolder. Set enabled to true only after verifying the actual tool and model ID and reviewing permissions and costs.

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

After reviewing the plan, run it with `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH`. Git roots for individual jobs must not overlap. needs controls execution order only. Merge results separately. Exclude any candidate that cannot enforce effort or via. Role-specific model settings express which model to request. The actual model used requires separate verification.

- Costs and permissions — External jobs can send code and instructions to providers or run project scripts. writes provides guidance only. Use trusted repositories and tools.
- Verification — Check for the engine's done status and the engine_verification_recorded event. Review individual test results and the suitability of changed files separately.
- Recovery — --seconds sets the observation window (120 seconds by default). Once that window ends, check whether the job continued or was canceled. Rerunning with the same approval checks jobs in running and leaves jobs in submitting untouched. If scheduler.lock remains after an abnormal exit, first check for other processes and verify the original job's state.

=== Verification

Windows builds use Python 3.11 and PyInstaller 6.22.3. Run the build from the repository root.

python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
python -m PyInstaller --onefile --windowed --noupx --name GorcheraProviders --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" manager.pyw

python -m unittest discover -s tests -v

In 0.3.0, the standalone engine was verified to receive real text advisory responses from both Codex and Claude Code. Parallel execution was tested with two test CLIs. Verification excluded automatic builds of real projects and applying changes to original repositories. The original engine's source and executable are distributed separately.

For v0.6.0, verification covered 66 automated tests, profile creation and overwrite protection in the standalone Windows EXE, MCP configurations with 23/25/27 tools, slot changes, and manual approval. The GUI and usage-limit transitions on live accounts remain unverified.

https://github.com/BC-0217/Gorchera-Plus
