# 接口冻结记录（第 1–2 天）

以下接口在项目启动时冻结，后续改造保持兼容：

| 接口 | 请求 | 响应 | 冻结状态 |
|---|---|---|---|
| POST /api/login | {user_id} | {user_id,name} | 未变更 |
| POST /api/publish | {text} | {audit,published} | 增加结构化审核字段 |
| GET /api/recommend | user_id,k | 推荐数组 | 改为未读候选 + 可核验理由 |
| GET /api/audit | limit | 审核记录数组 | 增加证据跨度与降级字段 |
| GET /api/stats | - | 系统统计 | 增加 P95 与缓存量 |
| POST /api/recommend/batch | {user_ids,k} | 批量结果 | 新增 |
| GET /api/perf | - | P95 分解 | 新增 |

冻结原则：不删除原有字段；新增字段均为追加，保证基线页面仍可工作。
