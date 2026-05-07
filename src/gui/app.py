"""GUI 应用主窗口 + 页面路由"""

import customtkinter as ctk

from .theme import apply_theme, FONT_TITLE
from .pages.home_page import HomePage
from .pages.quiz_page import QuizPage
from .pages.result_page import ResultPage
from ..utils.tracer import trace


class QuizApp(ctk.CTk):
    """题库练习软件主窗口"""

    def __init__(self, questions_folder: str):
        super().__init__()

        self.questions_folder = questions_folder
        self._current_page: ctk.CTkFrame | None = None

        # 窗口基础配置
        self.title("题库练习软件")
        self.geometry("920x840")
        self.minsize(920, 840)

        # 应用主题
        apply_theme()

        # 加载首页
        self._show_home()

    @trace
    def _clear_page(self):
        """清除当前页面"""
        if self._current_page:
            self._current_page.pack_forget()
            self._current_page.destroy()
            self._current_page = None

    @trace
    def _show_home(self):
        """显示首页"""
        self._clear_page()
        page = HomePage(
            self,
            questions_folder=self.questions_folder,
            on_start=self._on_quiz_start,
        )
        self._current_page = page

    @trace
    def _on_quiz_start(self, session):
        """从首页跳转到答题页"""
        self._show_quiz(session)

    @trace
    def _show_quiz(self, session):
        """显示答题页"""
        self._clear_page()
        page = QuizPage(
            self,
            session=session,
            on_finish=self._on_quiz_finish,
        )
        self._current_page = page

    @trace
    def _on_quiz_finish(self, session):
        """答题结束后计算结果并跳转结果页"""
        total, maximum, results = session.finish()
        self._show_result(session, results, total, maximum)

    @trace
    def _show_result(self, session, results, total, maximum):
        """显示结果页"""
        self._clear_page()
        page = ResultPage(
            self,
            session=session,
            results=results,
            on_restart=self._show_home,
        )
        self._current_page = page

        # 立即设置分数（延迟到渲染完成后）
        self.after(50, lambda: page._score_panel.set_score(total, maximum, results))

    @trace
    def run(self):
        """启动主循环"""
        self.mainloop()
