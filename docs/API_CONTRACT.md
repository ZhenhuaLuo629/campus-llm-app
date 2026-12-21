# 接口契约明细

## 推荐理由对象

```json
{
  "item_id": "i0002",
  "title": "内容2",
  "category": "社团活动",
  "score": 0.1234,
  "reason": {
    "text": "因为你关注社团活动方向，所以为你推荐。",
    "basis": "与你关注方向相近的《社团活动》内容",
    "category": "社团活动",
    "score": 0.1234,
    "verifiable": true
  }
}
```

## 审核结果对象

```json
{
  "label": "ad",
  "confidence": 0.62,
  "evidence": "费领，加微信",
  "evidence_span": [9, 15],
  "evidence_in_text": true,
  "source_text": "第三章课后题资料免费领，加微信",
  "backend": "mock",
  "model": "Qwen2.5-7B-Instruct",
  "degraded": false,
  "retries": 0,
  "parse_ok": true
}
```

## 错误码

- 404：用户不存在。
- 400：发布文本少于 4 字或批量接口缺少 user_ids。
