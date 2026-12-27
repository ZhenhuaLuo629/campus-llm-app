"""实验2：推荐算法对比、SocialMF 冷启动复现与改进。

用法: python scripts/recommend_eval.py
产物:
  reports/recommend_improved.json
  reports/recommend_improved.md

随机种子: 数据 seed=20260101；留出 seed=42；MF/SocialMF seed=42。
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import data as D  # noqa: E402
import recommend as RC  # noqa: E402

SPLIT_SEED = 42
EPOCHS = 40


class BuggySocialMF(RC.SocialMF):
    """保留基线中社交正则更新方向写反的实现，用于复现 P@10=0.01 现象。"""

    def fit(self, R, W):
        rng = np.random.default_rng(self.seed)
        n, m = R.shape
        self.P_ = rng.normal(0, 0.1, (n, self.k))
        self.Q_ = rng.normal(0, 0.1, (m, self.k))
        d = W.sum(axis=1)
        for _ in range(self.epochs):
            for i in range(n):
                idx = np.where(R[i] > 0)[0]
                for j in idx:
                    err = R[i, j] - self.P_[i] @ self.Q_[j]
                    self.P_[i] += self.lr * (err * self.Q_[j] - self.lam * self.P_[i])
                    self.Q_[j] += self.lr * (err * self.P_[i] - self.lam * self.Q_[j])
                if d[i] > 0:
                    diff = (W[i][:, None] * (self.P_[i] - self.P_)).sum(axis=0)
                    self.P_[i] += self.lr * self.alpha * diff  # 原实现的错误方向
        return self


def leave_out(R, ratio=0.2, seed=SPLIT_SEED):
    rng = np.random.default_rng(seed)
    Rtr, Rte = np.zeros_like(R), np.zeros_like(R)
    for i in range(R.shape[0]):
        idx = np.where(R[i] > 0)[0]
        if len(idx) < 2:
            Rtr[i, idx] = R[i, idx]
            continue
        rng.shuffle(idx)
        cut = max(1, int(len(idx) * ratio))
        Rte[i, idx[:cut]] = 1.0
        Rtr[i, idx[cut:]] = 1.0
    return Rtr, Rte


def evaluate(Rtr, Rte, S):
    return {
        "p@10": round(RC.precision_at_k(Rtr, Rte, S, 10), 4),
        "r@10": round(RC.recall_at_k(Rtr, Rte, S, 10), 4),
        "cold_p@10": round(RC.cold_start_users(Rtr, Rte, S, 10)[0], 4),
        "cold_users": int(RC.cold_start_users(Rtr, Rte, S, 10)[1]),
    }


def main():
    os.chdir(ROOT)
    d = D.load_all("data")
    # 使用剔除 5% 误点噪声后的交互矩阵；任务书基线使用未剔除版本。
    R = D.build_matrix_clean(d["inter"], len(d["users"]), len(d["items"]))
    Rtr, Rte = leave_out(R)
    W = np.zeros((len(d["users"]), len(d["users"])), dtype=np.float32)
    for a, b, w in D.social_edges(d["social"], len(d["users"])):
        W[a, b] = W[b, a] = w

    results = {}
    specs = [
        ("itemknn", lambda: RC.ItemKNN(topk=30).fit(Rtr), None),
        ("mf", lambda: RC.MF(k=16, epochs=EPOCHS, seed=42).fit(Rtr), None),
        ("socialmf_buggy", lambda: BuggySocialMF(k=16, epochs=EPOCHS, alpha=0.6, seed=42).fit(Rtr, W), None),
        ("socialmf_fixed", lambda: RC.SocialMF(k=16, epochs=EPOCHS, alpha=0.6, seed=42).fit(Rtr, W), None),
        ("hybrid_socialmf", lambda: RC.HybridSocialMF(k=16, epochs=EPOCHS, alpha=0.6, seed=42,
                                                     content_weight=0.75).fit_with_meta(
                                                         Rtr, W, d["users"], d["items"]), None),
    ]
    for name, factory, _ in specs:
        t0 = time.perf_counter()
        model = factory()
        S = model.score(Rtr)
        row = evaluate(Rtr, Rte, S)
        row["sec"] = round(time.perf_counter() - t0, 3)
        results[name] = row

    # 严格复现任务书基线：使用未剔除 is_noise 的原始矩阵 + 旧版错误正则方向。
    R_raw = D.build_matrix(d["inter"], len(d["users"]), len(d["items"]))
    Rtr_raw, Rte_raw = leave_out(R_raw)
    t0 = time.perf_counter()
    old = BuggySocialMF(k=16, epochs=EPOCHS, alpha=0.6, seed=42).fit(Rtr_raw, W)
    results["socialmf_buggy_raw_baseline"] = evaluate(Rtr_raw, Rte_raw, old.score(Rtr_raw))
    results["socialmf_buggy_raw_baseline"]["sec"] = round(time.perf_counter() - t0, 3)

    out = {
        "seed": {"data": 20260101, "split": SPLIT_SEED, "model": 42},
        "matrix": "implicit feedback with is_noise=1 rows removed",
        "results": results,
        "task_doc_reference": {
            "itemknn_cold_p@10": 0.045, "socialmf_cold_p@10": 0.01,
            "itemknn_p@10": 0.2153, "socialmf_p@10": 0.1528,
        },
        "analysis": (
            "原 SocialMF 的目标项要求相连用户向量靠近，但实现使用 +=，等价于对正则项做梯度上升，"
            "把有社交关系的用户推向相反方向；冷启动用户本身交互不足，P/Q 向量主要靠邻居正则继承，"
            "错误方向使其几乎得不到有效先验，因此冷启动 P@10 只有 0.01。修正为 -= 后恢复靠近效果；"
            "HybridSocialMF 再叠加“群偏好类别 × 物品热度”的内容先验，使冷启动用户即使没有足够交互也能获得可排序的候选。"
        ),
    }
    with open("reports/recommend_improved.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open("reports/recommend_improved.md", "w", encoding="utf-8") as f:
        f.write("# 推荐算法对比与 SocialMF 冷启动改进\n\n")
        f.write("种子：数据 20260101 / 留出 42 / 模型 42；交互矩阵已剔除 is_noise=1。\n\n")
        f.write("| 算法 | P@10 | R@10 | 冷启动 P@10 | 冷启动用户数 | 耗时(s) |\n|---|---|---|---|---|---|\n")
        for name, r in results.items():
            f.write(f"| {name} | {r['p@10']} | {r['r@10']} | {r['cold_p@10']} | {r['cold_users']} | {r['sec']} |\n")
        f.write("\n## 分析\n\n" + out["analysis"] + "\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
