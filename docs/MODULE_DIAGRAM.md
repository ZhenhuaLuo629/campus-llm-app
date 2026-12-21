# 模块图（文本版）

```text
scripts/gen_data.py
        ↓
ml/data.py ──→ ml/supervised.py ──→ scripts/hyperparam_search.py
        │
        ├──→ ml/cluster.py ───────→ scripts/hyperparam_search.py
        │
        ├──→ ml/recommend.py ─────→ scripts/recommend_eval.py ──→ app/main.py
        │
        └──→ ml/llm_client.py ────→ scripts/llm_eval.py ────────→ app/main.py
                                                                   ↓
                                                    app/static/index.html
                                                                   ↓
                                                    scripts/perf_benchmark.py
```

所有实验脚本写入 `reports/`，最终汇总由 `scripts/summarize_results.py` 生成 `reports/final_results.json/md`。
