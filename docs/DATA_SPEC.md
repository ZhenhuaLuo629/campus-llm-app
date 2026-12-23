# 数据说明书

## 1. 数据来源

全部数据由 `scripts/gen_data.py --seed 20260101` 合成，未使用任何公开数据集替代。生成命令与随机种子固定，可完整复现。

| 数据集 | 文件 | 规模 | 说明 |
|---|---|---|---|
| D1 交互 | `interactions.csv` | 5290 条 | 320 用户 × 60 内容；`is_noise=1` 占 5%（264 条） |
| D2 文本 | `texts.csv` | 900 条 | normal 400 / ad 190 / abuse 170 / privacy 140；第二标注组占约 8% |
| D3 社交 | `social.csv` | 971 条边 | 带权无向，组间概率 0.006，组内 0.06 |
| D4 情境 | `context.csv` | 与 D1 对齐 | hour / device / is_weekend / is_evening |

## 2. 关键修正

- 原 `context.csv` 把 `is_weekend` 写成 `hour>=18`，语义上其实是“是否晚间”。现已拆成两个字段：
  - `is_weekend`：由时间戳真实星期计算；
  - `is_evening`：hour >= 18。
- `build_text_matrix` 原注释写“词袋 + 二元特征”，实现只统计单字。现已同时统计 1-gram 与 2-gram。
- 新增 `build_matrix_clean`，评测时剔除 `is_noise=1` 的误点记录；基线复现仍保留原始矩阵以便对照。

## 3. 标注一致性

规则关键词反推类别与给定 `label` 比对（见 `reports/label_conflict.md`）：

| 标注组 | 样本数 | 冲突数 | 冲突率 |
|---|---:|---:|---:|
| groupA | 824 | 30 | 3.64% |
| groupB | 76 | 73 | 96.05% |
| 合计 | 900 | 103 | 11.44% |

说明：groupB 是生成脚本有意注入的第二标注组噪声——文本模板来自其他类别但 `label` 保留原类别，因此冲突率极高。groupA 的少量冲突来自类别间共享话题词造成的规则误判，并非真实标注错误。规则统计是近似估计，正式评测以 `label` 字段为准。

## 4. 特征与切分

- 文本特征：字符 1-gram + 2-gram 词袋，标签按字母序编码。
- 文本划分：`train_test_split(seed=7)`，675 训练 / 225 测试。
- 推荐划分：按用户逐行留出 20%，`seed=42`；冷启动定义为训练集交互数 < 3。
- K-Means：对交互矩阵按行 L2 归一化后聚类，`seed ∈ {7,42,2026}`。

## 5. 复现命令

```bash
python scripts/gen_data.py --seed 20260101
python scripts/label_consistency.py
python scripts/hyperparam_search.py
python scripts/recommend_eval.py
python scripts/llm_eval.py
python scripts/perf_benchmark.py
```
