# -*- coding: utf-8 -*-
"""生成 SortLab 系统架构图（需要 Pillow，仅用于开发/文档）。"""

import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1000
BG = "#08111f"
CARD = "#132238"
CARD_ALT = "#1a2d47"
BORDER = "#2b405d"
TEXT = "#e6eefb"
MUTED = "#93a7c4"
ACCENT = "#38bdf8"
BLUE = "#60a5fa"
GREEN = "#34d399"
AMBER = "#f59e0b"
ROSE = "#fb7185"
VIOLET = "#a78bfa"

FONT_UI = r"C:\Windows\Fonts\msyh.ttc"
FONT_UI_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


fonts = {
    "title": font(FONT_UI_BOLD, 46),
    "subtitle": font(FONT_UI, 20),
    "box_title": font(FONT_UI_BOLD, 23),
    "box_sub": font(FONT_UI, 15),
    "body": font(FONT_UI, 16),
    "body_small": font(FONT_UI, 14),
    "label": font(FONT_UI, 14),
    "label_bold": font(FONT_UI_BOLD, 14),
    "mono_small": font(FONT_MONO, 14),
    "entry": font(FONT_MONO, 20),
}

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# 背景细网格，增加一点技术感
for x in range(0, W, 80):
    d.line([(x, 0), (x, H)], fill="#0b1728", width=1)
for y in range(0, H, 80):
    d.line([(0, y), (W, y)], fill="#0b1728", width=1)

# 标题
d.text((70, 44), "SortLab 系统架构", font=fonts["title"], fill=TEXT)
d.text(
    (72, 110),
    "事件驱动的排序可视化：界面、控制器、算法三者分离",
    font=fonts["subtitle"],
    fill=MUTED,
)


def box(x, y, w, h, accent, title, subtitle, lines, title_font="box_title"):
    d.rounded_rectangle(
        (x, y, x + w, y + h), radius=18, fill=CARD, outline=BORDER, width=2
    )
    d.rounded_rectangle((x + 18, y + 16, x + 26, y + 58), radius=4, fill=accent)
    d.text((x + 40, y + 14), title, font=fonts[title_font], fill=TEXT)
    d.text((x + 40, y + 46), subtitle, font=fonts["box_sub"], fill=MUTED)
    cy = y + 82
    for line in lines:
        d.text((x + 40, cy), line, font=fonts["body"], fill=MUTED)
        cy += 26


def arrow(start, end, color=ACCENT, width=3, head=12, double=False):
    """画一条带箭头（或双箭头）的直线。"""
    x1, y1 = start
    x2, y2 = end
    d.line([start, end], fill=color, width=width)

    def head_at(px, py, tx, ty):
        angle = math.atan2(ty - py, tx - px)
        left = angle + math.radians(155)
        right = angle - math.radians(155)
        p1 = (px + head * math.cos(left), py + head * math.sin(left))
        p2 = (px + head * math.cos(right), py + head * math.sin(right))
        d.polygon([(px, py), p1, p2], fill=color)

    head_at(x2, y2, x1, y1)
    if double:
        head_at(x1, y1, x2, y2)


def label(x, y, text, color=TEXT, bg=BG, anchor="mm"):
    bbox = d.textbbox((0, 0), text, font=fonts["label"])
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    if anchor == "mm":
        d.rounded_rectangle(
            (x - tw / 2 - 8, y - th / 2 - 5, x + tw / 2 + 8, y + th / 2 + 5),
            radius=6,
            fill=bg,
        )
        d.text((x, y), text, font=fonts["label"], fill=color, anchor="mm")


# 入口
d.rounded_rectangle((80, 180, 500, 250), radius=16, fill=CARD_ALT, outline=BORDER, width=2)
d.text((110, 198), "入口", font=fonts["label_bold"], fill=ACCENT)
d.text((170, 195), "main.py  /  python -m sortlab", font=fonts["entry"], fill=TEXT)

# 主模块
box(
    80, 300, 420, 250, BLUE,
    "ui.py", "Tkinter 界面",
    ["控制栏 / 柱状图", "侧边栏 / 状态栏", "按钮点击 → 调用控制器", "只负责绘制，不排序"],
)
box(
    590, 300, 420, 250, GREEN,
    "controller.py", "SortController 状态机",
    ["消费事件并计数", "维护高亮 / 基准 / 已就位", "维护当前伪代码行", "不依赖 Tkinter，可单测"],
)
box(
    1100, 300, 420, 250, AMBER,
    "algorithms.py", "6 个排序生成器",
    ["冒泡 / 选择 / 插入", "快速 / 归并 / 堆", "先修改数组，再 yield", "可独立运行与测试"],
)

# 底部模块
box(
    80, 670, 300, 150, VIOLET,
    "theme.py", "配色与字体",
    ["深色主题", "统一颜色常量"],
)
box(
    500, 670, 400, 150, ROSE,
    "events.py", "事件模型",
    ["Compare / Swap / SetValue", "MarkSorted / Pivot", "CodeLine / Done"],
)
box(
    1050, 670, 470, 150, ACCENT,
    "metadata.py", "算法信息与伪代码",
    ["名称 / 复杂度 / 稳定性", "伪代码行与界面说明"],
)

# 底部测试说明
d.rounded_rectangle((500, 860, 900, 940), radius=14, fill=CARD_ALT, outline=BORDER, width=2)
d.text((524, 876), "tests/", font=font(FONT_UI_BOLD, 18), fill=TEXT)
d.text((524, 904), "算法正确性 + 控制器事件流 · 单元测试", font=fonts["body_small"], fill=MUTED)

# 入口 → UI
arrow((290, 250), (290, 300), ACCENT)
label(360, 275, "启动窗口")

# UI ↔ Controller
arrow((500, 404), (590, 404), BLUE)
label(545, 382, "调用 step()")
arrow((590, 456), (500, 456), GREEN)
label(545, 478, "事件 / 状态")

# Controller ↔ Algorithms
arrow((1010, 404), (1100, 404), GREEN)
label(1055, 382, "next()")
arrow((1100, 456), (1010, 456), AMBER)
label(1055, 478, "yield 事件")

# Algorithms → Events（斜线）
arrow((1310, 550), (820, 670), AMBER)
label(1080, 600, "yield Compare / Swap / SetValue", bg=BG)

# Events → Controller（斜线）
arrow((700, 670), (800, 550), ROSE)
label(700, 600, "控制器消费事件", bg=BG)

# Theme → UI
arrow((230, 670), (230, 550), VIOLET)
label(300, 610, "颜色 / 字体", bg=BG)

# Metadata → Algorithms
arrow((1310, 670), (1310, 550), ACCENT)
label(1400, 610, "算法信息 / 伪代码", bg=BG)

# 说明文字
d.text(
    (70, 956),
    "数据流：UI → Controller → Algorithms → Events → Controller → UI",
    font=fonts["body_small"],
    fill=MUTED,
)

out = r"C:\Users\吴昊\Documents\deepseek-harness\default-workspace\SortLab\docs\images\architecture.png"
img.save(out)
print("saved", out)
