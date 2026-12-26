Gorchera Plus 0.6.0 | 简体中文使用指南
只需 GorcheraPlus.exe。管理面板 GorcheraProviders.exe 为可选组件。
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64：将 EXE 保存在固定目录中。运行后选 1 注册 Codex，选 2 注册 Claude Code，选 3 输出手动配置 JSON。请先安装相应 CLI，注册后重启客户端。默认使用演示计划。以下 Python 命令仅用于源码版。
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

无需安装原版 Gorchera 即可使用 23 个 MCP 工具。第二步按 Enter 仅本地验证，选 1 使用 Codex，选 2 使用 Claude Code。AI 需要登录并同意费用。默认不发送文件；--share 传入指定的 inspect 输入。支持并行任务和串行任务链。在 review 状态查看结果与差异。批准仅将结果传给下一步，不修改原文件。请核对提供商记录后再恢复 interrupted 任务。下文的外部引擎仅用于旧版 run --engine。

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

使用 Python 3.11 或更高版本，在仓库根目录运行。示例不调用外部模型。检查计划后，将 PLAN_ID 替换为输出的 id。

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. 预检：plan 检查输入路径和大小，以及引擎任务的 Git 状态、命令和可执行文件。doctor 检查与单独安装的引擎的连接。

2. 规则：将审核过的指令写入 rules。指定 rules_file 和 rules_sha256 后，原文有变动就会停止。不会自动解读文档。

3. 模式：inspect 记录文件哈希，verify 与预期哈希比较。implement、fix 和 integrate 交给 Gorchera 处理。

4. 路由：按顺序选取首个符合条件且已启用的 Codex 或 Claude 配置。不实时查询剩余额度。

5. 调度：needs 中的任务全部成功后才继续。slots 将并发引擎任务数限制为 1 至 8。

6. 故障：audit 对任务 JSON 数组中的错误进行分类。若停在 submitting，请先核对引擎记录再决定是否重试。

7. 用量：限制输入字节数和提示词长度。未报告的令牌数视为未知，而不是零。

8. 交接：handoff 从运行记录提取各状态的数量和摘要。仅生成 RepoPlane 草稿，不会发送。

9. 互审：review 检查已提交的证据、质疑、答复和模型名称。未解决的问题将阻止后续任务。不会调用模型。

10. 监控：dashboard 通过 Tk 每秒读取一次本地状态。 MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

实际引擎任务可能产生费用。声明写入范围并不等于沙箱隔离。请只使用可信仓库。已测试引擎连接和模拟任务，未测试付费模型调用。

https://github.com/BC-0217/Gorchera-Plus
