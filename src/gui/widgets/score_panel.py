"""结果页得分面板"""

import customtkinter as ctk

from ..theme import (
    FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_SMALL,
    CORNER_RADIUS_LARGE, PAD_SMALL, PAD_MEDIUM, PAD_LARGE,
    COLOR_CORRECT, COLOR_WRONG, COLOR_PARTIAL,
)
from ...utils.tracer import trace


class ScorePanel(ctk.CTkFrame):
    """
    结果页得分展示面板。

    显示：得分数字 + 满分 + 正确率 + 统计
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, corner_radius=CORNER_RADIUS_LARGE, **kwargs)
        self._build_ui()

    @trace
    def _build_ui(self):
        self.configure(
            fg_color=("gray90", "gray15"),
        )

        # 标题
        title = ctk.CTkLabel(self, text="本次得分", font=FONT_SUBTITLE)
        title.pack(pady=(PAD_LARGE, PAD_SMALL))

        # 得分数字
        self._score_label = ctk.CTkLabel(
            self, text="0", font=FONT_TITLE
        )
        self._score_label.pack()

        # 满分
        self._max_label = ctk.CTkLabel(
            self, text="满分 0 分", font=FONT_SMALL, text_color=("gray50", "gray40")
        )
        self._max_label.pack()

        # 分隔线
        sep = ctk.CTkFrame(self, height=1, fg_color=("gray70", "gray30"))
        sep.pack(fill="x", padx=PAD_LARGE, pady=PAD_MEDIUM)

        # 统计行
        self._stats_label = ctk.CTkLabel(
            self, text="", font=FONT_BODY, text_color=("gray50", "gray40")
        )
        self._stats_label.pack(pady=(0, PAD_LARGE))

    @trace
    def set_score(self, total: float, maximum: float, results: list):
        """设置分数并更新显示"""
        pct = (total / maximum * 100) if maximum > 0 else 0

        correct_count  = sum(1 for r in results if r.correct)
        partial_count  = sum(1 for r in results if r.partial and not r.correct)
        wrong_count    = sum(1 for r in results if not r.correct and not r.partial)

        # 颜色根据正确率
        if pct >= 80:
            color = COLOR_CORRECT
        elif pct >= 50:
            color = COLOR_PARTIAL
        else:
            color = COLOR_WRONG

        self._score_label.configure(
            text=f"{total:.0f} 分",
            text_color=color,
        )
        self._max_label.configure(text=f"满分 {maximum:.0f} 分  ·  正确率 {pct:.0f}%")
        self._stats_label.configure(
            text=f"答对 {correct_count} 题  ·  部分正确 {partial_count} 题  ·  答错 {wrong_count} 题"
        )
