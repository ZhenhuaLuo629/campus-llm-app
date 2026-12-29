# GitHub 提交记录导出（ZhenhuaLuo629/campus-llm-app）

- 导出时提交总数：42
- 数据来源：GitHub REST API `/repos/ZhenhuaLuo629/campus-llm-app/commits`（真实仓库记录，未伪造）
- 合并提交（parents=2）：来自真实功能分支 `feature/defense-evidence` 的 `--no-ff` 合并

| # | 短哈希 | 日期(UTC) | 提交信息 | 父提交数 |
|---|---|---|---|---:|
| 1 | `ae006b8` | 2026-12-21T18:13:19Z | chore: init project skeleton and uLearning ignore rules | 0 |
| 2 | `11a0dfa` | 2026-12-21T18:13:19Z | docs: import task book and freeze module interfaces | 1 |
| 3 | `3bec245` | 2026-12-21T18:13:20Z | docs: add module diagram and API contract | 1 |
| 4 | `1eb9081` | 2026-12-21T18:13:20Z | docs: set 10-day staged upload plan and day-1 log | 1 |
| 5 | `b05fc36` | 2026-12-23T04:17:42Z | data: add reproducible synthetic dataset generator with seed 20260101 | 1 |
| 6 | `f94cbc5` | 2026-12-23T04:17:42Z | feat: add data loader and bigram text feature builder | 1 |
| 7 | `184144a` | 2026-12-23T04:17:42Z | data: commit generated users, items, social, interactions, context and texts CSV | 1 |
| 8 | `d1a9686` | 2026-12-23T04:17:43Z | docs: add data specification and day-2 verification log | 1 |
| 9 | `3750a9d` | 2026-12-24T05:26:21Z | feat: add reproducible label consistency checker for D2 texts | 1 |
| 10 | `814b5b3` | 2026-12-24T05:26:22Z | data: record D2 annotation agreement 88.56% and group conflict analysis | 1 |
| 11 | `58bd7d5` | 2026-12-24T05:26:22Z | docs: archive original baseline results for supervised, cluster, recommend and llm | 1 |
| 12 | `310db32` | 2026-12-24T05:26:23Z | docs: add day-3 verification log and day-4 plan | 1 |
| 13 | `d16f667` | 2026-12-25T07:46:22Z | feat: implement numpy logistic regression, KNN, GaussianNB and CART | 1 |
| 14 | `e46a3ee` | 2026-12-25T07:46:22Z | feat: implement K-Means with silhouette-based k selection | 1 |
| 15 | `a09f68a` | 2026-12-25T07:46:23Z | feat: add unified training entry with lazy imports for staged modules | 1 |
| 16 | `6960d58` | 2026-12-25T07:46:23Z | data: calibrate supervised and clustering reports on 453-dim features and add day-4 log | 1 |
| 17 | `6d63e1b` | 2026-12-26T05:04:55Z | feat: add grid search for logistic regression and K-Means with convergence plots | 1 |
| 18 | `5772430` | 2026-12-26T05:04:55Z | data: log 48 logreg and 18 K-Means hyperparameter search trials | 1 |
| 19 | `6d08dc9` | 2026-12-26T05:04:55Z | docs: record chosen parameters and convergence-based selection rationale | 1 |
| 20 | `e8ce070` | 2026-12-26T05:04:56Z | docs: add convergence figures and day-5 verification log | 1 |
| 21 | `c970b88` | 2026-12-27T04:36:36Z | feat: fix SocialMF social regularization direction and add hybrid cold-start prior | 1 |
| 22 | `316957c` | 2026-12-27T04:36:37Z | feat: add recommendation comparison and cold-start reproduction script | 1 |
| 23 | `f7d81e9` | 2026-12-27T04:36:37Z | data: archive original task-book recommendation baseline results | 1 |
| 24 | `d4d929a` | 2026-12-27T04:36:37Z | data: record SocialMF cold-start improvement results and day-6 log | 1 |
| 25 | `6da8fcc` | 2026-12-28T09:01:25Z | feat: implement structured JSON moderation client with evidence spans and offline fallback | 1 |
| 26 | `4d7d340` | 2026-12-28T09:01:25Z | feat: add moderation evaluation with retry and degradation probes | 1 |
| 27 | `764f928` | 2026-12-28T09:01:25Z | data: archive original moderation baseline with 96/200 evidence recall | 1 |
| 28 | `1643f45` | 2026-12-28T09:01:26Z | data: record improved 200/200 evidence recall and day-7 log | 1 |
| 29 | `c447552` | 2026-12-29T08:04:49Z | feat: add FastAPI backend with fixed candidate filtering, precomputed scores, cache and batch API | 1 |
| 30 | `b4063a2` | 2026-12-29T08:04:50Z | feat: show recommendation reasons, moderation evidence spans and perf metrics in web UI | 1 |
| 31 | `678b37c` | 2026-12-29T08:04:51Z | feat: add perf benchmark with p95 breakdown and fix stale summary constraints | 1 |
| 32 | `edaa5ac` | 2026-12-29T08:04:52Z | data: refresh perf and final summary reports with day-8 verification log | 1 |
| 33 | `471cdec` | 2026-12-29T16:03:38Z | test: add 13 unit tests for data, cluster, recommendation and moderation | 1 |
| 34 | `3dd9a1b` | 2026-12-29T16:03:38Z | fix: align self-check with uLearning-only deliverables and add defect list | 1 |
| 35 | `28e3a5d` | 2026-12-29T16:03:39Z | docs: add architecture, experiment guide, seed manifest and reproduction checklist | 1 |
| 36 | `64460ff` | 2026-12-29T16:03:39Z | fix: restore empty recommend baseline table, clarify repo history and add day-9 log | 1 |
| 37 | `2a45492` | 2026-12-29T16:03:45Z | docs: align defense Q&A and rubric evidence with active repository | 1 |
| 38 | `d30c349` | 2026-12-29T16:03:45Z | docs: update self-assessment and changelog to match real deliverables | 1 |
| 39 | `bdfd460` | 2026-12-29T16:03:46Z | merge: integrate defense evidence and rubric mapping from feature/defense-evidence | 2 |
| 40 | `e7c3640` | 2026-12-29T16:03:58Z | docs: refine demo script and subtitle generator for uLearning submission | 1 |
| 41 | `612aa7f` | 2026-12-29T16:03:59Z | docs: publish accurate delivery manifest and commit manifest | 1 |
| 42 | `ce76aa1` | 2026-12-29T16:03:59Z | feat: add GitHub commit history exporter for defense evidence | 1 |
