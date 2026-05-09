"""首页：选题库、选模式、开始答题"""

import os
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from ..theme import (
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_SMALL,
    CORNER_RADIUS_LARGE, PAD_MEDIUM, PAD_LARGE, BUTTON_HEIGHT,PAD_SMALL
)
from ...parser import md_parser
from ...engine.filter import QuizMode
from ...utils.tracer import trace, trace_call


class HomePage(ctk.CTkFrame):
    """
    首页。

    提供题库选择、出题模式、题目数量、反馈模式选择，
    点击"开始答题"后调用 on_start(session) 回调。
    """
    def __init__(self, parent, questions_folder: str, on_start: callable, **kwargs):
        super().__init__(parent, **kwargs)
        self.questions_folder = questions_folder
        self.on_start = on_start

        self._selected_file: str | None = None
        self._all_questions: list = []
        self._warnings: list = []

        self._build_ui()
        self._load_banks()

    @trace
    def _build_ui(self):
        self.pack(fill="both", expand=True)

        # 主容器（居中）
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.grid(row=0, column=0, padx=60, pady=60)

        # 标题
        title = ctk.CTkLabel(
            inner, text="🎓 题库练习", font=FONT_TITLE
        )
        title.pack(pady=(0, PAD_LARGE))

        # ---- 题库目录 ----
        dir_label = ctk.CTkLabel(inner, text="题库目录", font=FONT_BODY)
        dir_label.pack(anchor="w", pady=(PAD_MEDIUM, 4))

        dir_frame = ctk.CTkFrame(inner, fg_color="transparent")
        dir_frame.pack(fill="x", pady=(0, PAD_MEDIUM))

        self._dir_var = ctk.StringVar(value=self.questions_folder)
        self._dir_entry = ctk.CTkEntry(
            dir_frame,
            textvariable=self._dir_var,
            font=FONT_SMALL,
            height=32,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            state="readonly",
        )
        self._dir_entry.pack(side="left", fill="x", expand=True, padx=(0, PAD_SMALL))

        self._browse_btn = ctk.CTkButton(
            dir_frame,
            text="浏览...",
            width=80,
            height=32,
            font=FONT_SMALL,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            command=self._on_browse,
        )
        self._browse_btn.pack(side="right")

        # ---- 题库文件 ----
        bank_label = ctk.CTkLabel(inner, text="题库文件", font=FONT_BODY)
        bank_label.pack(anchor="w", pady=(PAD_MEDIUM, 4))

        bank_frame = ctk.CTkFrame(inner, corner_radius=CORNER_RADIUS_LARGE)
        bank_frame.pack(fill="x", pady=(0, PAD_MEDIUM), ipady=4)

        self._bank_var = ctk.StringVar(value="")
        self._bank_option = ctk.CTkOptionMenu(
            bank_frame,
            variable=self._bank_var,
            values=[""],
            font=FONT_BODY,
            dropdown_font=FONT_BODY,
            height=36,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            command=self._file_selected,
        )
        self._bank_option.pack(fill="x", padx=PAD_MEDIUM, pady=PAD_MEDIUM)

        # ---- 出题模式 ----
        mode_label = ctk.CTkLabel(inner, text="出题模式", font=FONT_BODY)
        mode_label.pack(anchor="w", pady=(PAD_MEDIUM, 4))

        mode_frame = ctk.CTkFrame(inner, fg_color="transparent")
        mode_frame.pack(fill="x", pady=(0, PAD_MEDIUM))

        self._mode_var = ctk.StringVar(value=QuizMode.SEQUENTIAL)
        for mode, label in [
            (QuizMode.SEQUENTIAL, "📋 顺序"),
            (QuizMode.RANDOM,     "🔀 随机"),
        ]:
            rb = ctk.CTkRadioButton(
                mode_frame, text=label, variable=self._mode_var,
                value=mode, font=FONT_BODY, radiobutton_width=18,
                radiobutton_height=18
            )
            rb.pack(side="left", padx=PAD_MEDIUM)

        # ---- 题目数量 ----
        count_label = ctk.CTkLabel(inner, text="题目数量", font=FONT_BODY)
        count_label.pack(anchor="w", pady=(PAD_MEDIUM, 4))

        count_frame = ctk.CTkFrame(inner, fg_color="transparent")
        count_frame.pack(fill="x", pady=(0, PAD_MEDIUM))

        self._count_var = ctk.StringVar(value="all")
        self._count_entry = ctk.CTkEntry(
            count_frame, placeholder_text="全部", font=FONT_BODY,
            height=36, corner_radius=CORNER_RADIUS_LARGE - 2,
            state="disabled", width=120, textvariable=self._count_var
        )
        self._count_entry.pack(side="left", padx=(0, PAD_MEDIUM))

        self._count_all_radio = ctk.CTkRadioButton(
            count_frame, text="全部", variable=self._count_var,
            value="all", font=FONT_BODY, radiobutton_width=18,
            radiobutton_height=18, command=self._on_count_mode_changed
        )
        self._count_all_radio.pack(side="left", padx=(0, PAD_MEDIUM))

        self._count_custom_radio = ctk.CTkRadioButton(
            count_frame, text="自定义：", variable=self._count_var,
            value="custom", font=FONT_BODY, radiobutton_width=18,
            radiobutton_height=18, command=self._on_count_mode_changed
        )
        self._count_custom_radio.pack(side="left")

        # ---- 反馈模式 ----
        feedback_label = ctk.CTkLabel(inner, text="反馈模式", font=FONT_BODY)
        feedback_label.pack(anchor="w", pady=(PAD_MEDIUM, 4))

        self._feedback_var = ctk.StringVar(value="immediate")
        for mode, label in [
            ("immediate", "⚡ 即时反馈"),
            ("delayed",  "📋 延迟反馈"),
        ]:
            rb = ctk.CTkRadioButton(
                inner, text=label, variable=self._feedback_var,
                value=mode, font=FONT_BODY, radiobutton_width=18,
                radiobutton_height=18
            )
            rb.pack(anchor="w", padx=PAD_MEDIUM)

        # ---- 开始按钮 ----
        self._start_btn = ctk.CTkButton(
            inner,
            text="开始答题  ➜",
            height=BUTTON_HEIGHT,
            font=FONT_SUBTITLE,
            corner_radius=CORNER_RADIUS_LARGE,
            command=self._on_start,
        )
        self._start_btn.pack(pady=(PAD_LARGE, 0), fill="x")

    @trace
    def _load_banks(self):
        """加载当前目录下的题库列表"""
        folder = self._dir_var.get()
        try:
            files = md_parser.list_banks(folder)
            if not files:
                self._bank_option.configure(values=["（未找到题库文件）"])
                self._bank_var.set("（未找到题库文件）")
                self._selected_file = None
                return
            names = [str(f.relative_to(folder)) for f in files]
            self._bank_option.configure(values=names)
            self._bank_var.set(names[0])
            self._selected_file = names[0]
        except Exception as e:
            self._bank_option.configure(values=[f"加载失败：{e}"])
            self._selected_file = None

    @trace
    def _on_browse(self):
        """弹出目录选择对话框"""
        folder = filedialog.askdirectory(
            initialdir=self._dir_var.get(),
            title="选择题库目录",
        )
        if folder:
            self._dir_var.set(folder)
            self._load_banks()

    @trace
    def _on_bank_selected(self, value: str):
        self._selected_file = value
        folder = self._dir_var.get()
        file_path = os.path.join(folder, value)
        print(file_path)
        qs, ws = md_parser.parse_file(file_path)
        self._all_questions = qs
        self._warnings = ws

    @trace
    def _file_selected(self, value: str):
        self._selected_file = value



    @trace
    def _on_count_mode_changed(self):
        if self._count_var.get() == "custom":
            self._count_entry.configure(state="normal")
            self._count_entry.focus()
        else:
            self._count_entry.configure(state="disabled")

    @trace
    def _on_start(self):
        if not self._selected_file:
            self._show_error("请先选择一个题库文件")
            return

        self._on_bank_selected(self._selected_file)
        qs = self._all_questions

        if not qs:
            self._show_error("题库中没有可用题目")
            return

        mode = self._mode_var.get()
        count_str = self._count_var.get()
        count = None
        if count_str == "custom":
            try:
                count = int(self._count_entry.get().strip())
            except ValueError:
                self._show_error("题目数量必须是正整数")
                return

        from ...engine.filter import select_questions
        selected = select_questions(qs, mode, count)

        feedback_mode = self._feedback_var.get()

        from ...engine.session import QuizSession
        session = QuizSession(selected, feedback_mode=feedback_mode)

        if self.on_start:
            self.on_start(session)

    @trace
    def _show_error(self, msg: str):
        from tkinter import messagebox
        messagebox.showwarning("提示", msg)
