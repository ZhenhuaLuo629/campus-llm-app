# 大模型审核模块改造结果

- 后端 / 模型：mock / Qwen2.5-7B-Instruct
- Accuracy：0.825，Macro-F1：0.8091
- 证据可在原文回溯：200/200（基线 96/200）
- 结构化字段完整：200/200
- 解析重试总数：0；降级次数：0
- 重试探针：retries=1, parse_ok=True
- 降级探针：degraded=True, label=privacy

## 修复说明

原 `extract_evidence` 对非 normal 直接返回 `text[:12]`，虽是子串却不覆盖触发词；normal 返回空串，导致回溯率只统计非 normal。现按标签关键词定位证据跨度，所有标签都返回真实原文片段及 [start,end]。`moderate` 增加最多 2 次解析重试，网络失败或仍解析失败时降级到离线规则，并在结果中标注 degraded/retries。
