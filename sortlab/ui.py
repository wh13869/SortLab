"""SortLab 的 Tkinter 界面。

界面分为三块：
    1. 顶部：标题与控制栏（算法、数组规模、速度、开始/暂停、单步、重置）；
    2. 中部左侧：柱状图可视化区域；右侧：算法信息、运行统计、伪代码；
    3. 底部：当前操作状态提示。

界面只负责“把控制器的状态画出来”，不参与排序逻辑。
"""

from __future__ import annotations

import argparse
import random
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from . import __version__
from .controller import SortController
from .metadata import ALGORITHM_ORDER, ALGORITHMS
from .theme import (
    ACCENT,
    ACCENT_DARK,
    AMBER,
    BG,
    BLUE,
    BORDER,
    BUTTON_TEXT,
    CANVAS_BG,
    CARD,
    CARD_ALT,
    FONT_MONO,
    FONT_NUM,
    FONT_UI,
    GREEN,
    GRID,
    MUTED,
    PANEL,
    RANGE_BG,
    ROSE,
    TEXT,
    VIOLET,
    YELLOW,
)

APP_TITLE = "SortLab · 排序算法可视化演示器"
WINDOW_WIDTH = 1260
WINDOW_HEIGHT = 800
WINDOW_X = 80
WINDOW_Y = 60
MIN_WIDTH = 1120
MIN_HEIGHT = 720

DEFAULT_ARRAY_SIZE = 20
MIN_ARRAY_SIZE = 8
MAX_ARRAY_SIZE = 60
DEFAULT_SPEED = 70


class SortLabApp:
    """SortLab 主窗口。"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{WINDOW_X}+{WINDOW_Y}")
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # 运行状态
        self.algorithm_key = ALGORITHM_ORDER[0]
        self.array_size = DEFAULT_ARRAY_SIZE
        self.speed = DEFAULT_SPEED
        self.state = "idle"  # idle / running / paused / completed
        self.after_id: str | None = None
        self._ready = False
        self._loading = False

        # 所有 StringVar / IntVar 都在创建控件前准备好
        self.algorithm_var = tk.StringVar(value=self._display_name(self.algorithm_key))
        self.size_var = tk.IntVar(value=self.array_size)
        self.speed_var = tk.IntVar(value=self.speed)

        self.comparisons_var = tk.StringVar(value="0")
        self.moves_var = tk.StringVar(value="0")
        self.steps_var = tk.StringVar(value="0")
        self.sorted_var = tk.StringVar(value="已就位  0 / 0")

        self.algo_name_var = tk.StringVar(value="")
        self.algo_en_var = tk.StringVar(value="")
        self.algo_complexity_var = tk.StringVar(value="")
        self.algo_desc_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="准备开始。")

        self._display_names = [self._display_name(key) for key in ALGORITHM_ORDER]
        self.algorithm_order = list(ALGORITHM_ORDER)

        self._setup_style()
        self._legend_font = tkfont.Font(family=FONT_UI, size=8)

        self._build_ui()

        # 初始化数组与控制器
        self.initial_array = self._generate_array(self.array_size)
        self.controller = SortController(self.initial_array, self.algorithm_key)
        self._load_algorithm_info()
        self._refresh_all()
        self._set_state("idle")
        self._ready = True

    # ------------------------------------------------------------------
    # 基础工具
    # ------------------------------------------------------------------
    def _display_name(self, key: str) -> str:
        info = ALGORITHMS[key]
        return f"{info.name}  {info.english_name}"

    def _generate_array(self, size: int, seed: int | None = None) -> list[int]:
        """生成一组互不相同的柱状图数据（5~99）。"""

        size = max(MIN_ARRAY_SIZE, min(MAX_ARRAY_SIZE, int(size)))
        rng = random.Random(seed) if seed is not None else random
        return rng.sample(range(5, 100), size)

    def _setup_style(self) -> None:
        """配置 ttk 控件的深色风格。"""

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "SortLab.TCombobox",
            fieldbackground=CARD_ALT,
            background=CARD_ALT,
            foreground=TEXT,
            arrowcolor=TEXT,
            bordercolor=BORDER,
            lightcolor=CARD_ALT,
            darkcolor=CARD_ALT,
            padding=6,
        )
        style.map(
            "SortLab.TCombobox",
            fieldbackground=[("readonly", CARD_ALT)],
            foreground=[("readonly", TEXT)],
            selectbackground=[("readonly", CARD_ALT)],
            selectforeground=[("readonly", TEXT)],
        )
        style.configure(
            "SortLab.Horizontal.TScale",
            background=CARD,
            troughcolor=CARD_ALT,
            bordercolor=CARD,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
            sliderrelief="flat",
        )
        style.configure(
            "SortLab.Vertical.TScrollbar",
            background=CARD_ALT,
            troughcolor=CARD,
            bordercolor=CARD,
            arrowcolor=MUTED,
            darkcolor=CARD_ALT,
            lightcolor=CARD_ALT,
            relief="flat",
        )
        style.map("SortLab.Vertical.TScrollbar", background=[("active", BORDER)])

        self.root.option_add("*TCombobox*Listbox.background", CARD_ALT)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", BUTTON_TEXT)

    def _make_label(self, parent: tk.Misc, text: str, **kwargs) -> tk.Label:
        options = dict(bg=BG, fg=TEXT, font=(FONT_UI, 9))
        options.update(kwargs)
        return tk.Label(parent, text=text, **options)

    def _make_button(self, parent: tk.Misc, text: str, command, primary: bool = False) -> tk.Button:
        bg = ACCENT if primary else CARD_ALT
        fg = BUTTON_TEXT if primary else TEXT
        active_bg = "#7dd3fc" if primary else BORDER
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=fg,
            disabledforeground="#64748b",
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=14,
            pady=6,
            font=(FONT_UI, 9, "bold"),
            cursor="hand2",
        )

    # ------------------------------------------------------------------
    # 界面构建
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        self._build_header()
        self._build_controls()
        self._build_main()
        self._build_status_bar()

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(16, 8))

        tk.Label(
            header,
            text="CS INTRO · SORTING VISUALIZER",
            bg=BG,
            fg=ACCENT,
            font=(FONT_UI, 9, "bold"),
        ).pack(anchor="w")

        title_row = tk.Frame(header, bg=BG)
        title_row.pack(fill="x", pady=(2, 0))
        tk.Label(
            title_row,
            text="SortLab",
            bg=BG,
            fg=TEXT,
            font=(FONT_UI, 25, "bold"),
        ).pack(side="left")
        tk.Label(
            title_row,
            text=f"v{__version__}",
            bg=BG,
            fg=ACCENT,
            font=(FONT_NUM, 9),
        ).pack(side="left", anchor="s", padx=(8, 0), pady=(0, 4))

        tk.Label(
            header,
            text="六种经典排序算法的动态可视化演示器",
            bg=BG,
            fg=MUTED,
            font=(FONT_UI, 10),
        ).pack(anchor="w")

    def _build_controls(self) -> None:
        bar = tk.Frame(
            self.root,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        bar.pack(fill="x", padx=24, pady=(0, 12))

        # 算法选择
        algo_group = tk.Frame(bar, bg=CARD)
        algo_group.pack(side="left", padx=(14, 18), pady=10)
        self._make_label(algo_group, "算法", bg=CARD, fg=MUTED).pack(side="left", padx=(0, 6))
        self.algorithm_combo = ttk.Combobox(
            algo_group,
            textvariable=self.algorithm_var,
            values=self._display_names,
            state="readonly",
            width=25,
            style="SortLab.TCombobox",
            font=(FONT_UI, 9),
        )
        self.algorithm_combo.pack(side="left")
        self.algorithm_combo.current(0)
        self.algorithm_combo.bind("<<ComboboxSelected>>", self._on_algorithm_selected)

        # 数组规模
        size_group = tk.Frame(bar, bg=CARD)
        size_group.pack(side="left", padx=(0, 18), pady=10)
        self._make_label(size_group, "数组规模", bg=CARD, fg=MUTED).pack(side="left", padx=(0, 6))
        self.size_scale = ttk.Scale(
            size_group,
            from_=MIN_ARRAY_SIZE,
            to=MAX_ARRAY_SIZE,
            variable=self.size_var,
            command=self._on_size_change,
            orient="horizontal",
            length=125,
            style="SortLab.Horizontal.TScale",
        )
        self.size_scale.pack(side="left")
        tk.Label(
            size_group,
            textvariable=self.size_var,
            bg=CARD,
            fg=TEXT,
            font=(FONT_NUM, 9),
            width=3,
            anchor="w",
        ).pack(side="left", padx=(6, 0))

        # 速度
        speed_group = tk.Frame(bar, bg=CARD)
        speed_group.pack(side="left", padx=(0, 18), pady=10)
        self._make_label(speed_group, "速度", bg=CARD, fg=MUTED).pack(side="left", padx=(0, 6))
        self.speed_scale = ttk.Scale(
            speed_group,
            from_=1,
            to=100,
            variable=self.speed_var,
            command=self._on_speed_change,
            orient="horizontal",
            length=125,
            style="SortLab.Horizontal.TScale",
        )
        self.speed_scale.pack(side="left")
        tk.Label(
            speed_group,
            textvariable=self.speed_var,
            bg=CARD,
            fg=TEXT,
            font=(FONT_NUM, 9),
            width=3,
            anchor="w",
        ).pack(side="left", padx=(6, 0))

        # 操作按钮
        button_group = tk.Frame(bar, bg=CARD)
        button_group.pack(side="right", padx=(0, 10), pady=10)
        self.random_button = self._make_button(button_group, "随机数组", self._randomize)
        self.random_button.pack(side="left", padx=(0, 7))
        self.start_button = self._make_button(button_group, "开始", self._toggle_start, primary=True)
        self.start_button.pack(side="left", padx=(0, 7))
        self.step_button = self._make_button(button_group, "单步", self._step_once)
        self.step_button.pack(side="left", padx=(0, 7))
        self.reset_button = self._make_button(button_group, "重置", self._reset_run)
        self.reset_button.pack(side="left")

    def _build_main(self) -> None:
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=24)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=0, minsize=392)
        main.rowconfigure(0, weight=1)

        # 左侧：柱状图
        canvas_card = tk.Frame(
            main,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        canvas_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        canvas_card.rowconfigure(1, weight=1)
        canvas_card.columnconfigure(0, weight=1)

        canvas_header = tk.Frame(canvas_card, bg=CARD)
        canvas_header.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 4))
        tk.Label(
            canvas_header,
            text="数组状态",
            bg=CARD,
            fg=TEXT,
            font=(FONT_UI, 11, "bold"),
        ).pack(side="left")
        tk.Label(
            canvas_header,
            text="柱高表示元素大小",
            bg=CARD,
            fg=MUTED,
            font=(FONT_UI, 9),
        ).pack(side="right")

        self.canvas = tk.Canvas(canvas_card, bg=CANVAS_BG, highlightthickness=0, bd=0)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # 右侧：信息和伪代码
        sidebar = tk.Frame(main, bg=BG)
        sidebar.grid(row=0, column=1, sticky="nsew")
        self._build_algorithm_card(sidebar)
        self._build_stats_card(sidebar)
        self._build_code_card(sidebar)

    def _build_algorithm_card(self, parent: tk.Misc) -> None:
        card = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", pady=(0, 10))
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=14, pady=(10, 10))

        tk.Label(
            inner,
            text="算法信息",
            bg=CARD,
            fg=ACCENT,
            font=(FONT_UI, 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            inner,
            textvariable=self.algo_name_var,
            bg=CARD,
            fg=TEXT,
            font=(FONT_UI, 15, "bold"),
        ).pack(anchor="w", pady=(3, 0))
        tk.Label(
            inner,
            textvariable=self.algo_en_var,
            bg=CARD,
            fg=MUTED,
            font=(FONT_UI, 9),
        ).pack(anchor="w")
        tk.Label(
            inner,
            textvariable=self.algo_complexity_var,
            bg=CARD,
            fg=TEXT,
            font=(FONT_UI, 9),
            justify="left",
            anchor="w",
        ).pack(fill="x", anchor="w", pady=(8, 0))
        tk.Label(
            inner,
            textvariable=self.algo_desc_var,
            bg=CARD,
            fg=MUTED,
            font=(FONT_UI, 9),
            justify="left",
            anchor="w",
            wraplength=340,
        ).pack(fill="x", anchor="w", pady=(5, 0))

    def _build_stats_card(self, parent: tk.Misc) -> None:
        card = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", pady=(0, 10))
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=14, pady=(10, 10))

        tk.Label(
            inner,
            text="运行统计",
            bg=CARD,
            fg=ACCENT,
            font=(FONT_UI, 9, "bold"),
        ).pack(anchor="w")

        row = tk.Frame(inner, bg=CARD)
        row.pack(fill="x", pady=(4, 0))
        for col, (var, caption) in enumerate(
            (
                (self.comparisons_var, "比较次数"),
                (self.moves_var, "移动次数"),
                (self.steps_var, "操作步数"),
            )
        ):
            row.columnconfigure(col, weight=1)
            cell = tk.Frame(row, bg=CARD)
            cell.grid(row=0, column=col, sticky="w")
            tk.Label(
                cell,
                textvariable=var,
                bg=CARD,
                fg=TEXT,
                font=(FONT_NUM, 18, "bold"),
            ).pack(anchor="w")
            tk.Label(
                cell,
                text=caption,
                bg=CARD,
                fg=MUTED,
                font=(FONT_UI, 8),
            ).pack(anchor="w")

        tk.Label(
            inner,
            textvariable=self.sorted_var,
            bg=CARD,
            fg=MUTED,
            font=(FONT_UI, 8),
        ).pack(anchor="w", pady=(4, 0))

    def _build_code_card(self, parent: tk.Misc) -> None:
        card = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="both", expand=True)
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="both", expand=True, padx=14, pady=(10, 10))

        tk.Label(
            inner,
            text="伪代码",
            bg=CARD,
            fg=ACCENT,
            font=(FONT_UI, 9, "bold"),
        ).pack(anchor="w")

        code_frame = tk.Frame(inner, bg=CARD)
        code_frame.pack(fill="both", expand=True, pady=(6, 0))

        self.code_text = tk.Text(
            code_frame,
            width=40,
            height=9,
            wrap="word",
            bg=CANVAS_BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            font=(FONT_MONO, 10),
            padx=8,
            pady=6,
            state="disabled",
        )
        self.code_text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            code_frame,
            orient="vertical",
            command=self.code_text.yview,
            style="SortLab.Vertical.TScrollbar",
        )
        scrollbar.pack(side="right", fill="y")
        self.code_text.configure(yscrollcommand=scrollbar.set)

        self.code_text.tag_configure("lineno", foreground="#64748b")
        self.code_text.tag_configure("code", foreground="#cbd5e1")
        self.code_text.tag_configure("current", background="#1e3a5f")

    def _build_status_bar(self) -> None:
        bar = tk.Frame(
            self.root,
            bg=CARD,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        bar.pack(fill="x", padx=24, pady=(10, 14))
        tk.Label(
            bar,
            text="当前操作",
            bg=CARD,
            fg=ACCENT,
            font=(FONT_UI, 9, "bold"),
            padx=10,
        ).pack(side="left")
        tk.Label(
            bar,
            textvariable=self.status_var,
            bg=CARD,
            fg=TEXT,
            font=(FONT_UI, 9),
            anchor="w",
        ).pack(side="left", fill="x", expand=True, padx=(0, 10), pady=8)

    # ------------------------------------------------------------------
    # 画布绘制
    # ------------------------------------------------------------------
    def _on_canvas_configure(self, _event=None) -> None:
        if hasattr(self, "controller"):
            self._refresh_canvas()

    def _bar_color(self, index: int) -> str:
        controller = self.controller
        if index in controller.sorted_indices:
            return GREEN
        if controller.pivot_index == index:
            return YELLOW
        if controller.min_index == index:
            return VIOLET
        if controller.highlight is not None and index in controller.highlight:
            if controller.highlight_kind == "compare":
                return ROSE
            if controller.highlight_kind in ("swap", "write"):
                return AMBER
        return BLUE

    def _draw_legend(self) -> None:
        items = (
            (BLUE, "未排序"),
            (ROSE, "比较"),
            (AMBER, "交换/写入"),
            (GREEN, "已就位"),
            (YELLOW, "基准"),
            (VIOLET, "当前最小"),
        )
        x = 18
        y = 16
        for color, label in items:
            self.canvas.create_rectangle(x, y, x + 12, y + 12, fill=color, outline="")
            self.canvas.create_text(
                x + 18,
                y + 6,
                text=label,
                anchor="w",
                fill=MUTED,
                font=(FONT_UI, 8),
            )
            x += 18 + self._legend_font.measure(label) + 16

    def _refresh_canvas(self) -> None:
        if not hasattr(self, "canvas") or not hasattr(self, "controller"):
            return
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if width < 40 or height < 40:
            return

        self._draw_legend()

        controller = self.controller
        array = controller.array
        n = len(array)
        if n == 0:
            self.canvas.create_text(
                width / 2,
                height / 2,
                text="没有数据",
                fill=MUTED,
                font=(FONT_UI, 12),
            )
            return

        left = 16
        right = 16
        top = 50
        bottom = 16
        chart_w = max(1, width - left - right)
        chart_h = max(1, height - top - bottom)

        # 活动区间背景
        if controller.active_range is not None:
            l_idx, r_idx = controller.active_range
            l_idx = max(0, min(l_idx, n - 1))
            r_idx = max(0, min(r_idx, n - 1))
            if l_idx <= r_idx:
                slot0 = chart_w / n
                self.canvas.create_rectangle(
                    left + l_idx * slot0,
                    top,
                    left + (r_idx + 1) * slot0,
                    top + chart_h,
                    fill=RANGE_BG,
                    outline="",
                )

        # 网格线
        for frac in (0.25, 0.5, 0.75):
            y = top + chart_h * (1.0 - frac)
            self.canvas.create_line(
                left,
                y,
                left + chart_w,
                y,
                fill=GRID,
                dash=(3, 5),
            )

        # 柱状图
        slot = chart_w / n
        gap = max(2.0, min(5.0, slot * 0.22))
        bar_w = max(1.0, slot - gap)
        baseline = top + chart_h
        max_value = 100.0

        for i, value in enumerate(array):
            x0 = left + i * slot + gap / 2
            x1 = x0 + bar_w
            bar_h = chart_h * value / max_value
            y0 = baseline - bar_h
            self.canvas.create_rectangle(
                x0,
                y0,
                x1,
                baseline,
                fill=self._bar_color(i),
                outline="",
            )
            if n <= 26:
                self.canvas.create_text(
                    (x0 + x1) / 2,
                    y0 - 8,
                    text=str(value),
                    fill=TEXT,
                    font=(FONT_NUM, 8),
                )

        self.canvas.create_line(left, baseline, left + chart_w, baseline, fill=BORDER)

    # ------------------------------------------------------------------
    # 数据与状态刷新
    # ------------------------------------------------------------------
    def _load_algorithm_info(self) -> None:
        info = ALGORITHMS[self.algorithm_key]
        self.algo_name_var.set(f"{info.name}  ·  {info.english_name}")
        self.algo_en_var.set(
            f"最好 {info.best}    平均 {info.average}    最坏 {info.worst}"
        )
        self.algo_complexity_var.set(
            f"空间复杂度  {info.space}        稳定性  {'稳定' if info.stable else '不稳定'}"
        )
        self.algo_desc_var.set(info.description)
        self._load_pseudocode()
        self._highlight_code_line()

    def _load_pseudocode(self) -> None:
        info = ALGORITHMS[self.algorithm_key]
        self.code_text.configure(state="normal")
        self.code_text.delete("1.0", "end")
        for i, line in enumerate(info.pseudocode, start=1):
            self.code_text.insert("end", f"{i:>2}  ", ("lineno",))
            self.code_text.insert("end", f"{line}\n", ("code",))
        self.code_text.configure(state="disabled")

    def _highlight_code_line(self) -> None:
        self.code_text.configure(state="normal")
        self.code_text.tag_remove("current", "1.0", "end")
        line = self.controller.current_line
        if line is not None:
            line_no = line + 1
            try:
                self.code_text.tag_add("current", f"{line_no}.0", f"{line_no}.end")
                self.code_text.see(f"{line_no}.0")
            except tk.TclError:
                pass
        self.code_text.configure(state="disabled")

    def _update_stats(self) -> None:
        self.comparisons_var.set(str(self.controller.comparisons))
        self.moves_var.set(str(self.controller.moves))
        self.steps_var.set(str(self.controller.steps))
        self.sorted_var.set(
            f"已就位  {self.controller.sorted_count} / {self.controller.n}"
        )

    def _refresh_all(self) -> None:
        self._refresh_canvas()
        self._update_stats()
        self._highlight_code_line()
        self.status_var.set(self.controller.status)

    def _set_state(self, state: str) -> None:
        """根据运行状态更新按钮文字和控件可用性。"""

        self.state = state
        start_text = {
            "idle": "开始",
            "running": "暂停",
            "paused": "继续",
            "completed": "重新开始",
        }[state]
        self.start_button.configure(text=start_text)

        config_enabled = state in ("idle", "completed")
        self.algorithm_combo.configure(state="readonly" if config_enabled else "disabled")
        self.size_scale.configure(state="normal" if config_enabled else "disabled")
        self.random_button.configure(state="normal" if config_enabled else "disabled")

    def _initialize_controller(self) -> None:
        """用当前数组和算法重新建立控制器。"""

        self._cancel_animation()
        self.controller = SortController(self.initial_array, self.algorithm_key)
        self._refresh_all()

    # ------------------------------------------------------------------
    # 回调
    # ------------------------------------------------------------------
    def _on_algorithm_selected(self, _event=None) -> None:
        if not self._ready:
            return
        if self.state not in ("idle", "completed"):
            return
        selected = self.algorithm_var.get()
        try:
            index = self._display_names.index(selected)
        except ValueError:
            return
        self.algorithm_key = self.algorithm_order[index]
        self._initialize_controller()
        self._load_algorithm_info()
        self._set_state("idle")
        self._refresh_all()

    def _on_size_change(self, value: str) -> None:
        if not self._ready or self._loading:
            return
        if self.state not in ("idle", "completed"):
            return
        self.array_size = max(MIN_ARRAY_SIZE, min(MAX_ARRAY_SIZE, int(float(value))))
        self.initial_array = self._generate_array(self.array_size)
        self._initialize_controller()
        self._set_state("idle")

    def _on_speed_change(self, value: str) -> None:
        if not self._ready or self._loading:
            return
        self.speed = max(1, min(100, int(float(value))))

    def _toggle_start(self) -> None:
        if self.state == "idle":
            self._initialize_controller()
            self._set_state("running")
            self._schedule_next()
        elif self.state == "running":
            self._cancel_animation()
            self._set_state("paused")
        elif self.state == "paused":
            self._set_state("running")
            self._schedule_next()
        elif self.state == "completed":
            self._initialize_controller()
            self._set_state("running")
            self._schedule_next()

    def _step_once(self) -> None:
        if self.state == "running":
            self._cancel_animation()
            self._set_state("paused")
        elif self.state == "completed":
            self._initialize_controller()
            self._set_state("paused")
        elif self.state == "idle":
            self._initialize_controller()
            self._set_state("paused")
        self._advance_one()

    def _advance_one(self) -> None:
        event = self.controller.step()
        if event is None:
            return
        self._refresh_all()
        if self.controller.done:
            self._cancel_animation()
            self._set_state("completed")

    def _schedule_next(self) -> None:
        self._cancel_animation()
        self.after_id = self.root.after(self._delay_ms(), self._tick)

    def _tick(self) -> None:
        if self.state != "running":
            return
        self._advance_one()
        if self.state == "running":
            self._schedule_next()

    def _delay_ms(self) -> int:
        # 速度 1 约 220ms/步，速度 100 约 1ms/步。
        return max(1, int(220 * (1.0 - (self.speed - 1) / 99.0)))

    def _cancel_animation(self) -> None:
        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None

    def _randomize(self) -> None:
        if self.state not in ("idle", "completed"):
            return
        self.initial_array = self._generate_array(self.array_size)
        self._initialize_controller()
        self._set_state("idle")

    def _reset_run(self) -> None:
        self._cancel_animation()
        self.controller = SortController(self.initial_array, self.algorithm_key)
        self._refresh_all()
        self._set_state("idle")

    def _on_close(self) -> None:
        self._cancel_animation()
        self.root.destroy()

    # ------------------------------------------------------------------
    # 演示模式
    # ------------------------------------------------------------------
    def load_demo(self, algorithm_key: str, size: int, seed: int, steps: int) -> None:
        """给截图/课堂演示使用：预先生成指定算法的中间状态。"""

        self._cancel_animation()
        self._loading = True
        try:
            if algorithm_key not in ALGORITHMS:
                algorithm_key = "quick"
            self.algorithm_key = algorithm_key
            self.algorithm_var.set(self._display_name(algorithm_key))
            self.algorithm_combo.current(self.algorithm_order.index(algorithm_key))
            self.array_size = max(MIN_ARRAY_SIZE, min(MAX_ARRAY_SIZE, int(size)))
            self.size_var.set(self.array_size)
            self.initial_array = self._generate_array(self.array_size, seed=seed)
            self.controller = SortController(self.initial_array, self.algorithm_key)
        finally:
            self._loading = False

        self._load_algorithm_info()
        for _ in range(max(0, int(steps))):
            if self.controller.done:
                break
            self.controller.step()
        self._refresh_all()
        self._set_state("completed" if self.controller.done else "paused")


def main(argv: list[str] | None = None) -> None:
    """命令行入口。"""

    parser = argparse.ArgumentParser(description="SortLab 排序算法可视化演示器")
    parser.add_argument("--demo", action="store_true", help="演示模式：预先生成指定算法的中间状态")
    parser.add_argument(
        "--algorithm",
        default="quick",
        choices=list(ALGORITHMS.keys()),
        help="演示模式使用的算法",
    )
    parser.add_argument("--size", type=int, default=24, help="演示模式数组规模（8-60）")
    parser.add_argument("--seed", type=int, default=42, help="演示模式随机种子")
    parser.add_argument("--steps", type=int, default=60, help="演示模式预先推进的操作步数")
    parser.add_argument("--topmost", action="store_true", help="窗口置顶，便于截图")
    args = parser.parse_args(argv)

    root = tk.Tk()
    app = SortLabApp(root)
    if args.topmost:
        root.attributes("-topmost", True)
    if args.demo:
        app.load_demo(args.algorithm, args.size, args.seed, args.steps)
    root.mainloop()


if __name__ == "__main__":
    main()
