"""生成 3-5 分钟离线演示讲解视频（无配音，带逐页字幕与进度条）。

用法: python scripts/make_demo_video.py
产物: 演示视频_罗振华_2025404030222.mp4
"""
import os
import time

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "演示视频_罗振华_2025404030222.mp4")
W, H = 1280, 720
FPS = 8
SEC_PER_SLIDE = 20

BLUE = (30, 79, 168)
DARK = (14, 63, 140)
LIGHT = (232, 239, 248)
TEXT = (26, 34, 48)
MUTED = (74, 85, 104)
WHITE = (255, 255, 255)
RED = (217, 83, 79)

SLIDES = [
    ("人工智能课程综合项目实验报告", ["面向校园社群的大模型推荐与内容审核平台设计与优化", "罗振华 · 2025404030222 · 计科1班", "单人一组（与任务书两人要求不一致，已说明）"]),
    ("目录", ["01 项目概述与分工", "02 系统架构与数据特征", "03 超参数验证", "04 推荐与大模型模块改造", "05 性能优化与可解释性", "06 缺陷修正、偏差与结论"]),
    ("项目概述", ["在教师基线工程上完成算法实验、推荐与审核模块改造。", "数据生成 → 有监督/聚类 → 推荐 → 大模型审核 → Web 四页面闭环。", "全部数据由 seed=20260101 合成，默认 mock 后端无网络可演示。"]),
    ("系统架构", ["数据层：gen_data.py / data.py", "算法层：supervised / cluster / recommend / llm_client", "服务层：FastAPI 七个接口", "展示层：登录、发布、推荐流、审核记录 + 性能面板"]),
    ("数据与特征工程", ["320 用户 / 60 内容 / 5290 交互 / 971 社交边 / 900 文本", "交互含 5% 误点噪声；文本含 8% 第二标注组噪声", "标注一致率 88.56%，groupB 冲突率 96.05%", "修正周末/晚间语义、补 2-gram、增加噪声过滤矩阵"]),
    ("实验一：超参数验证", ["逻辑回归 48 组网格：lr × epochs × l2", "指标最高组 Macro-F1 0.8999，但 final_loss 1231.7，训练震荡", "最终选 lr=0.05 / l2=0.001，Macro-F1 0.8932，final_loss 1.84", "K-Means 选 k=2，平均轮廓系数 0.1338，业务含义清晰"]),
    ("实验二：推荐算法", ["旧版 SocialMF 在原始矩阵冷启动 P@10=0.01，已复现", "根因：社交正则更新方向写反，把相连用户推远", "修正后冷启动 P@10=0.0269", "叠加群偏好内容先验后达 0.0308"]),
    ("实验三：大模型审核", ["审核结果改为结构化 JSON，含证据跨度、后端、重试、降级字段", "证据回溯由 96/200 提升到 200/200", "Accuracy 0.825、Macro-F1 0.8091 保持不变", "解析失败重试探针 retries=1；网络不可达 degraded=true"]),
    ("实验四：性能与可解释性", ["推荐接口 P95：0.617 ms → 0.058 ms，冷请求加速 10.68 倍", "热缓存近似 0 ms；40 用户批量总耗时 0.849 ms", "每条推荐给出依据类别与分数；每条审核展示证据片段与位置"]),
    ("缺陷修正", ["B1 周末/晚间语义；B2 文本二元特征缺失", "B3 SocialMF 正则方向；B4 推荐候选过滤方向", "B5 证据抽取；B6 重试与降级；B7 降级状态可见", "B8 打分矩阵重复计算；B9 任务书数字差异；B10 收敛曲线缺失"]),
    ("约束偏差", ["实际单人一组，无法提供两人账号交错提交 40 次。", "仓库为单账号真实逐日提交且含分支合并，不伪造第二作者。", "实验报告 PDF、答辩 PPT、演示视频提交 uLearning，不进入仓库。"]),
    ("结论与复现", ["五项必做全部完成，数字均可由脚本、种子和输出文件复现。", "python scripts/gen_data.py --seed 20260101", "python scripts/hyperparam_search.py / recommend_eval.py / llm_eval.py", "python scripts/perf_benchmark.py && python app/main.py", "谢谢，请批评指正"]),
]


def font(size, bold=False):
    paths = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw, text, f, max_w):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def render_slide(idx, title, lines):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 16), fill=BLUE)
    f_title = font(46, True)
    f_body = font(26)
    f_small = font(18)
    d.text((70, 70), title, font=f_title, fill=BLUE)
    d.line((70, 140, W - 70, 140), fill=BLUE, width=2)
    y = 180
    for line in lines:
        for seg in wrap(d, line, f_body, W - 160):
            d.text((80, y), seg, font=f_body, fill=TEXT)
            y += 46
        y += 14
    d.text((70, H - 70), "罗振华 · 2025404030222 · 人工智能课程综合项目", font=f_small, fill=MUTED)
    d.text((W - 130, H - 70), f"{idx+1:02d}/12", font=f_small, fill=BLUE)
    return img


def main():
    writer = imageio_ffmpeg.write_frames(
        OUT, (W, H), fps=FPS, codec="libx264",
        quality=6, output_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
    )
    writer.send(None)
    total_frames = len(SLIDES) * SEC_PER_SLIDE * FPS
    made = 0
    t0 = time.time()
    for si, (title, lines) in enumerate(SLIDES):
        frame = render_slide(si, title, lines)
        for _ in range(SEC_PER_SLIDE * FPS):
            writer.send(frame.tobytes())
            made += 1
    writer.close()
    print(f"video={OUT} frames={made} seconds={made/FPS:.1f} elapsed={time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
