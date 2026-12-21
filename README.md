# 校园社群大模型推荐与审核平台

## 项目背景

基于教师给定的离线基线工程，按《人工智能课程综合项目实验任务书》要求完成改造与实验验证。原任务书按 14 天历程推进，本项目压缩为 10 天（2026-12-22 ~ 2026-12-31）逐日完成、逐日上传，提交历史如实反映分阶段推进过程。

## 技术栈

- Python 3 + NumPy（算法与数据处理）
- FastAPI + Uvicorn（Web 后端）
- matplotlib（收敛曲线）
- 大模型后端默认离线 `mock`，无 GPU、无网络环境下可完整演示

## 环境准备

```bash
python -m pip install -r requirements.txt
python -m pip install matplotlib
```

## 10 天开发计划

逐日任务与每天提交内容见 `reports/daily_progress/PLAN.md`。仓库每个阶段的提交只包含该阶段真实产出的文件。

## 交付渠道

- **GitHub（本仓库）**：源码、实验脚本、随机种子、输出文件、日志、图表、数据 CSV
- **uLearning 学生端**：实验报告 PDF、演示视频、答辩 PPT（这三项不进入本仓库）
