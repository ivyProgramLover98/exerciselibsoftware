"""答题页：题目展示 + 作答 + 即时/延迟反馈"""

import customtkinter as ctk

from ..theme import (
    FONT_TITLE, FONT_BODY, FONT_SMALL, FONT_SUBTITLE,
    CORNER_RADIUS_LARGE, PAD_MEDIUM, PAD_SMALL, BUTTON_HEIGHT,
)
from ..widgets.question_card import QuestionCard
from ..widgets.nav_panel import NavPanel
from ..widgets.feedback_panel import FeedbackPanel
from ...engine.session import AnswerStatus
from ...utils.tracer import trace


class QuizPage(ctk.CTkFrame):
    """
    答题页面。

    左右两栏布局：
    - 左侧：进度条 + 题目卡片 + 反馈面板 + 导航按钮
    - 右侧：题号导航面板

    回调：
        on_finish(session): 结束答题时调用
    """

    def __init__(self, parent, session, on_finish: callable, **kwargs):
        super().__init__(parent, **kwargs)
        self.session = session
        self.on_finish = on_finish

        self._card: QuestionCard | None = None
        self._feedback_panel: FeedbackPanel | None = None

        self._build_ui()
        self._show_question(0)

    @trace
    def _build_ui(self):
        self.pack(fill="both", expand=True)

        # 两栏布局
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True)
        main.grid_columnconfigure(0, weight=1, minsize=560)
        main.grid_columnconfigure(1, weight=0, minsize=180)

        # ===== 左侧 =====
        left = ctk.CTkFrame(main, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(PAD_MEDIUM, PAD_SMALL), pady=PAD_MEDIUM)

        # 进度区
        progress_frame = ctk.CTkFrame(left, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, PAD_MEDIUM))

        self._progress_label = ctk.CTkLabel(
            progress_frame, text="", font=FONT_SUBTITLE
        )
        self._progress_label.pack(anchor="w")

        self._progress_bar = ctk.CTkProgressBar(
            progress_frame, height=8, corner_radius=4
        )
        self._progress_bar.pack(fill="x", pady=(6, 0))
        self._progress_bar.set(0)

        # 题目卡片容器（动态替换）
        # 注意：不使用 expand=True，让卡片取自然高度，
        # 这样反馈面板紧跟在卡片下方，不会被顶出屏幕。
        self._card_placeholder = ctk.CTkFrame(left, fg_color="transparent")
        self._card_placeholder.pack(fill="x", pady=(PAD_MEDIUM, 0))

        # 反馈面板（初始隐藏）
        self._feedback_panel = FeedbackPanel(left)
        # 不 pack，等需要时显示

        # 操作按钮行
        btn_frame = ctk.CTkFrame(left, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(PAD_MEDIUM, 0))

        self._submit_btn = ctk.CTkButton(
            btn_frame,
            text="提交并下一题",
            height=BUTTON_HEIGHT,
            font=FONT_BODY,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            command=self._on_submit,
        )
        self._submit_btn.pack(side="left", fill="x", expand=True, padx=(0, PAD_SMALL))

        nav_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        nav_frame.pack(side="right")

        self._prev_btn = ctk.CTkButton(
            nav_frame,
            text="← 上一题",
            height=BUTTON_HEIGHT,
            font=FONT_BODY,
            width=110,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            state="disabled",
            command=self._on_prev,
        )
        self._prev_btn.pack(side="left", padx=(0, PAD_SMALL))

        self._next_btn = ctk.CTkButton(
            nav_frame,
            text="下一题 →",
            height=BUTTON_HEIGHT,
            font=FONT_BODY,
            width=110,
            corner_radius=CORNER_RADIUS_LARGE - 2,
            command=self._on_next,
        )
        self._next_btn.pack(side="left")

        # ===== 右侧 =====
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=(PAD_SMALL, PAD_MEDIUM), pady=PAD_MEDIUM)

        self._nav_panel = NavPanel(
            right,
            total=self.session.total_count,
            feedback_mode=self.session.feedback_mode,
        )
        self._nav_panel.pack(fill="both")
        self._nav_panel.on_navigate = self._on_nav
        self._nav_panel.on_finish = self._on_finish_clicked

        self._update_nav_buttons()
        # if self.session.feedback_mode == "immediate":
        #     self._nav_panel._forbid_nav()

    @trace
    def _show_question(self, index: int):
        """渲染指定题目"""
        print('开始渲染题目')
        q = self.session.questions[index]
        self.session.go_to(index)
        flag = False

        # 清空卡片占位区
        for w in self._card_placeholder.winfo_children():
            w.destroy()

        self._card = QuestionCard(
            self._card_placeholder,
            question=q,
            feedback_mode=self.session.feedback_mode,
        )
        self._card.pack(fill="x")

        # 如果查询发现已经回答过，就储存回答结果（无论什么模式）
        prev = self.session._answers.get(index, "")
        print(f'题{index+1}作答选项:{prev}')
        if prev:
            # 如果已经作答
            self._restore_selection(prev)
            if self.session.feedback_mode == "immediate":
                result = self.session.submit_answer(prev)
                self._feedback_panel.show(result)
                self._card.lock()
                self._card.set_correct_hint(prev)
                self._next_btn.configure(state='normal',text='下一题 →')
                self._submit_btn.configure(state='disabled', text='本题已经提交')
                flag = True
        else:
            # self._next_btn.configure(state='disabled', text='请提交本题再进入下一题')
            self._feedback_panel.hide()

        # 隐藏反馈面板（不允许延迟反馈模式下，出现反馈面板）
        if self._feedback_panel and self.session.feedback_mode == "delayed":
            self._feedback_panel.hide()

        # 更新进度
        self._update_progress()

        # 更新导航面板
        self._nav_panel.set_current(index)
        self._update_nav_buttons()

        # 重置提交按钮（除非是最后一题且已答完）
        if not (index == self.session.total_count - 1 and index in self.session._answers) and not flag:
            print('重置提交按钮')
            self._submit_btn.configure(state="normal", text="提交")

    @trace
    def _restore_selection(self, answer: str):
        """恢复已作答题目的选择状态"""
        if not self._card:
            return
        for key in answer.split(","):
            key = key.strip()
            if key and key in self._card._option_vars:
                self._card._option_vars[key].set(key)

    @trace
    def _update_progress(self):
        idx = self.session.current_index
        total = self.session.total_count
        answered = self.session.answered_count
        pct = answered / total if total > 0 else 0
        self._progress_label.configure(
            text=f"第 {idx + 1} 题  /  共 {total} 题    ({answered} 已答)"
        )
        self._progress_bar.set(pct)

    @trace
    def _update_nav_buttons(self):
        idx = self.session.current_index
        self._prev_btn.configure(state="normal" if idx > 0 else "disabled")

    @trace
    def _on_submit(self):
        if not self._card:
            return
        answer = self._card.get_selected()

        if not answer.strip():
            from tkinter import messagebox
            messagebox.showwarning("提示", "请先选择一个答案")
            return

        idx = self.session.current_index
        is_last = (idx == self.session.total_count - 1)

        # 即时反馈模式
        if self.session.feedback_mode == "immediate":
            result = self.session.submit_answer(answer)
            if result:
                self._feedback_panel.show(result)
                self._card.lock()
                self._card.set_correct_hint(answer)
                self._nav_panel.update_status(
                    idx,
                    AnswerStatus.CORRECT if result.correct else AnswerStatus.WRONG
                )
        else:
            self.session.submit_answer(answer)
            self._nav_panel.update_status(idx, AnswerStatus.ANSWERED)

        # 最后一道题：禁用按钮（已答完）
        if is_last:
            self._submit_btn.configure(state="disabled", text="已全部提交")
        else:
            if self.session.feedback_mode == "immediate":
                self._submit_btn.configure(state='disabled', text='本题已经提交')
            else:
                # 自动跳转到下一题
                self.session.go_next()
                self._show_question(self.session.current_index)

    @trace
    def _on_next(self):
        idx = self.session.current_index
        # 如果检测到选择了选项，则下一题默认提交答案
        if not self._card:
            return
        answer = self._card.get_selected()
        answered = self.session._answers.get(idx, '') != ''
        if not answered:
            if answer.strip(): 
                self._on_submit()
                return
        
        
        total = self.session.total_count

        if idx == total - 1:
            # 如果在最后一题 按 下一题，则视作结束作答
            self._on_finish_clicked()
            return

        self.session.go_next()
        self._show_question(self.session.current_index)

    @trace
    def _on_prev(self):
        if self.session.go_prev():
            self._show_question(self.session.current_index)

    @trace
    def _on_nav(self, index: int):
        self._show_question(index)

    @trace
    def _on_finish_clicked(self):
        from tkinter import messagebox
        answered = self.session.answered_count
        total = self.session.total_count
        unanswered = total - answered
        if unanswered > 0:
            ok = messagebox.askyesno(
                "确认结束",
                f"还有 {unanswered} 道题未作答。\n确定要提前结束吗？"
            )
            if not ok:
                return

        # 补全未作答的答案为空
        for i in range(self.session.total_count):
            if i not in self.session._answers:
                self.session._answers[i] = ""

        if self.on_finish:
            self.on_finish(self.session)
