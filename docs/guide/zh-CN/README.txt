Gorchera Plus 0.1.0 | 简体中文使用指南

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

10. 监控：dashboard 通过 Tk 每秒读取一次本地状态。mcp 仅提供预检、运行记录和交接草稿，不能执行任务。

实际引擎任务可能产生费用。声明写入范围并不等于沙箱隔离。请只使用可信仓库。已测试引擎连接和模拟任务，未测试付费模型调用。

https://github.com/BC-0217/Gorchera-Plus
