# 工程缺陷与修正清单

任务书要求“逐条指出工程中与注释不一致的实现并说明修正依据”。以下条目均来自对基线包原文件的逐行核对与复跑。

| 编号 | 位置 | 原注释/任务书表述 | 原实现实际行为 | 修正 | 依据 |
|---|---|---|---|---|---|
| B1 | `scripts/gen_data.py` `context.csv` | D4 含“时段、设备、是否晚间” | 字段名 `is_weekend` 却写 `int(hour>=18)`，把晚间当周末 | 拆分为真实 `is_weekend` 与 `is_evening` | 时间戳 `weekday()>=5` 才是周末；hour>=18 是晚间 |
| B2 | `ml/data.py::build_text_matrix` | “词袋 + 二元特征” | 只统计单字 1-gram | 同时统计 1-gram/2-gram | 注释与实现必须一致；二元特征保留“资料免费领”等短语信号 |
| B3 | `ml/recommend.py::SocialMF.fit` | “让关系紧密的用户向量彼此靠近” | `self.P_[i] += lr*alpha*diff`，对正则项做梯度上升，把邻居推远 | 改为 `self.P_[i] -= lr*2*alpha*diff` | 目标项 `alpha*W_ij*||Pi-Pj||²` 的梯度为 `2*alpha*W_ij*(Pi-Pj)`，梯度下降应减去 |
| B4 | `app/main.py::recommend` | “过滤掉已交互内容，只保留未读候选” | `if R[i,j] > 0`，只保留已读 | 改为 `if R[i,j] == 0` | 候选池必须是未交互物品 |
| B5 | `ml/llm_client.py::extract_evidence` | “证据要真的出现在原文里，且尽量覆盖命中词” | 非 normal 直接 `text[:12]`；normal 返回空串 | 按标签关键词定位 `[start,end]`，所有标签返回真实子串 | 证据必须可回溯且覆盖触发词 |
| B6 | `ml/llm_client.py::moderate` | “输出严格 JSON” | 解析失败静默返回 `normal/0.0/""`，无重试、无降级标记 | 最多 2 次重试；仍失败离线降级；增加 `degraded/retries/parse_ok/evidence_span` | 结构化输出与降级策略是必做要求 |
| B7 | `ml/llm_client.py::chat` 注释 | “线上模型不可用时自动降级” | 虽返回 mock，但调用方无法知道是否降级 | 增加 `last_degraded` 标记并写入审核结果 | 界面需展示降级状态 |
| B8 | `app/main.py::recommend` 性能 | ENGINE 已有 `cache` | 每次请求仍重新执行 `score(R)` 并对每条理由调用大模型 | 启动预计算 `score`；理由缓存；新增批量接口与 P95 分解 | 性能优化为必做项 |
| B9 | 任务书 2.2 vs 实际复跑 | KNN 最优 0.9055(k=3)、K-Means 0.2712、MF 0.1709、SocialMF 0.1528 | 原样复跑得 KNN k=9 0.8951、k=3 0.8767；K-Means 0.1432；MF 0.1781；SocialMF 0.1422 | 报告以脚本实际输出为准，原报告副本存 `reports/original_baseline/` | 每个数字必须能由仓库脚本+种子复现；任务书数字与代码不一致属记录缺陷 |
| B10 | `ml/train.py::run_cluster` | 选择轮廓系数最大的 k | `choose_k` 对同一 k 调用两次 kmeans，虽种子相同但浪费且难记录收敛过程 | 新增 `kmeans_with_history` 并保留完整曲线 | 搜索日志与收敛曲线为必做项 |

## 未修改但已说明的近似项

- `ml/recommend.py::MF` 在同一轮样本内用更新后的 `P_[i]` 更新 `Q_[j]`，属于 SGD 常见实现变体，不影响结论，保留以维持基线可比性。
- 标注一致性使用关键词规则反推类别，groupA 的 30 条冲突主要是共享话题词导致的规则误判，不是真实标注错误；详见 `docs/DATA_SPEC.md`。
