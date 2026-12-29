"""汇总所有实验结果到 reports/final_results.json / .md。"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load(name):
    with open(os.path.join(ROOT, "reports", name), encoding="utf-8") as f:
        return json.load(f)


def main():
    hp = load("hyperparam_summary.json")
    rec = load("recommend_improved.json")
    llm = load("llm_improved.json")
    perf = load("perf.json")
    lab = load("label_conflict.json")

    out = {
        "project": "面向校园社群的大模型推荐与内容审核平台设计与优化",
        "student": {"name": "罗振华", "student_id": "2025404030222",
                    "class": "计科1班", "group_mode": "单人（与任务书两人要求不一致，已在报告说明）"},
        "data": {
            "users": 320, "items": 60, "interactions": 5290,
            "social_edges": 971, "texts": 900,
            "noise_interactions": 264, "annotation_agreement": lab["agreement_rate"],
        },
        "hyperparam": {
            "logreg_best": hp["logreg_best_by_metric"],
            "logreg_chosen": hp["logreg_chosen"],
            "kmeans_mean_silhouette": hp["kmeans_mean_silhouette"],
            "kmeans_chosen_k": hp["kmeans_chosen_k"],
        },
        "recommend": rec["results"],
        "llm": {
            "accuracy": llm["accuracy"], "macro_f1": llm["macro_f1"],
            "evidence_in_text": llm["evidence_in_text"],
            "structured_json_complete": llm["structured_json_complete"],
            "retry_probe": llm["retry_probe"], "fallback_probe": llm["fallback_probe"],
        },
        "performance": perf,
        "constraints": {
            "two_person_alternating_commits": "NOT_MET (one-person group per user statement); single real account commits only",
            "final_deliverables": "report PDF, defense PPT and demo video are delivered to uLearning and kept out of this repo",
        },
        "source_files": [
            "reports/hyperparam_summary.json", "reports/recommend_improved.json",
            "reports/llm_improved.json", "reports/perf.json",
            "reports/label_conflict.json", "reports/BUG_FIXES.md",
        ],
    }
    with open(os.path.join(ROOT, "reports", "final_results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "reports", "final_results.md"), "w", encoding="utf-8") as f:
        f.write("# 最终结果汇总\n\n")
        f.write(f"- 数据集：{out['data']['users']} 用户 / {out['data']['items']} 内容 / "
                f"{out['data']['interactions']} 交互 / {out['data']['social_edges']} 社交边 / "
                f"{out['data']['texts']} 文本\n")
        c = out["hyperparam"]["logreg_chosen"]
        f.write(f"- 逻辑回归最终选择：lr={c['lr']}, epochs={c['epochs']}, l2={c['l2']}, "
                f"Macro-F1={c['macro_f1']}（指标最高组 Macro-F1={out['hyperparam']['logreg_best']['macro_f1']}，"
                f"但 final_loss={out['hyperparam']['logreg_best']['final_loss']:.1f}）\n")
        f.write(f"- K-Means 最终 k={out['hyperparam']['kmeans_chosen_k']}，"
                f"平均轮廓系数={out['hyperparam']['kmeans_mean_silhouette'][str(out['hyperparam']['kmeans_chosen_k'])]}\n")
        r = out["recommend"]
        f.write(f"- SocialMF 旧版原始矩阵冷启动 P@10={r['socialmf_buggy_raw_baseline']['cold_p@10']}（复现任务书 0.01）\n")
        f.write(f"- SocialMF 修正后冷启动 P@10={r['socialmf_fixed']['cold_p@10']}；"
                f"混合方案={r['hybrid_socialmf']['cold_p@10']}\n")
        f.write(f"- 大模型：Accuracy={out['llm']['accuracy']}, Macro-F1={out['llm']['macro_f1']}, "
                f"证据回溯={out['llm']['evidence_in_text']}\n")
        p = out["performance"]
        f.write(f"- 推荐接口 P95：旧 {p['legacy']['p95_ms']} ms → 新冷请求 {p['optimized_cold']['p95_ms']} ms"
                f"（{p['speedup_p95']}×），热缓存 {p['optimized_warm']['p95_ms']} ms\n")
        f.write("\n## 约束偏差\n\n")
        f.write("- 实际为单人一组，无法提供两名账号交错提交 40 次；仓库按 10 天逐日累积单人真实提交（目标 ≥40 次），未伪造第二账号。\n")
        f.write("- 实验报告 PDF、答辩 PPT、演示视频提交 uLearning，不进入本仓库。\n")
    print("final results summarized")


if __name__ == "__main__":
    main()
