"""即时反馈面板：显示对错提示 + 解析"""

import customtkinter as ctk

from ...engine.scorer import ScoreResult
from ..theme import (
    FONT_SUBTITLE, FONT_BODY, FONT_SMALL, FONT_OPTION,
    CORNER_RADIUS_MEDIUM, PAD_MEDIUM, PAD_SMALL,
    COLOR_CORRECT, COLOR_WRONG, COLOR_PARTIAL,COLOR_NORMAL
)
from ...utils.tracer import trace


class FeedbackPanel(ctk.CTkFrame):
    """
    即时反馈面板。

    - 正确：绿色边框 + "✅ 回答正确！"
    - 错误：红色边框 + 正确答案对比
    - 部分正确：橙色边框 + 提示信息
    - 延迟模式：不显示此面板（由调用方隐藏）

    整个面板内容包在 CTkScrollableFrame 中，内容超长时可整体滚动。
    解析文字使用 CTkLabel + wraplength，支持长文本换行。
    """

    # 面板内容区最大高度（像素），超出则滚动
    CONTENT_MAX_HEIGHT = 120

    def __init__(self, parent, **kwargs):
        super().__init__(parent, corner_radius=CORNER_RADIUS_MEDIUM, **kwargs)

        self._result: ScoreResult | None = None
        self._build_ui()

    @trace
    def _build_ui(self):
        # 整个内容区：超出 CONTENT_MAX_HEIGHT 则滚动
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=self.CONTENT_MAX_HEIGHT,
            corner_radius=CORNER_RADIUS_MEDIUM,
        )
        self._scroll.pack(fill="both", expand=True)

        # —— 头部区域（对错图标 + 状态文字）——
        self._icon_label = ctk.CTkLabel(
            self._scroll, text="", font=("Arial", 26), anchor="w"
        )
        self._icon_label.pack(anchor="w", padx=PAD_MEDIUM, pady=(PAD_MEDIUM, PAD_SMALL))


        self._answer_label = ctk.CTkLabel(
            self._scroll, text="", font=FONT_SMALL, anchor="w",
            text_color=("gray50", "gray40")
        )
        self._answer_label.pack(anchor="w", padx=PAD_MEDIUM, pady=(0, PAD_SMALL))

        self._divider = ctk.CTkFrame(
            self._scroll, height=1, fg_color=("gray70", "gray30")
        )
        self._divider.pack(fill="x", padx=PAD_MEDIUM, pady=PAD_SMALL)

        # —— 解析区域 ——（初始隐藏）
        self._explain_title = ctk.CTkLabel(
            self._scroll, text="📝 解析", font=FONT_BODY, anchor="w"
        )
        self._explain_title.pack(anchor="w", padx=PAD_MEDIUM)
        self._explain_title.pack_forget()

        self._explain_label = ctk.CTkLabel(
            self._scroll,
            text="",
            font=FONT_OPTION,
            anchor="w",
            justify="left",
            wraplength=960,   # 解析文字宽度限制，超出自动换行
            text_color=("gray50", "gray40"),
        )
        self._explain_label.pack(anchor="w", padx=PAD_MEDIUM, pady=(0, PAD_MEDIUM))
        self._explain_label.pack_forget()

        # 初始隐藏整个面板
        self.pack_forget()

    @trace
    def show(self, result: ScoreResult):
        """显示评分结果"""
        self._result = result
        q = result.question

        if result.correct:
            icon, status_text, fg_color = "✅", "回答正确！", COLOR_CORRECT
            score_text = f"获得 {result.score_obtained:.0f} 分"
            answer_text = ""
        elif result.partial:
            icon, status_text, fg_color = "⚠️", "部分正确！", COLOR_PARTIAL
            score_text = f"获得 {result.score_obtained:.0f} / {q.score:.0f} 分"
            answer_text = f"正确答案：{q.answer}"
        else:
            icon, status_text, fg_color = "❌", "回答错误！", COLOR_WRONG
            score_text = f"获得 0 分"
            answer_text = f"正确答案：{q.answer}"

        self.configure(border_color=fg_color, border_width=2)
        self._icon_label.configure(text=icon+status_text+score_text, text_color=fg_color)


        if answer_text:
            self._answer_label.configure(text=answer_text, text_color=COLOR_NORMAL)
            self._answer_label.pack(anchor="w", padx=PAD_MEDIUM, pady=(0, PAD_SMALL))
        else:
            self._answer_label.pack_forget()

        if q.explanation:
            self._explain_title.pack(anchor="w", padx=PAD_MEDIUM)
            self._explain_label.configure(text=q.explanation, text_color=COLOR_NORMAL)
            self._explain_label.pack(anchor="w", padx=PAD_MEDIUM, pady=(0, PAD_MEDIUM))
        else:
            self._explain_label.pack_forget()
            self._explain_title.pack_forget()

        self.pack(fill="x", pady=(PAD_MEDIUM, 0))

    @trace
    def hide(self):
        """隐藏面板"""
        self.pack_forget()
