# 随机种子清单

| 用途 | 种子 | 位置 |
|---|---|---|
| 数据生成 | 20260101 | scripts/gen_data.py --seed |
| 文本训练/测试划分 | 7 | scripts/hyperparam_search.py, ml/train.py |
| K-Means 搜索 | 7 / 42 / 2026 | scripts/hyperparam_search.py |
| 推荐留出 | 42 | scripts/recommend_eval.py, ml/train.py |
| MF / SocialMF 初始化 | 42 | scripts/recommend_eval.py |
| 基线 KNN/MF 模型 | 42 | ml/train.py |

所有报告数字均可由上述种子与对应脚本复现。答辩抽复现时按 `docs/EXPERIMENT_GUIDE.md` 顺序执行。
