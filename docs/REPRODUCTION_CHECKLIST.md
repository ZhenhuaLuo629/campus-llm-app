# 答辩现场复现清单

1. 确认 Python 3.13 与依赖：`python -m pip install -r requirements.txt`。
2. 重新生成数据：`python scripts/gen_data.py --seed 20260101`。
3. 抽取两处报告数字，例如：
   - 逻辑回归最终 Macro-F1=0.8932 → 运行 `python scripts/hyperparam_search.py` 后查 `reports/hyperparam_summary.json`。
   - 原始矩阵 SocialMF 冷启动 P@10=0.01 → 运行 `python scripts/recommend_eval.py` 后查 `reports/recommend_improved.json` 的 `socialmf_buggy_raw_baseline`。
4. 启动 Web：`python app/main.py`，访问 http://127.0.0.1:8000。
5. 演示登录 → 发布含“微信”的文本 → 查看证据片段与位置 → 刷新推荐查看理由。
6. 查看性能：`GET /api/perf` 或在界面点击“刷新指标”。

全链路无网络、无 GPU 依赖。
