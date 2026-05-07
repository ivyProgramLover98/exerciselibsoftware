"""右侧题号导航面板"""

import customtkinter as ctk

from ..theme import (
    FONT_SMALL, FONT_BODY, CORNER_RADIUS_MEDIUM, PAD_MEDIUM,
    NAV_BTN_SIZE, COLOR_CORRECT, COLOR_WRONG, COLOR_UNANSWERED,
    COLOR_SELECTED, COLOR_ANSWERED,
)
from ...engine.session import AnswerStatus
from ...utils.tracer import trace


class NavPanel(ctk.CTkFrame):
    """
    右侧题号导航面板。

    Attributes:
        feedback_mode: "immediate" | "delayed"，控制图例和颜色语义
        on_navigate: (index: int) -> None
        on_finish: () -> None
    """

    def __init__(self, parent, total: int, feedback_mode: str = "immediate", **kwargs):
        super().__init__(parent, corner_radius=CORNER_RADIUS_MEDIUM, **kwargs)

        self.total = total
        self.feedback_mode = feedback_mode
        self._statuses: list[str] = [AnswerStatus.UNANSWERED] * total
        self._current = 0
        self._nav_buttons: list[ctk.CTkButton] = []
        self._finish_btn: ctk.CTkButton | None = None

        self.on_navigate: callable | None = None
        self.on_finish: callable | None = None

        self._build_ui()

    @trace
    def _build_ui(self):
        # 标题
        title = ctk.CTkLabel(self, text="题目导航", font=FONT_BODY)
        title.pack(pady=(PAD_MEDIUM, PAD_MEDIUM))

        # 题号网格（可滚动，固定高度，题目很多时不撑破屏幕）
        cols = 5
        grid_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", height=240, scrollbar_button_color=None
        )
        grid_frame.pack(fill="x", padx=PAD_MEDIUM)

        for i in range(self.total):
            btn = ctk.CTkButton(
                grid_frame,
                text=str(i + 1),
                width=NAV_BTN_SIZE,
                height=NAV_BTN_SIZE,
                font=FONT_SMALL,
                corner_radius=6,
                fg_color=("gray80", "gray30"),
                text_color=("gray20", "gray90"),
                hover=False,
                command=lambda idx=i: self._handle_click(idx),
            )
            row, col = divmod(i, cols)
            btn.grid(row=row, column=col, padx=3, pady=3)
            self._nav_buttons.append(btn)

        # 图例（根据反馈模式动态生成）
        self._legend_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._legend_frame.pack(pady=PAD_MEDIUM, padx=PAD_MEDIUM, fill="x")
        self._build_legend()

        # 结束答题按钮
        self._finish_btn = ctk.CTkButton(
            self,
            text="结束答题",
            height=36,
            font=FONT_BODY,
            fg_color=("gray70", "gray30"),
            text_color=("gray20", "gray90"),
            corner_radius=8,
            hover=True,
            command=self._handle_finish,
        )
        self._finish_btn.pack(pady=PAD_MEDIUM, padx=PAD_MEDIUM, fill="x")

    @trace
    def _build_legend(self):
        """根据反馈模式构建图例"""
        for w in self._legend_frame.winfo_children():
            w.destroy()

        if self.feedback_mode == "immediate":
            items = [
                (COLOR_SELECTED,  "■", "当前题目"),
                (COLOR_CORRECT,  "■", "回答正确"),
                (COLOR_WRONG,    "■", "回答错误"),
                (COLOR_UNANSWERED, "□", "未作答"),
            ]
        else:
            items = [
                (COLOR_SELECTED,  "■", "当前题目"),
                (COLOR_ANSWERED,  "■", "已作答"),
                (COLOR_UNANSWERED, "□", "未作答"),
            ]

        for color, sym, label in items:
            row = ctk.CTkFrame(self._legend_frame, fg_color="transparent")
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(
                row, text=sym, font=FONT_SMALL, text_color=color, width=14
            ).pack(side="left")
            ctk.CTkLabel(
                row, text=label, font=FONT_SMALL,
                text_color=("gray60", "gray40")
            ).pack(side="left")

    @trace
    def update_status(self, index: int, status: str):
        """更新指定题目的状态并刷新样式"""
        if 0 <= index < self.total:
            self._statuses[index] = status
            self._refresh_button(index)

    @trace
    def set_current(self, index: int):
        """设置当前题目高亮"""
        old = self._current
        self._current = index
        self._refresh_button(old)
        self._refresh_button(index)

    @trace
    def _refresh_button(self, index: int):
        """根据状态刷新单个题号按钮颜色"""
        if index >= len(self._nav_buttons):
            return
        btn = self._nav_buttons[index]
        status = self._statuses[index]
        is_current = (index == self._current)

        if is_current:
            # 当前题目：最高优先级，蓝色边框高亮
            btn.configure(
                fg_color=COLOR_SELECTED,
                text_color="white",
                border_width=0,
            )
        elif self.feedback_mode == "immediate":
            # 即时反馈模式
            if status == AnswerStatus.CORRECT:
                btn.configure(fg_color=COLOR_CORRECT, text_color="white")
            elif status == AnswerStatus.WRONG:
                btn.configure(fg_color=COLOR_WRONG, text_color="white")
            else:
                btn.configure(fg_color=("gray80", "gray30"), text_color=("gray20", "gray90"))
        else:
            # 延迟反馈模式
            if status == AnswerStatus.ANSWERED:
                btn.configure(fg_color=COLOR_ANSWERED, text_color="white")
            else:
                btn.configure(fg_color=("gray80", "gray30"), text_color=("gray20", "gray90"))

    @trace
    def _forbid_nav(self):
        for btn in self._nav_buttons:
            btn.configure(state='disabled')

    @trace
    def _handle_click(self, index: int):
        if self.on_navigate:
            self.on_navigate(index)

    @trace
    def _handle_finish(self):
        if self.on_finish:
            self.on_finish()
