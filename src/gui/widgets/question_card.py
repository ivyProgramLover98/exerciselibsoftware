"""题目卡片组件：渲染题干 + 单选/多选选项"""

import customtkinter as ctk

from ...parser.question_model import Question
from ..theme import (
    FONT_BODY, FONT_OPTION, FONT_SMALL,
    CORNER_RADIUS_LARGE, PAD_MEDIUM, PAD_SMALL, OPTION_HEIGHT,
    COLOR_CORRECT, COLOR_WRONG,
)
from ...utils.tracer import trace


class QuestionCard(ctk.CTkFrame):
    """
    题目卡片。

    支持单选（CTkRadioButton）和多选（CTkCheckBox）两种模式。
    题干使用 CTkTextbox（只读模式），支持滚动，长题干不会撑破屏幕。
    提供 `get_selected()` 方法获取当前选中的选项 key。
    提供 `set_correct_hint()` 方法用于显示正确答案提示。
    提供 `lock()` 方法在即时反馈后锁定选择。
    """

    # 题干文本框固定高度（像素），约 3 行，超出则滚动
    STEM_HEIGHT = 68

    def __init__(
        self,
        parent,
        question: Question,
        feedback_mode: str = "immediate",
        is_answered: bool = False,
        **kwargs,
    ):
        super().__init__(parent, corner_radius=CORNER_RADIUS_LARGE, **kwargs)

        self.question = question
        self.feedback_mode = feedback_mode
        self.is_answered = is_answered
        self._selected_keys: set[str] = set()
        self._option_vars: dict[str, ctk.StringVar] = {}
        self._option_buttons: dict[str, ctk.CTkBaseClass] = {}
        self._correct_keys: set[str] = set(question.get_answer_keys())

        self._build_ui()

    @trace
    def _build_ui(self):
        # —— 题干区域：CTkTextbox 只读模式，超出滚动 ——
        stem_frame = ctk.CTkFrame(self, fg_color="transparent")
        stem_frame.pack(fill="x", padx=PAD_MEDIUM, pady=(PAD_MEDIUM, PAD_SMALL))

        # 题型/编号/分值 标签
        type_label = ctk.CTkLabel(
            stem_frame,
            text=f"[{self.question.question_type.value}]  {self.question.id}  {self.question.score}分",
            font=FONT_SMALL,
            anchor="w",
        )
        type_label.pack(anchor="w")

        # 题干文本框（只读，word wrap，自带滚动条）
        self._stem_box = ctk.CTkTextbox(
            stem_frame,
            wrap="word",
            font=FONT_BODY,
            activate_scrollbars=True,
            height=self.STEM_HEIGHT,
        )
        self._stem_box.pack(fill="x", pady=(4, 0))
        self._stem_box.insert("1.0", self.question.stem)
        self._stem_box.configure(state="disabled")

        # —— 选项区域：普通 Frame，一般只有 4 个选项，无需滚动 ——
        options_frame = ctk.CTkFrame(self, fg_color="transparent")
        options_frame.pack(fill="x", padx=PAD_MEDIUM, pady=(0, PAD_MEDIUM))

        for opt in self.question.options:
            self._build_option_row(options_frame, opt)

        # 底部提示（用于显示正确答案对比，初始隐藏）
        self._hint_label = ctk.CTkLabel(
            self,
            text="",
            font=FONT_SMALL,
            anchor="w",
            justify="left",
            text_color=COLOR_WRONG,
        )
        self._hint_label.pack(fill="x", padx=PAD_MEDIUM, pady=(0, PAD_MEDIUM))
        self._hint_label.pack_forget()

    @trace
    def _build_option_row(self, parent, opt):
        """构建单行选项"""
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)

        if self.question.is_multiple:
            # 多选：CTkCheckBox
            var = ctk.StringVar(value="")
            self._option_vars[opt.key] = var

            btn = ctk.CTkCheckBox(
                row,
                text=f"  {opt.key}.  {opt.text}",
                variable=var,
                onvalue=opt.key,
                offvalue="",
                font=FONT_OPTION,
                height=OPTION_HEIGHT,
                checkbox_width=20,
                checkbox_height=20,
                corner_radius=4,
            )
        else:
            # 单选：所有 RadioButton 共用一个 StringVar
            if opt.key == self.question.options[0].key:
                self._single_var = ctk.StringVar(value="")
            var = self._single_var
            self._option_vars[opt.key] = var

            btn = ctk.CTkRadioButton(
                row,
                text=f"  {opt.key}.  {opt.text}",
                variable=var,
                value=opt.key,
                font=FONT_OPTION,
                height=OPTION_HEIGHT,
                radiobutton_width=18,
                radiobutton_height=18,
                corner_radius=4,
            )

        btn.pack(fill="x")
        self._option_buttons[opt.key] = btn

    @trace
    def get_selected(self) -> str:
        """获取当前选中的选项（多选逗号拼接）"""
        if self.question.is_multiple:
            selected = [k for k, v in self._option_vars.items() if v.get()]
            return ",".join(selected)
        else:
            val = getattr(self, "_single_var", None)
            return val.get() if val else ""

    @trace
    def lock(self):
        """锁定选择，禁用所有选项控件（即时反馈后调用）"""
        for btn in self._option_buttons.values():
            btn.configure(state="disabled")

    @trace
    def unlock(self):
        """解除锁定"""
        for btn in self._option_buttons.values():
            btn.configure(state="normal")

    @trace
    def set_correct_hint(self, user_answer: str):
        """显示正确答案对比提示"""
        user_keys = set(k.strip() for k in user_answer.split(",") if k.strip())
        correct = self._correct_keys
        user_display = ",".join(sorted(user_keys)) if user_keys else "(未作答)"
        correct_display = ",".join(sorted(correct))

        hint_text = f"你的答案：{user_display}     正确答案：{correct_display}"
        self._hint_label.configure(text=hint_text)
        self._hint_label.pack(fill="x", padx=PAD_MEDIUM, pady=(0, PAD_MEDIUM))
