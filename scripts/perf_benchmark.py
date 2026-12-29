"""实验4：推荐接口缓存与批处理性能优化基准。

用法: python scripts/perf_benchmark.py
产物:
  reports/perf.json
  reports/perf.md

说明：在同一台机器、同一进程内对比 legacy（每次重算 score，无缓存）
与 optimized（启动预热 + 单请求缓存 + 批量接口）的 P95 耗时。
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import main as APP  # noqa: E402


def p95(xs):
    return float(np.percentile(np.asarray(xs, dtype=float), 95))


def legacy_recommend(user_id, k=10):
    """原实现：每次请求重新计算全量打分矩阵，无缓存，且候选过滤方向写反。"""
    t0 = time.perf_counter()
    S = APP.ENGINE["rec"].score(APP.R)
    i = int(user_id[1:]) - 1
    cand = [j for j in np.argsort(S[i])[::-1] if APP.R[i, j] > 0][:k]
    out = []
    for j in cand:
        it = APP.ITEM_BY_ID[f"i{j + 1:04d}"]
        reason = APP.ENGINE["llm"].explain(user_id, it["title"],
                                           f"与你关注方向相近的《{it['category']}》内容")
        out.append({"item_id": it["item_id"], "reason": reason})
    return out, (time.perf_counter() - t0) * 1000


def main():
    os.chdir(ROOT)
    APP._warm()
    users = [f"u{i:04d}" for i in range(1, 41)]

    legacy_ms = []
    for u in users:
        _, ms = legacy_recommend(u, 10)
        legacy_ms.append(ms)

    cold_parts, warm_ms = [], []
    for u in users:
        _, parts = APP._recommend_one(u, 10)
        cold_parts.append(parts)
    for u in users:
        _, parts = APP._recommend_one(u, 10)
        warm_ms.append(parts["total_ms"])

    t0 = time.perf_counter()
    APP.recommend_batch({"user_ids": users, "k": 10})
    batch_ms = (time.perf_counter() - t0) * 1000

    keys = ["cache_ms", "score_ms", "filter_ms", "reason_ms", "total_ms"]
    out = {
        "n_users": len(users), "k": 10,
        "legacy": {"p95_ms": round(p95(legacy_ms), 3),
                   "mean_ms": round(float(np.mean(legacy_ms)), 3)},
        "optimized_cold": {"p95_ms": round(p95([p["total_ms"] for p in cold_parts]), 3),
                           "mean_ms": round(float(np.mean([p["total_ms"] for p in cold_parts])), 3)},
        "optimized_warm": {"p95_ms": round(p95(warm_ms), 3),
                           "mean_ms": round(float(np.mean(warm_ms)), 3)},
        "optimized_cold_breakdown_p95": {
            key: round(p95([p[key] for p in cold_parts]), 3) for key in keys},
        "batch_40_users_total_ms": round(batch_ms, 3),
        "speedup_p95": round(p95(legacy_ms) / max(p95([p["total_ms"] for p in cold_parts]), 1e-6), 2),
        "warm_speedup_p95": round(p95(legacy_ms) / max(p95(warm_ms), 1e-6), 2),
        "warm_sec": APP.ENGINE["warm_sec"],
        "cache_size": len(APP.ENGINE["cache"]),
    }
    with open("reports/perf.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open("reports/perf.md", "w", encoding="utf-8") as f:
        f.write("# 推荐接口性能优化结果\n\n")
        f.write(f"- 样本：{out['n_users']} 名用户 × Top-{out['k']}\n")
        f.write(f"- 旧实现 P95：{out['legacy']['p95_ms']} ms\n")
        f.write(f"- 新实现冷请求 P95：{out['optimized_cold']['p95_ms']} ms\n")
        f.write(f"- 新实现热缓存 P95：{out['optimized_warm']['p95_ms']} ms\n")
        f.write(f"- 冷请求 P95 加速比：{out['speedup_p95']}×；热缓存：{out['warm_speedup_p95']}×\n")
        f.write(f"- 批量 40 用户总耗时：{out['batch_40_users_total_ms']} ms\n\n")
        f.write("## 冷请求 P95 分解\n\n")
        f.write("| 阶段 | P95 (ms) |\n|---|---|\n")
        for key in keys:
            f.write(f"| {key} | {out['optimized_cold_breakdown_p95'][key]} |\n")
        f.write("\n预计算在启动时完成，不计入单次请求；请求阶段只剩缓存查找、候选过滤和理由读取。\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
