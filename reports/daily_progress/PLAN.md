# 10 天逐日上传计划（2026-12-22 ~ 2026-12-31）

## 一、仓库与执行规则

- **本仓库（新，从 0 开始）**：`https://github.com/ZhenhuaLuo629/campus-llm-app`，默认分支 `main`。
- **旧仓库**：`https://github.com/ZhenhuaLuo629/campus.llm`（一次性集中上传的历史），已停止使用、本地已备份，待用户确认后处理。
- 只在用户明确说“上传”时执行 push；一次 push 只推当天产生的提交，绝不把多天工作攒到一起推。
- 每条提交对应真实文件变更，不伪造时间戳、不做空提交。
- **GitHub 只放**：源码、脚本、随机种子、输出文件、日志、图表、数据 CSV。
  **不进 GitHub**：实验报告 PDF、演示视频、答辩 PPT（交 uLearning 学生端）。
- 提交数目标：从 0 逐日累积到 **≥40 次**（10 天 × 每天 4 次）；其中安排一次真实功能分支与合并，满足“含分支”要求。

## 二、任务书 14 天历程 → 本仓库 10 天逐阶段上传映射

每天只提交当天阶段对应的真实产出文件；未到阶段的文件留在本地工作区，不提前提交。

| 天 | 日期 | 对应任务书阶段 | 当天提交的文件（该阶段真实产出） |
|---|---|---|---|
| 1 | 12-22 | 第 1–2 天：读通工程、接口冻结、模块图、接口文档 | `README.md`、`requirements.txt`、`.gitignore`、`docs/实验任务书.md`、`docs/INTERFACE_FREEZE.md`、`docs/MODULE_DIAGRAM.md`、`docs/API_CONTRACT.md`、本计划与当日日志 |
| 2 | 12-23 | 第 3–5 天：数据生成与特征工程 | `scripts/gen_data.py`、`ml/data.py`、`data/*.csv`、`docs/DATA_SPEC.md` |
| 3 | 12-24 | 第 3–5 天续：数据说明书、标注一致性 | `scripts/label_consistency.py`、`reports/label_conflict.json/md`、`reports/original_baseline/*` |
| 4 | 12-25 | 第 6–8 天：有监督学习与聚类 | `ml/supervised.py`、`ml/cluster.py`、`ml/train.py`、`reports/supervised.json/md`、`reports/cluster.json/md` |
| 5 | 12-26 | 第 6–8 天续：超参数搜索与收敛曲线 | `scripts/hyperparam_search.py`、`reports/hyperparam_log.csv`、`reports/hyperparam_summary.json/md`、`reports/figures/*.png` |
| 6 | 12-27 | 第 9–11 天：推荐算法与冷启动 | `ml/recommend.py`、`scripts/recommend_eval.py`、`reports/recommend.json/md`、`reports/recommend_improved.json/md` |
| 7 | 12-28 | 第 9–11 天续：大模型结构化审核 | `ml/llm_client.py`、`scripts/llm_eval.py`、`reports/llm.json/md`、`reports/llm_improved.json/md` |
| 8 | 12-29 | 第 12–13 天：后端、界面与性能 | `app/main.py`、`app/static/index.html`、`scripts/perf_benchmark.py`、`scripts/summarize_results.py`、`reports/perf.json/md`、`reports/final_results.json/md` |
| 9 | 12-30 | 测试、走查与复现证据 | `tests/*.py`、`reports/BUG_FIXES.md`、`docs/EXPERIMENT_GUIDE.md`、`docs/SEED_MANIFEST.md`、`docs/ARCHITECTURE.md`、`scripts/verify_all.py` |
| 10 | 12-31 | 第 14 天：收尾、答辩证据与分支核对 | `docs/DEFENSE_QA.md`、`docs/RUBRIC_MAPPING.md`、`docs/REPRODUCTION_CHECKLIST.md`、`reports/commit_manifest.md`、`reports/score_mapping.md`、`CHANGELOG.md`、`DELIVERY_MANIFEST.md`、当日日志；功能分支合并 |

> 说明：文件内容为项目开发真实产出；按任务书阶段分批提交，使提交历史如实呈现逐日推进的过程。演示视频、实验报告 PDF、答辩 PPT 在提交历史完整后另做，交 uLearning，不入库。

## 三、每天的操作节奏

1. 用户上线说“上传” → 当天把该阶段文件分 4 次提交（有意义的提交信息）。
2. 提交后 push 到 `main`，核对远程提交数递增。
3. 更新当日日志文件并提交。
4. 绝不提前把后面阶段的文件推上去。
