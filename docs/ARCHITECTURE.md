# 需求与系统设计

## 1. 模块图

```mermaid
flowchart LR
    A[scripts/gen_data.py<br/>合成 D1-D4] --> B[ml/data.py<br/>加载/切分/矩阵]
    B --> C[ml/supervised.py<br/>LR/KNN/NB/Tree]
    B --> D[ml/cluster.py<br/>K-Means + 轮廓系数]
    B --> E[ml/recommend.py<br/>ItemKNN/MF/SocialMF/Hybrid]
    B --> F[ml/llm_client.py<br/>审核解释统一调用层]
    C --> G[scripts/hyperparam_search.py]
    D --> G
    E --> H[scripts/recommend_eval.py]
    F --> I[scripts/llm_eval.py]
    G --> J[reports/ 日志与曲线]
    H --> J
    I --> J
    E --> K[app/main.py<br/>FastAPI]
    F --> K
    K --> L[app/static/index.html<br/>四页面闭环]
    K --> M[scripts/perf_benchmark.py<br/>P95 分解]
```

## 2. 接口约定

| 方法 | 路径 | 输入 | 输出 | 说明 |
|---|---|---|---|---|
| POST | `/api/login` | `{user_id}` | `{user_id,name}` | 校验用户存在 |
| POST | `/api/publish` | `{text}` | `{audit,published}` | 先审核后发布 |
| GET | `/api/recommend?user_id=&k=` | query | 推荐数组 | 过滤已交互内容，附可核验理由 |
| POST | `/api/recommend/batch` | `{user_ids,k}` | `{results,n_users,k,total_ms}` | 批量推荐，减少往返 |
| GET | `/api/audit?limit=` | query | 审核记录数组 | 含证据跨度、后端、降级状态 |
| GET | `/api/stats` | - | 系统统计 | 用户/内容/交互数、P95、缓存量 |
| GET | `/api/perf` | - | P95 分解 | cache/score/filter/reason/total |

## 3. 数据表设计

| 文件 | 粒度 | 关键字段 | 用途 |
|---|---|---|---|
| `users.csv` | 用户 | user_id, dept, group_id, device | 冷启动分群、内容先验 |
| `items.csv` | 内容 | item_id, category, owner_id | 候选集、类别解释 |
| `interactions.csv` | 交互 | user_id, item_id, ts, is_noise | 隐式反馈，5% 误点噪声 |
| `social.csv` | 社交边 | src, dst, weight | SocialMF 正则邻接矩阵 |
| `context.csv` | 情境 | hour, device, is_weekend, is_evening | 情境特征；已修正周末/晚间语义 |
| `texts.csv` | 文本 | text_id, text, label, label_source | 审核与标注一致性 |

## 4. 异常处理与降级

- 登录/推荐用户不存在：HTTP 404。
- 发布文本少于 4 字：HTTP 400。
- 大模型网络异常：`LLMClient.chat` 捕获后转 `mock` 规则替身，`degraded=true`。
- JSON 解析失败：`moderate` 最多重试 2 次，仍失败则离线降级。
- 推荐冷启动：交互数 < 3 的用户切换为内容先验混合打分。
