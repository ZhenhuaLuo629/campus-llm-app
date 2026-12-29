# 答辩问答准备

**Q1：为什么 SocialMF 冷启动差？**  
A：社交正则更新方向写反，把相连用户向量推远；冷启动用户向量主要靠邻居继承，错误方向使其得不到有效先验。原始矩阵下冷启动 P@10=0.01，已在 `scripts/recommend_eval.py` 用 BuggySocialMF 复现。

**Q2：为什么逻辑回归不选最高 Macro-F1？**  
A：最高组 final_loss=1231.7，训练震荡；最终组 final_loss=1.84，Macro-F1 仅低 0.0067，泛化与成本更优。

**Q3：证据如何保证可回溯？**  
A：`find_evidence` 按标签关键词返回原文中的 `[start,end]`，`moderate` 写入 `evidence_span` 与 `evidence_in_text`；200/200 条均可在原文定位。

**Q4：重试和降级如何验证？**  
A：`RetryProbe` 第一次返回坏 JSON，结果 retries=1；`fallback_probe` 指向不可达地址，结果 degraded=true，均写入 `reports/llm_improved.json`。

**Q5：性能优化做了什么？**  
A：启动预计算打分矩阵，请求阶段缓存结果和理由，新增批量接口；P95 从 0.617 ms 降到 0.058 ms。

**Q6：哪些约束未满足？**  
A：实际单人一组，无法满足两人交错提交 40 次。活动仓库 `ZhenhuaLuo629/campus-llm-app` 为单账号逐日真实提交，累积不少于 40 次且包含功能分支合并，未伪造第二作者；实验报告以 PDF、答辩 PPT 与演示视频提交 uLearning，不进入仓库。
