# 评分表证据映射

| 维度 | 分值 | 对应证据 |
|---|---:|---|
| 需求与系统设计 | 10 | docs/ARCHITECTURE.md、INTERFACE_FREEZE.md、API_CONTRACT.md、MODULE_DIAGRAM.md |
| 数据与特征工程 | 15 | docs/DATA_SPEC.md、reports/label_conflict.json/md、scripts/label_consistency.py |
| 算法与超参数实验 | 25 | reports/hyperparam_log.csv、hyperparam_summary.json/md、figures/*.png、recommend_improved.json/md |
| 大模型与可解释性 | 15 | ml/llm_client.py、reports/llm_improved.json/md、app/static/index.html |
| 系统性能与完成度 | 15 | app/main.py、scripts/perf_benchmark.py、reports/perf.json/md |
| 报告与答辩 | 20 | 实验报告 PDF、答辩 PPT、演示视频（均交 uLearning）、docs/DEFENSE_QA.md、Git 提交历史与分支合并 |

选做部分未额外加分，但冷启动策略与新用户引导已作为必做改进实现。
