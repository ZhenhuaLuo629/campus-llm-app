"""实验3：大模型结构化审核、证据回溯、重试与离线降级评估。

用法: python scripts/llm_eval.py
产物:
  reports/llm_improved.json
  reports/llm_improved.md

随机种子: 数据 seed=20260101；LLM backend=mock（默认离线，无网络依赖）。
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import data as D  # noqa: E402
import llm_client  # noqa: E402

N = 200


def metrics(y, p):
    acc = float((y == p).mean())
    f1s = []
    for c in np.unique(y):
        tp = int(((y == c) & (p == c)).sum())
        fp = int(((y != c) & (p == c)).sum())
        fn = int(((y == c) & (p != c)).sum())
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return round(acc, 4), round(float(np.mean(f1s)), 4)


class RetryProbe(llm_client.LLMClient):
    """第一次返回坏 JSON，第二次返回合法 JSON，用于验证重试逻辑。"""

    def __init__(self):
        super().__init__(backend="mock")
        self.n = 0

    def chat(self, messages, temperature=0.2, max_tokens=512):
        self.n += 1
        if self.n == 1:
            return "{not valid json"
        return json.dumps({"label": "normal", "confidence": 0.9, "evidence": "自习"})


def main():
    os.chdir(ROOT)
    d = D.load_all("data")
    texts = d["texts"][:N]
    cli = llm_client.LLMClient()
    t0 = time.perf_counter()
    preds = [cli.moderate(t["text"]) for t in texts]
    sec = time.perf_counter() - t0

    y = np.array([t["label"] for t in texts])
    p = np.array([r["label"] for r in preds])
    acc, f1 = metrics(y, p)
    ev_ok = sum(1 for r in preds if r["evidence"] and r["evidence"] in r["source_text"])
    structured_ok = sum(1 for r in preds if
                        set(["label", "confidence", "evidence", "evidence_span",
                             "evidence_in_text", "backend", "model", "degraded",
                             "retries", "parse_ok"]).issubset(r.keys()))

    retry_probe = RetryProbe()
    retry_res = retry_probe.moderate("图书馆三楼自习，有人一起吗")
    fallback_cli = llm_client.LLMClient(backend="local",
                                        base_url="http://127.0.0.1:9/v1",
                                        model="unreachable-model")
    fallback_res = fallback_cli.moderate("身份证号发群里了")

    out = {
        "backend": cli.backend, "model": cli.model, "n": N,
        "accuracy": acc, "macro_f1": f1,
        "evidence_in_text": f"{ev_ok}/{N}",
        "structured_json_complete": f"{structured_ok}/{N}",
        "total_retries": int(sum(r["retries"] for r in preds)),
        "degraded_count": int(sum(1 for r in preds if r["degraded"])),
        "parse_ok_count": int(sum(1 for r in preds if r["parse_ok"])),
        "sample": preds[0],
        "retry_probe": {"retries": retry_res["retries"],
                        "parse_ok": retry_res["parse_ok"],
                        "label": retry_res["label"]},
        "fallback_probe": {"degraded": fallback_res["degraded"],
                           "label": fallback_res["label"],
                           "backend": fallback_res["backend"]},
        "baseline_reference": {"accuracy": 0.825, "macro_f1": 0.8091,
                               "evidence_in_text": "96/200"},
        "sec": round(sec, 3),
    }
    with open("reports/llm_improved.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open("reports/llm_improved.md", "w", encoding="utf-8") as f:
        f.write("# 大模型审核模块改造结果\n\n")
        f.write(f"- 后端 / 模型：{out['backend']} / {out['model']}\n")
        f.write(f"- Accuracy：{acc}，Macro-F1：{f1}\n")
        f.write(f"- 证据可在原文回溯：{ev_ok}/{N}（基线 96/200）\n")
        f.write(f"- 结构化字段完整：{structured_ok}/{N}\n")
        f.write(f"- 解析重试总数：{out['total_retries']}；降级次数：{out['degraded_count']}\n")
        f.write(f"- 重试探针：retries={retry_res['retries']}, parse_ok={retry_res['parse_ok']}\n")
        f.write(f"- 降级探针：degraded={fallback_res['degraded']}, label={fallback_res['label']}\n\n")
        f.write("## 修复说明\n\n")
        f.write("原 `extract_evidence` 对非 normal 直接返回 `text[:12]`，虽是子串却不覆盖触发词；"
                "normal 返回空串，导致回溯率只统计非 normal。现按标签关键词定位证据跨度，"
                "所有标签都返回真实原文片段及 [start,end]。`moderate` 增加最多 2 次解析重试，"
                "网络失败或仍解析失败时降级到离线规则，并在结果中标注 degraded/retries。\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
