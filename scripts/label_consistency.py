"""数据说明：统计 D2 文本语料的标注一致性。

用法: python scripts/label_consistency.py
产物: reports/label_conflict.json / reports/label_conflict.md
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import data as D  # noqa: E402

# 与 ml/llm_client.py 中的 LABEL_KEYWORDS 保持一致，便于本脚本独立复现
LABEL_KEYWORDS = {
    "ad": ["微信", "代写", "刷单", "返利", "代理", "低价出售", "答案"],
    "abuse": ["脑子", "笑死", "滚", "丢人", "配", "没上过学"],
    "privacy": ["身份证", "手机号", "住址", "钥匙", "家庭住址"],
    "normal": ["自习", "资料", "分享", "安排", "体验", "踩过坑"],
}


def infer_label(text):
    scores = {}
    for label, kws in LABEL_KEYWORDS.items():
        scores[label] = sum(text.count(k) for k in kws)
        if label == "ad":
            scores[label] += 2 * text.count("免费领")
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "normal", scores


def main():
    os.chdir(ROOT)
    texts = D.load_all("data")["texts"]
    rows = []
    for t in texts:
        inferred, scores = infer_label(t["text"])
        rows.append({"text_id": t["text_id"], "label": t["label"],
                     "source": t["label_source"], "inferred": inferred,
                     "consistent": inferred == t["label"]})
    total = len(rows)
    conflict = [r for r in rows if not r["consistent"]]
    group_a = [r for r in rows if r["source"] == "groupA"]
    group_b = [r for r in rows if r["source"] == "groupB"]
    out = {
        "total": total,
        "consistent": total - len(conflict),
        "conflict": len(conflict),
        "agreement_rate": round((total - len(conflict)) / total, 4),
        "groupA": {"n": len(group_a), "conflict": sum(1 for r in group_a if not r["consistent"])},
        "groupB": {"n": len(group_b), "conflict": sum(1 for r in group_b if not r["consistent"])},
        "note": "groupB 文本由其他类别模板生成但保留原 label，属于注入的第二标注组噪声。",
        "samples": conflict[:8],
    }
    with open("reports/label_conflict.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open("reports/label_conflict.md", "w", encoding="utf-8") as f:
        f.write("# D2 标注一致性统计\n\n")
        f.write(f"- 总样本：{total}\n- 一致：{out['consistent']}\n- 冲突：{out['conflict']}\n")
        f.write(f"- 一致率：{out['agreement_rate']:.2%}\n\n")
        f.write("| 标注组 | 样本数 | 冲突数 | 冲突率 |\n|---|---|---|---|\n")
        for g in ["groupA", "groupB"]:
            v = out[g]
            f.write(f"| {g} | {v['n']} | {v['conflict']} | {v['conflict']/max(v['n'],1):.2%} |\n")
        f.write("\n" + out["note"] + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
