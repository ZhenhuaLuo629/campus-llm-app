"""交付前自检：运行单元测试断言并检查关键产物存在。"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import test_cluster
import test_data
import test_llm_client
import test_recommend

# 仅检查进入 GitHub 仓库的真实证据文件。
# 实验报告 PDF、答辩 PPT、演示视频提交 uLearning，不纳入仓库自检。
REQUIRED = [
    "reports/final_results.json", "reports/hyperparam_log.csv",
    "reports/hyperparam_summary.json", "reports/supervised.json",
    "reports/cluster.json", "reports/label_conflict.json",
    "reports/recommend.json", "reports/recommend.md",
    "reports/recommend_improved.json", "reports/llm.json",
    "reports/llm_improved.json", "reports/perf.json",
    "reports/BUG_FIXES.md", "reports/figures/lr_convergence.png",
    "reports/figures/kmeans_silhouette.png", "reports/figures/kmeans_convergence.png",
    "docs/SEED_MANIFEST.md", "docs/REPRODUCTION_CHECKLIST.md",
]


def main():
    checks = []
    for mod in [test_data, test_cluster, test_llm_client, test_recommend]:
        for name in dir(mod):
            if name.startswith("test_"):
                getattr(mod, name)()
                checks.append(f"PASS {mod.__name__}.{name}")
    for rel in REQUIRED:
        p = os.path.join(ROOT, rel)
        assert os.path.exists(p) and os.path.getsize(p) > 0, f"missing: {rel}"
        checks.append(f"PASS file {rel}")
    with open(os.path.join(ROOT, "reports", "final_results.json"), encoding="utf-8") as f:
        d = json.load(f)
    assert d["llm"]["evidence_in_text"] == "200/200"
    checks.append("PASS final_results.json numbers")
    print("\n".join(checks))
    print(f"ALL_OK {len(checks)} checks")


if __name__ == "__main__":
    main()
