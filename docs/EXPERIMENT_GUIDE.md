# 实验复现指南

## 环境

```bash
python -m pip install -r requirements.txt
python -m pip install matplotlib   # 仅收敛曲线绘图需要
```

Python 3.13 环境已实测通过；全程无 GPU、无网络也能运行（LLM 默认 `mock` 后端）。

## 一键复现全部实验

```bash
python scripts/gen_data.py --seed 20260101
python ml/train.py --all
python scripts/label_consistency.py
python scripts/hyperparam_search.py
python scripts/recommend_eval.py
python scripts/llm_eval.py
python scripts/perf_benchmark.py
```

## 随机种子与输出文件对照

| 实验 | 脚本 | 种子 | 输出 |
|---|---|---|---|
| 数据生成 | `scripts/gen_data.py` | 20260101 | `data/*.csv` |
| 基线复跑 | `ml/train.py --all` | 数据 20260101 / 划分 7 / 留出 42 / 模型 42 | `reports/*.json`, `reports/*.md` |
| 标注一致性 | `scripts/label_consistency.py` | 依赖固定数据 | `reports/label_conflict.json/md` |
| 超参数搜索 | `scripts/hyperparam_search.py` | 划分 7；K-Means 7/42/2026 | `reports/hyperparam_log.csv`, `hyperparam_summary.json/md`, `figures/*.png` |
| 推荐对比 | `scripts/recommend_eval.py` | 留出 42；模型 42 | `reports/recommend_improved.json/md` |
| 大模型审核 | `scripts/llm_eval.py` | mock 后端 | `reports/llm_improved.json/md` |
| 性能优化 | `scripts/perf_benchmark.py` | 固定 40 用户 | `reports/perf.json/md` |

## 启动 Web 演示

```bash
python app/main.py
# 浏览器打开 http://127.0.0.1:8000
```

四个页面闭环：登录 → 发布（审核） → 推荐流（可核验理由） → 审核记录（证据回溯）。
性能面板与批量推荐按钮位于同一单页应用内。

## 报告数字溯源

报告中的每个指标均可在上表对应输出文件中检索到。答辩抽复现时：

1. 先运行 `python scripts/gen_data.py --seed 20260101`；
2. 再运行对应脚本；
3. 对比 `reports/` 下 JSON 的数字与 CSV/PNG 曲线。
