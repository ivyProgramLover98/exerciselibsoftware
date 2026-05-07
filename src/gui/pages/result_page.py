"""结果页：得分展示 + 错题解析"""

import customtkinter as ctk

from ..theme import (
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_SMALL, FONT_OPTION,
    CORNER_RADIUS_LARGE, CORNER_RADIUS_MEDIUM, PAD_MEDIUM, PAD_SMALL, PAD_LARGE,
    BUTTON_HEIGHT, COLOR_CORRECT, COLOR_WRONG, COLOR_PARTIAL,
)
from ..widgets.score_panel import ScorePanel
from ...utils.tracer import trace


class ResultPage(ctk.CTkFrame):
    """
    结果页面。

    显示：得分统计 + 分类答题明细 + 错题解析 + 重新开始按钮 + 返回主页按钮

    回调：
        on_restart(): 重新开始时调用
    """

    def __init__(self, parent, session, results: list, on_restart: callable, **kwargs):
        super().__init__(parent, **kwargs)
        self.session = session
        self.results = results
        self.on_restart = on_restart

        self._build_ui()
        self._populate_results()

    @trace
    def _build_ui(self):
        self.pack(fill="both", expand=True)

        # 滚动容器
        container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=None,
        )
        container.pack(fill="both", expand=True, padx=PAD_LARGE, pady=PAD_LARGE)
        container.configure(height=None)

        # 得分面板
        self._score_panel = ScorePanel(container)
        self._score_panel.pack(fill="x", pady=(0, PAD_LARGE))

        # 切换标签
        self._tab_var = ctk.StringVar(value="wrong")
        tab_frame = ctk.CTkFrame(container, fg_color="transparent")
        tab_frame.pack(fill="x", pady=(0, PAD_MEDIUM))

        for val, label in [
            ("wrong",   "❌ 错题"),
            ("all",     "📋 全部"),
            ("correct", "✅ 正确"),
        ]:
            rb = ctk.CTkRadioButton(
                tab_frame, text=label, variable=self._tab_var,
                value=val, font=FONT_BODY, radiobutton_width=18,
                radiobutton_height=18,
                command=self._on_tab_changed
            )
            rb.pack(side="left", padx=PAD_MEDIUM)

        # 结果列表容器
        self._results_container = ctk.CTkFrame(container, fg_color="transparent")
        self._results_container.pack(fill="both", expand=True)

        # 返回按钮
        self._restart_btn = ctk.CTkButton(
            container,
            text="返回初始界面",
            height=BUTTON_HEIGHT,
            font=FONT_SUBTITLE,
            corner_radius=CORNER_RADIUS_LARGE,
            command=self._on_restart,
        )
        self._restart_btn.pack(fill="x", pady=(PAD_LARGE, 0))

    @trace
    def _on_tab_changed(self):
        self._populate_results()

    @trace
    def _populate_results(self):
        """根据当前标签过滤并显示结果"""
        tab = self._tab_var.get()

        # 清空列表
        for w in self._results_container.winfo_children():
            w.destroy()

        # 过滤
        filtered = []
        for r in self.results:
            if tab == "all":
                filtered.append(r)
            elif tab == "wrong":
                if not r.correct:
                    filtered.append(r)
            else:  # correct
                if r.correct:
                    filtered.append(r)

        if not filtered:
            empty = ctk.CTkLabel(
                self._results_container,
                text="暂无此类记录",
                font=FONT_BODY,
                text_color=("gray50", "gray40"),
            )
            empty.pack(pady=PAD_LARGE)
            return

        for r in filtered:
            self._build_result_card(r)

    @trace
    def _build_result_card(self, result):
        q = result.question

        if result.correct:
            border_color = COLOR_CORRECT
            icon = "✅"
            header_text = f"{q.id}  ·  获得 {result.score_obtained:.0f} / {q.score:.0f} 分"
        elif result.partial:
            border_color = COLOR_PARTIAL
            icon = "⚠️"
            header_text = f"{q.id}  ·  部分正确  {result.score_obtained:.0f} / {q.score:.0f} 分"
        else:
            border_color = COLOR_WRONG
            icon = "❌"
            header_text = f"{q.id}  ·  0 / {q.score:.0f} 分"

        card = ctk.CTkFrame(
            self._results_container,
            corner_radius=CORNER_RADIUS_MEDIUM,
            border_color=border_color,
            border_width=2,
            fg_color=("gray90", "gray15"),
        )
        card.pack(fill="x", pady=PAD_SMALL, ipady=PAD_SMALL)

        # 头部
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=PAD_MEDIUM, pady=(PAD_SMALL, 0))

        icon_lbl = ctk.CTkLabel(header, text=icon, font=("Arial", 16))
        icon_lbl.pack(side="left")

        header_lbl = ctk.CTkLabel(
            header, text=header_text, font=FONT_SMALL, text_color=border_color
        )
        header_lbl.pack(side="left", padx=PAD_SMALL)

        # 题干
        stem_lbl = ctk.CTkLabel(
            card, text=q.stem, font=FONT_BODY, anchor="w",
            wraplength=600, justify="left"
        )
        stem_lbl.pack(fill="x", padx=PAD_MEDIUM, pady=(PAD_SMALL, PAD_SMALL))

        # 答案对比（错题和部分正确）
        if not result.correct:
            user_keys = result.user_answer.split(",") if result.user_answer else []
            user_display = ",".join(k.strip() for k in user_keys if k.strip()) or "(未作答)"
            correct_display = q.answer

            # 用户答案
            answer_frame = ctk.CTkFrame(card, fg_color="transparent")
            answer_frame.pack(fill="x", padx=PAD_MEDIUM, pady=(0, 4))

            ctk.CTkLabel(
                answer_frame,
                text=f"你的答案：{user_display}",
                font=FONT_SMALL,
                text_color=COLOR_WRONG,
            ).pack(side="left")
            ctk.CTkLabel(
                answer_frame,
                text=f"    正确答案：{correct_display}",
                font=FONT_SMALL,
                text_color=COLOR_CORRECT,
            ).pack(side="left")

        # 解析
        if q.explanation:
            sep = ctk.CTkFrame(card, height=1, fg_color=("gray70", "gray30"))
            sep.pack(fill="x", padx=PAD_MEDIUM, pady=(PAD_SMALL, PAD_SMALL))

            ctk.CTkLabel(
                card, text="📝 解析", font=FONT_SMALL,
                text_color=("gray50", "gray40")
            ).pack(anchor="w", padx=PAD_MEDIUM, pady=(0, 2))

            ctk.CTkLabel(
                card, text=q.explanation, font=FONT_OPTION,
                anchor="w", justify="left", wraplength=600,
                text_color=("gray50", "gray40")
            ).pack(fill="x", padx=PAD_MEDIUM, pady=(0, PAD_SMALL))

    @trace
    def _on_restart(self):
        if self.on_restart:
            self.on_restart()
