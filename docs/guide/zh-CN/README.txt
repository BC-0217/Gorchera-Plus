Gorchera Plus 0.6.0  |  Windows x64  |  简体中文

https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0
GorcheraPlus.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraPlus.exe
GorcheraProviders.exe  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/GorcheraProviders.exe
SHA256SUMS.txt  https://github.com/BC-0217/Gorchera-Plus/releases/download/v0.6.0/SHA256SUMS.txt

仅需 GorcheraPlus.exe 即可运行。 直接运行时会显示安装菜单和可选管理界面的使用说明。
MCP 模式下不会显示菜单。GorcheraProviders.exe 无需安装，也无需保持运行。

这是一款本地 CLI 和 MCP 工具，可在执行前审查任务计划，在执行后查看验证依据和未解决的问题。

适用于 Gorchera (https://github.com/knewstimek/gorchera) 的独立 Python 配套工具。无需 API 密钥或引擎即可试用本地示例。本工具并非上游项目的分支或发行版。

=== Windows 快速安装 · v0.6.0

1. 将 EXE 保存在今后会持续使用的文件夹中。在 PowerShell 中将 `Get-FileHash .\GorcheraPlus.exe -Algorithm SHA256` 的输出与发布时提供的哈希值进行比对。
2. 双击后，从 1 = Codex、2 = Claude Code、3 = 其他客户端的配置 JSON 中选择。选项 1 和 2 要求对应的 CLI 位于 PATH 中。无需管理员权限，也无需另行安装 Python 或原版 Gorchera。
   第二个菜单中，Enter = 本地验证，1 = Codex，2 = Claude Code，3 = Gemini CLI，4 = agy。使用 AI 需提供模型 ID 并同意可能产生的费用。
3. 完全重启所选的 AI 客户端，然后输入 “以空参数调用 gorchera-plus 的 plus_preflight，只显示任务执行顺序”。默认使用示例文件，不会自动读取实际项目。
4. EXE 会从注册的位置直接运行。移动或重命名时，请先按下文的移除步骤操作，再重新注册。

=== 仅使用 CLI

基本安装请参照下文的 Windows 快速安装。使用固定模型池时，只需 `install json --worker ...`。
仅用主 EXE 即可创建管理配置。以下示例采用手动交接方式，无需调用外部 AI。

.\GorcheraPlus.exe profile init --worker manual:example --slots 2 --enable
.\GorcheraPlus.exe profile show
.\GorcheraPlus.exe install json --managed

`profile init` 不会覆盖现有配置。省略 `--enable` 时，初始分派状态为 OFF。
可在已保存的 `~/.gorchera-plus/providers/providers.json` 中修改工作端设置。
仅将输出 JSON 中的 `gorchera-plus-managed` 条目合并到客户端配置，然后重启客户端。
调度器在 MCP 服务器内运行。 管理界面显示的是使用管理配置的服务器状态。

=== AI 提供方管理器（可选）

如需使用管理界面，请将 GorcheraProviders.exe 放在与 GorcheraPlus.exe 相同的文件夹中，然后直接运行。
顶部会分别显示所用模型、运行中、等待分派、手动交接、需要审核和已完成。未连接时，— 不代表 0。
从源码运行时，请在 Windows 中打开 `ProviderManager.vbs`（需要 Python 3.11+、tkinter 和 pythonw）。
现有 MCP 配置和仪表板不会自动更改。

1. 在添加模型中选择提供方、准确的模型 ID、负责的任务类型、优先级和并发数。
   网页桥接使用 default，手动 Web 应用使用便于区分的标签。如有需要，请先关联可信的适配器 JSON。
2. 允许分派默认为 OFF。将更改应用到列表后，点击保存设置。
   支持 1～16 个模型，总计 1～8 个并发槽位。设为 ON 的自动路由可以接收任务目标和此前已批准的摘要。
   管理员使用的管理配置仅支持文本，不支持文件共享。
3. 点击导出 MCP 配置后，会在 `~/.gorchera-plus/providers/` 中生成 `codex-managed.toml` 和
   `mcp.json`。在 Codex 中仅合并 TOML 条目，在使用 JSON 的客户端中仅合并对应的服务器条目。
   请勿覆盖整份配置。重启客户端后，请检查 gorchera-plus-managed 服务器的
   `plus_scheduler {}` 和管理界面。同一配置只运行一个服务器实例。
   若要通过 CLI 仅输出已保存配置的 JSON，请使用 `GorcheraPlus.exe install json --managed`。
4. 设置保存后，服务器约每 1 秒重新读取一次启用状态、优先级、负责的任务类型和并发数，并在分派前再次检查。
   运行中的任务会继续执行。同一优先级的模型轮流分派，1 为最高优先级。调度器同时遵守各模型的并发数、总槽位数
   和计划的槽位上限。更改模型 ID、提供方或适配器后，现有管理服务器会暂停分派新任务。
   检查现有任务和队列，然后重新导出配置并连接。更改前的记录单独保留，不会迁移。
5. 只有管理服务器的任务启动工具支持指定 `task_type`。`any`（默认）不限制任务类型。
   `code`、`review`、`research`、`writing` 只会选择允许处理对应类型或所有类型任务的模型。
   系统不会根据自然语言推断难度或任务类型。例如，`plus_start_batch` 的参数如下：

{"request_id":"managed-01","goals":[{"goal":"Review the proposal","task_type":"review"},{"goal":"Draft the summary","task_type":"writing"}]}

- `policy_wait` 表示配置不一致或没有可处理该任务的候选模型，`quota_wait` 表示因用量限额而暂缓。
  缺少 CLI 时，请排除对应模型后重新检查。将模型设为 OFF 或减少槽位，都不会取消正在运行的任务。
- 检查连接和用量可手动查询选中的模型。Claude Code 查询 /usage，agy 查询 Gemini Models 组的
  usage 元数据，Gemini 网页端仅检查本地 /health。其他自动路由只检查可执行文件和配置。
  数字是查询时的显示值。实际分派依据当前生效的设置和已确认的拒绝响应。未经确认的用量不等于 0。
- 管理界面仅读取汇总快照。分派次数包含重试，手动交接的占用情况与自动槽位分开统计。
  界面使用的状态文件不包含任务目标和答复，但现有任务数据库仍会保存这些内容，请妥善保护个人文件夹。

=== 连接 CLI 和 Web 应用

保留现有安装和浏览器设置，先用 `install json` 输出新服务器的配置。
将下例中的 MODEL_ID 替换为相应 CLI 支持的实际模型名称。
通过 `--worker` 注册的所有自动处理目标都可能收到任务目标和此前已批准的摘要。
仅注册获准使用的账户和提供方。请勿发送敏感资料或身份验证信息。

# 1. 内置 CLI 支持——Gemini CLI 和 Antigravity（agy）是两个独立程序。
.\GorcheraPlus.exe install json --worker gemini:MODEL_ID --worker agy:gemini-4-neon-xhigh

# 2. Gemini 网页桥接和手动 Web 应用示例（使用不共享文件的独立模型池）
.\GorcheraPlus.exe install json --worker gemini-web:default --worker manual:chatgpt --worker manual:claude

- 内置 CLI 支持 `codex`、`claude`、`gemini`、`agy`。支持单个 `--provider` 和并行 `--worker`。
  内置的 agy 路由用于 Gemini 模型。Plus 会要求 Gemini 和 agy 使用 plan 模式并返回 JSON 响应。
  所用 CLI 版本必须能读取 stdin，并在 response 字段中返回提案 JSON。请另行确认 CLI 的使用政策、账户和费用。
  运行模式不提供完整的操作系统隔离。若未报告模型 ID，则无法确认实际作答的模型。
- `gemini-web:default`：连接到用户另行准备的本地网页桥接 `127.0.0.1:8765/gemini`。
  请自行启动浏览器、登录并指定模型。每条网页路由同时只能处理 1 个请求，序列化后的请求正文上限为 32 KiB。
  请求失败或取消时，网页端可能已经执行了任务，请核实实际处理情况。
- `manual:LABEL`：适用于没有专用集成的网站的手动方式。与自动工作端混用时，必须显式指定。
  手动交接不占用自动槽位。仅在手动模式下额外提供 2 个工具（共 27 个）。
  网页路由和 text CLI 无法与 `--share` 搭配使用。答复不得超过 12,000 个字符。

--- 手动 Web 应用使用步骤

1. 调用 `gorchera_start_job {"goal":"Question","workers":["manual:chatgpt"]}` 后获取任务 ID。
2. 检查 `plus_scheduler {}` 中的 manual_pending 或 `awaiting_reply` 状态。
3. 从 `plus_web_request {"job_id":"ID"}` 中仅复制 prompt 并提交给 Web 应用。请勿将 ticket 发送给 Web 应用。
4. 调用 `plus_web_reply {"job_id":"ID","ticket":"TICKET","answer":"ANSWER"}`。
   票据在 30 分钟内有效，仅限本次任务尝试使用一次。服务器重启或票据过期后，请重新查询。
5. 答复的来源和模型未经自动验证。使用 `gorchera_artifacts` 检查后，再单独批准或拒绝。

--- 附加程序和网页桥接

以下是需要自行审查的本地 JSON 配置示例。请根据实际程序调整名称、绝对路径和参数。
如果无需传递原始模型名称，只使用固定参数即可。

{
  "other-cli": {"type":"cli","executable":"D:/AI/worker.exe","args":["--model","{model}"],"output":"text"},
  "other-web": {"type":"web","port":8766,"path":"/ask"}
}

.\GorcheraPlus.exe install json --adapters D:\AI\adapters.json --worker other-cli:MODEL_ID --worker other-web:default

- CLI 仅使用受信任的本地可执行文件和固定参数数组，通过 stdin 传递 UTF-8 请求。
  支持的输出格式包括纯文本 `text`、提案对象 `proposal`（summary、changes），
  以及封装提案 JSON 字符串的 `response` 或 `result`。其他格式需要单独的转换器。
  Windows 需要可直接运行的 .exe。请勿注册命令行 shell、密钥或项目提供的未经审查的配置。
  注册时会通过哈希固定配置 JSON，修改后需重新注册。该机制不验证可执行文件本身或桥接服务器的身份。
- 网页桥接需要确实支持目标网站的独立本地程序。地址固定为 127.0.0.1，
  协议为 POST JSON `{"prompt":"..."}` → HTTP 200 `{"answer":"..."}`。不允许重定向或普通互联网 URL。
  请由管理员核实端口归属、账户和桥接程序的安全性。收到错误响应后，系统不会擅自重发请求。
- 此版本已使用本地模拟提供方验证请求和响应格式。各项服务的自动化、真实账户的运行情况及限额识别均不作保证。

=== 自动分派工作端（可选）

现有单模型配置仍提供 23 个工具。
新配置可能会向所有已注册的提供方发送任务目标、共享文件和链中前序步骤已批准的摘要。
这可能消耗订阅额度，请仅注册获准使用的模型。以下是输出配置 JSON 的示例。
将 MODEL_A、MODEL_B 替换为实际可用的模型 ID。操作不会覆盖现有注册条目。

python -I launch.py install json --worker codex:MODEL_A:2 --worker claude:MODEL_B:1

- `--worker PROVIDER:MODEL[:CAPACITY]` 可重复指定，且不能与 `--provider/--model` 同时使用。
  总并发上限由计划中的 `policy.slots` 决定（默认为 2），各模型的并发上限默认为 1。在上例中，要同时运行 3 个任务，
  需将 slots 设为至少 3。同一提供方的模型共享因用量限额而暂缓的状态（限同一服务器的记录）。
- 此模式提供 25 个工具。用 `plus_scheduler {}` 查看运行中的任务、各模型的槽位占用和暂缓状态。
  `plus_start_batch` 会验证 1～32 个独立目标，然后一次性将其加入队列。
  重新查询同一请求时，请使用相同的 request_id 和参数。
  每项任务均可通过 workers 限制候选模型。省略时，所有已注册的模型均为候选。

{"request_id":"review-001","goals":[{"goal":"Check edge cases","workers":["codex:MODEL_A"]},{"goal":"Review the requirements"}]}

- 现有的启动工具可为单个任务和任务链接收可选的 `workers` 列表。
  系统轮流向可用模型分派任务，并在收到响应后立即填补空闲槽位。任务链中的后续目标仅在前一步获批后执行。
- 识别到明确的用量限额拒绝后，系统会沿用同一任务 ID，仅将当前步骤重新分派给其他符合条件的候选模型（总计最多尝试 10 次）。
  任务链中已完成步骤的验证通过文件及最近获批的摘要会保留，但无法恢复中断调用中尚未返回的结果。
  遇到超时、身份验证失败、普通 429 错误或输出含义不明确时，系统不会自动重发。
- 若所有候选模型均处于暂缓状态，则为 `quota_wait`。如有可信的绝对重置时间（Unix 秒数或带时区的 ISO 时间），
  模型会在该时间重新进入候选列表。此机制不查询剩余额度，也不保证任务成功。
  如果重置时间未知（null），请直接向提供方确认已恢复可用，然后关闭服务器，在同一条 mcp 命令中
  仅此次添加 `--recheck codex` 或 `--recheck claude`，然后重启。
  对于现有的 interrupted 任务，请先确认外部是否已执行，再显式调用 resume。请勿将此选项永久写入注册配置。
- 更改模型池、模型顺序或并发数后，将使用独立的历史记录和共享文件锁定配置。此功能适用于原生提案模式，
  不会自动编辑源代码仓库或执行实际构建。请另行确认各提供方的实际错误消息和限额重置规则。

=== 独立任务引擎（无需 Gorchera 即可运行原生任务）

23 个 MCP 工具无需安装上游 Gorchera。 5 个计划和审核工具以及 18 个任务和任务链控制工具均在 Plus 内运行。这是独立实现，无法直接兼容上游的所有选项。请使用此服务器提供的工具架构定义。遇到无法识别的参数时，切勿直接忽略而不作提示。

--- 1. 分别选择宿主和工作端

- 宿主是要注册到的客户端。运行 EXE 后，可选择 1 Codex、2 Claude Code 或 3 手动配置 JSON。
- 工作端在第二个提示中选择。按 Enter 仅执行本地验证，1 为 Codex，2 为 Claude Code，3 为 Gemini CLI，4 为 agy。选择 AI 后，请输入实际可用的模型 ID，并确认费用和数据传输。宿主和工作端可以不同。
- 本地模式仅验证计划，或检查明确共享的文件的语法和哈希，不会执行自然语言描述的任务。本地 `done` 不表示 AI 已完成目标。使用 Windows EXE 执行本地检查无需 API 密钥、Python 或 AI 工作端。
- AI 模式需要另行安装并登录提供方的 CLI，同时获得发送任务目标的授权。提供方可能收费。请使用可信宿主，此服务器的所有授权客户端均可提交任务。审核未知项目时，请使用本地模式。单提供方模式不会切换提供方。若已配置模型池，确认因限额被拒后，可通过其他符合条件的路由重试。默认不共享项目文件。

--- 2. 可选的项目上下文（指定项目文件）

仅供示例使用，请将 MODEL_ID 替换为您的账户可用的模型。请在图形界面和命令行中只选一种注册方式。

# 宿主为 Codex，工作端为 Claude Code，不共享项目文件
.\GorcheraPlus.exe install codex --provider claude --model MODEL_ID

# 宿主为 Claude Code，工作端为 Codex，锁定一次 inspect 任务的文件
.\GorcheraPlus.exe install claude --provider codex --model MODEL_ID --plan "C:\work\plan.json" --share source

用于第二条命令的最简计划，与已批准的文本文件保存在同一位置：

{"policy":{"slots":2,"engine_allowed":false},"jobs":[{"id":"source","mode":"inspect","inputs":["main.py","config.example.json"]}]}

`engine_allowed` 仅控制旧版计划的分派。操作人员使用 `--provider` 控制原生任务中的 AI 调用。启用前请检查每个文件。`--share` 会将这些 UTF-8 文件提供给宿主，并在 AI 模式下提供给选中的提供方。最多 32 个文件，序列化后的输入上限为 128 KiB。请勿共享凭据或生产环境日志。更改锁定的文件集合或文件内容后，需重新注册。配置、CLI 权限和提供方身份验证仍在信任边界内。临时工作目录不提供完整的操作系统沙箱隔离。

--- 3. AI 代理操作指南（18 个控制工具）

请使用此服务器提供的 `gorchera_*` 工具，避免混用其他安装实例的工具。查看启动工具的说明以确认当前模式。未经授权，切勿提交付费任务。复制返回的 `id`，仅对完全相同的请求重复使用同一个 `request_id`。提交单个任务时，将 `workspace_dir` 设为 `"."`，或省略该参数。请勿传入 shell 命令、任意目录、模型覆盖参数或旧版角色选项。

| 操作目的 | 工具和参数示例 |
|---|---|
| 启动独立任务 | `gorchera_start_job {"goal":"Review error handling. Return a summary.","request_id":"review-001"}` |
| 查找以前提交的任务 | `gorchera_list_jobs {}` |
| 轮询状态，最多等待 30 秒 | `gorchera_status {"job_id":"ID","wait":true,"wait_timeout":5,"compact":false}` |
| 查看尝试记录 | `gorchera_events {"job_id":"ID","last_n":20}` |
| 查看摘要、提案文件和哈希 | `gorchera_artifacts {"job_id":"ID"}` |
| 比较指定文件，或省略 pathspec 以比较所有文件 | `gorchera_diff {"job_id":"ID","pathspec":"main.py"}` |
| 批准提案供下一步使用，不写入源代码 | `gorchera_approve {"job_id":"ID"}` |
| 拒绝提案 | `gorchera_reject {"job_id":"ID","reason":"Missed an edge case"}` |
| 在下次尝试前补充指导，运行期间无法添加 | `gorchera_steer {"job_id":"ID","message":"Consider empty input"}` |
| 确认费用后重新提交失败或被拒绝的任务 | `gorchera_retry {"job_id":"ID"}` |
| 核实外部执行状态后才能重新提交中断的任务 | `gorchera_resume {"job_id":"ID"}` |
| 停止等待中或运行中的任务 | `gorchera_cancel {"job_id":"ID","reason":"No longer needed"}` |
| 按顺序生成提案，仅将已批准的文件传递给后续步骤 | `gorchera_start_chain {"workspace_dir":".","goals":[{"goal":"Propose a fix"},{"goal":"Check the proposed fix"}],"request_id":"chain-001"}` |
| 查看任务链和当前任务 | `gorchera_chain_status {"chain_id":"ID"}` |
| 在步骤之间暂停，CLI 调用期间继续执行 | `gorchera_pause_chain {"chain_id":"ID"}` |
| 继续已暂停的任务链 | `gorchera_resume_chain {"chain_id":"ID"}` |
| 跳过当前未在运行的步骤 | `gorchera_skip_chain_goal {"chain_id":"ID"}` |
| 取消未完成的步骤 | `gorchera_cancel_chain {"chain_id":"ID"}` |

工作流程：独立提交的任务并行运行，上限由 `policy.slots` 决定（每个实例 1～8，默认为 2）。任务链按顺序推进。对于 AI 任务，请先通过产物和差异查看 `review`，再批准或拒绝。实际行为需另行验证。检查覆盖 JSON 结构、允许的文件集合、Python 编译、JSON 解析和哈希，不覆盖任意构建、测试套件或结果正确性。结果以提案形式返回，不会修改检出的工作副本。任务链的输入包含最近一次获批的文件，不包含完整的聊天记录。

恢复：状态保存在 `~/.gorchera-plus/runs` 下的本地 SQLite 数据库中。请妥善保管，任务目标、事件和提案均以明文存储。历史记录由客户端、计划路径、提供方、模型和固定配置共同决定。每份历史记录只允许一个实例写入，且不能放在网络共享目录中。每份历史记录最多 500 个任务，每条任务链最多 32 个目标，每个任务最多尝试 10 次。工作端的时间上限为 180 秒。服务器退出可能导致任务中断。恢复前请向提供方核实。取消无法撤销上游已产生的费用。提交状态不明时，切勿自动重试。仪表板和 `plus_runs` 仅覆盖旧版计划的快照，查看原生任务运行情况请使用 `gorchera_list_jobs`。

=== AI 代理的安装和使用约定

适用场景：分派前检查可信计划、汇总失败的任务记录、检查同行评审是否收到回复，或准备交接。请勿用于任意搜索文件、运行代码、调用评审者、证明测试正确性或替代 AI 提供方。下文的 5 个 plus_* 工具为只读，上文的原生任务控制工具可更改任务状态。预检通过不代表已获得执行授权。

--- 仅在用户提出要求时安装

- 先明确目标客户端和安装范围。请勿更改其他客户端、覆盖现有条目或修改安全设置。请使用已下载、已验证校验和且存放在固定目录中的 EXE。只选一条命令：
  - Codex：`.\GorcheraPlus.exe install codex`
  - Claude Code：`.\GorcheraPlus.exe install claude`
  - 其他 stdio 客户端：`.\GorcheraPlus.exe install json` 会输出配置。请按客户端支持的格式仅合并新服务器条目。此操作不会自动注册。
- 如需连接现有项目，请在所选命令后附加 `--plan "C:\work\trusted\plan.json"`。否则安装程序会在 `~/.gorchera-plus/demo` 中创建演示。切勿将演示的哈希或结果标为项目依据。注册前请检查可信的计划、规则和路径。请使用专用目录，因为 plus_runs 可能显示同一文件夹中的其他运行记录。
- 从源码运行（Python 3.11+，无需 pip 依赖）：在固定的源码检出目录中运行 `python -I launch.py install codex`、`python -I launch.py install claude` 或 `python -I launch.py install json`。请保留 Python 安装和源码检出目录的位置。
- 重启客户端，确认工具数量与配置相符（默认 23 个、模型池 25 个、含手动交接时 27 个），然后使用 `{}` 调用 `plus_preflight`。演示应返回 `layers: [["inspect","verify"],["review"]]` 和 `slots: 2`。若工具不可用，请检查 `codex mcp get gorchera-plus` 或 `claude mcp get gorchera-plus`，并核实路径。请分别报告注册状态和工具调用是否成功。

--- 按操作目的选择工具

| 用户意图 | MCP 工具名称和参数 | 结果解读 |
| --- | --- | --- |
| “执行前检查依赖关系和路径” | `plus_preflight {}` | 返回计划 ID、依赖层级、槽位和模型路由。不会启动任务。 |
| “任务卡在哪里了？” | `plus_runs {}` | 返回本地快照。结果为空表示没有运行记录。切勿重放提交状态不明的请求。 |
| “告诉我失败原因和 token 总数” | `plus_audit {"jobs":[{"status":"failed","failure_reason":"timeout","token_usage":{"total_tokens":42}}]}` | 预期有 1 次超时，报告的 token 总数为 42。错误分类仅供判断，根因仍需核实。 |
| “检查是否有反驳未收到回复” | `plus_review`，带上 `{"packet": ...}`，其值须为完整的评审 JSON 对象 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json)，请勿传入文件名 | 示例返回 2 位评审者和 2 组交互。若 human_review=true，请转交人工审核。此检查仅验证结构。 |
| “准备交接摘要” | `plus_checkpoint_draft {}` | 当前计划必须已有运行记录。返回各状态的数量和摘要哈希，不会发布结果。 |

仅使用已获批准并清理过敏感信息的输入。请勿索要密钥或发送未经处理的私有日志。若没有运行记录，请先征询用户再运行计划。只有旧版的 run --engine 桥接需要另行安装 Gorchera。MCP 注册本身不会运行任务。

移除或切换计划：先检查现有条目。获得批准后，仅运行相应的命令 `codex mcp remove gorchera-plus` 或 `claude mcp remove --scope user gorchera-plus`。对于手动配置的 JSON，仅移除对应条目。此操作会保留 EXE、计划和运行历史。切换路径时请重新注册，更改计划后请重启。

=== 从源码执行本地验证

使用 Python 3.11 或更高版本，并切换到仓库根目录。默认示例无需外部软件包、账户或模型。

python -m gplus plan examples/plan.json

检查输出的路径和任务执行顺序，并将下文的 PLAN_ID 替换为实际的 64 位字符 id。路径或输入发生变化时，id 也会变化。

python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json

示例计划 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/plan.json) 会先核对模拟评审记录 (https://github.com/BC-0217/Gorchera-Plus/blob/v0.6.0/examples/review.json)的文件指纹和预期值，然后检查相互评审的格式。正常情况下，inspect、verify 和 review 均为 done。文件内容改变后，之前的批准将失效。即使批准了新计划，只要预期哈希不匹配，verify 仍为 blocked，review 仍为 pending。只有与可信原件核对后，才能修改预期值。

=== 旧版计划文件的功能和适用范围（run --engine）

1. 预检——plan 检查输入路径和大小，以及引擎任务的 Git 状态、命令和可执行文件。doctor 检查与单独安装的引擎能否建立连接。
2. 规则——请仅在 rules 中写入已审查的指引。指定 rules_file 和 rules_sha256 后，原文发生变化时会中止。系统不会自动解读文档。
3. 任务——inspect 记录文件指纹，verify 将其与预期哈希比对。implement、fix 和 integrate 由独立的 Gorchera 引擎处理。
4. 路由选择——从已启用的 Codex 和 Claude 候选路由中选择第一个符合条件的路由。系统不会实时查询剩余额度。
5. 执行顺序——needs 中列出的前置任务全部成功后，才会启动下一项任务。slots 将引擎任务的并发数限制在 1～8 个。
6. 失败处理——audit 汇总任务 JSON 数组中的错误类型。如果状态一直停留在 submitting，请在重新请求前先核查引擎记录。
7. 用量——限制输入字节数和指令长度。未报告的 token 数不会按 0 计算。
8. 交接——handoff 从运行记录中提取各状态的数量和哈希。它只生成 RepoPlane 草稿，不会发送。
9. 相互评审——review 检查已提交意见的依据、反驳、回复和模型名称是否一致。未解决的问题会阻止后续任务。该工具不会调用模型。
10. 监控——dashboard 使用 Tk 每 1 秒读取一次本地状态。MCP 的 5 个计划和审核工具不会执行任务。独立的任务控制工具可以启动任务。

=== 查看旧版计划状态并连接 MCP

python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

两条命令在不同进程中运行。图形界面需要 Tk。请在 MCP 宿主中将工作目录设为当前仓库，命令设为 `python`，参数设为 `["-m","gplus","mcp","examples/plan.json"]`。stdio 服务器会等待输入。修改计划文件后，请重启服务器。

| 工具 | 结果 |
| --- | --- |
| plus_audit | 传入任务数组中的失败类型和已报告的 token 总数 |
| plus_review | 传入的相互评审记录的格式，以及是否存在未解决的问题 |
| plus_preflight | 当前计划 ID、依赖步骤、并发任务上限和选中的路由 |
| plus_runs | 计划目录中的全部 .gplus 运行记录。请按共享范围分别存放在不同目录中。 |
| plus_checkpoint_draft | 当前计划运行后的状态汇总和哈希。不会自动保存。 |

`python -m gplus audit jobs.json` 读取导出的任务数组。错误分类根据消息推断。`python -m gplus handoff examples/.gplus/PLAN_ID.json` 汇总单次运行记录。请将记录保存在本地，切勿上传到公共仓库。

=== 为旧版计划连接外部引擎（可选，实验性）

`python -m gplus doctor ENGINE_PATH` 中的 ENGINE_PATH 是另行安装的可信 Gorchera 可执行文件的路径。连接成功不保证模型身份验证通过或任务成功。

以下是格式示例。请将 plan.json 放在独立的工作目录中，并在其 project 子目录中准备一个工作区干净、所需改动均已提交的 Git 仓库。只有在核实实际的工具和模型 ID，并审查使用权限和费用后，才能将 enabled 改为 true。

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

审查后，用 `python -m gplus run PATH_TO_PLAN --approve PLAN_ID --engine ENGINE_PATH` 运行。各任务的 Git 根目录不得重叠。needs 仅控制执行顺序，不会自动合并结果。无法强制应用 effort 或 via 的候选路由会被排除。为各角色指定的模型是请求值，无法证明提供方实际使用了该模型。

- 费用和权限：外部任务可能会向提供方发送代码和指令，或执行项目脚本。writes 只提供指引，无法限制访问。请仅使用可信的仓库和工具。
- 验证：检查引擎是否报告 done，以及是否存在 engine_verification_recorded 事件。各项测试的结果和修改文件是否符合要求，仍需单独审查。
- 恢复：--seconds 指定观察时限（默认 120 秒）。退出后，任务可能继续运行，也可能已取消。使用同一批准重新运行时，会查询 running 状态，不会重新发送处于 submitting 状态的请求。异常退出后若残留 scheduler.lock，请先检查其他进程和原任务状态。

=== 验证

Windows 构建：使用 Python 3.11 和 PyInstaller 6.22.3，从仓库根目录运行。

python -m PyInstaller --onefile --noupx --name GorcheraPlus --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" launch.py
python -m PyInstaller --onefile --windowed --noupx --name GorcheraProviders --add-data "examples/plan.json;examples" --add-data "examples/review.json;examples" manager.pyw

python -m unittest discover -s tests -v

0.3.0 已验证独立引擎可分别从 Codex 和 Claude Code 获得实际的文本咨询答复。并行验证使用了两个测试用 CLI。对实际项目执行自动构建或将变更应用到原始文件均超出验证范围。发行内容不包含原版引擎的源码或可执行文件。

v0.6.0：通过了 66 项自动化测试，并验证了 Windows 独立 EXE 的配置创建和防覆盖功能、MCP 的 23/25/27 个工具配置、槽位调整和手动审批。GUI 界面和真实账户触发限额时的路由切换尚未验证。

https://github.com/BC-0217/Gorchera-Plus
