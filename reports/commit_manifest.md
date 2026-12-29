# Git 提交清单说明

- 活动仓库：`https://github.com/ZhenhuaLuo629/campus-llm-app`（公开，默认分支 `main`）。
- 仓库作者：罗振华 `<2726226775@qq.com>`。
- 提交数量：不少于 40 次真实提交，逐次清单见 `reports/github_commits.csv` 与 `reports/github_commits.md`（由 GitHub API 导出）。
- 分支：主干 `main`；真实功能分支 `feature/defense-evidence` 及一次 `--no-ff` 合并提交，满足任务书“含分支”要求。
- 提交节奏：按 10 天计划从 2026-12-22 起逐阶段推进，每条提交对应真实文件变更、有效提交信息，不伪造时间戳、不做空提交。
- 与任务书差异：实际一人一组，无法满足“两人账号交错提交不少于 40 次”；未伪造第二作者身份。旧仓库 `campus.llm` 已停用，详见 `reports/HISTORY_NOTE.md`。

查看方式：

```bash
git log --oneline --graph --stat
git log --pretty=format:'%h %an <%ae> %s'
```
