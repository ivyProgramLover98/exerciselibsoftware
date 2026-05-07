"""答题会话状态管理"""

from typing import Optional

from ..parser.question_model import Question
from .scorer import ScoreResult, score_all
from ..utils.tracer import trace


class AnswerStatus:
    """当前题目答题状态"""
    UNANSWERED = "unanswered"   # 未作答
    ANSWERED   = "answered"     # 已作答（延迟反馈模式，提交后未知对错）
    CORRECT    = "correct"      # 回答正确（仅即时反馈模式）
    WRONG      = "wrong"        # 回答错误（仅即时反馈模式）


class QuizSession:
    """
    一次答题会话。

    管理题目列表、当前题目索引、用户答案、评分结果。
    对 GUI 层透明，不知道任何 UI 细节。
    """

    def __init__(
        self,
        questions: list[Question],
        feedback_mode: str = "immediate",  # "immediate" | "delayed"
    ):
        self.questions = questions
        self.feedback_mode = feedback_mode  # "immediate" | "delayed"
        self.current_index: int = 0

        # 用户答案：{题目索引: 用户提交的答案字符串}
        self._answers: dict[int, str] = {}

        # 即时反馈模式下，已评分的题目索引集合
        self._judged_indices: set[int] = set()

        # 全部完成后的评分结果
        self._results: Optional[list[ScoreResult]] = None

    @property
    @trace
    def total_count(self) -> int:
        return len(self.questions)

    @property
    @trace
    def current_question(self) -> Optional[Question]:
        """当前题目对象"""
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None

    @property
    @trace
    def current_number(self) -> int:
        """当前题号（从1开始）"""
        return self.current_index + 1

    @trace
    def get_status(self, index: int) -> str:
        """获取指定题目的答题状态"""
        if index not in self._answers:
            return AnswerStatus.UNANSWERED

        if self.feedback_mode == "immediate":
            # 即时反馈模式：按已评分状态判断
            if index in self._judged_indices:
                result = self._results[index] if self._results else None
                if result and result.correct:
                    return AnswerStatus.CORRECT
                return AnswerStatus.WRONG
            return AnswerStatus.ANSWERED

        # 延迟反馈模式：只区分已答/未答
        return AnswerStatus.ANSWERED

    @trace
    def submit_answer(self, answer: str) -> Optional[ScoreResult]:
        """
        提交当前题目的答案。

        Args:
            answer: 用户提交的答案字符串

        Returns:
            即时反馈模式下返回 ScoreResult，延迟反馈模式下返回 None
        """
        if self.current_question is None:
            return None

        self._answers[self.current_index] = answer

        if self.feedback_mode == "immediate":
            from .scorer import score_question
            result = score_question(answer, self.current_question)
            # 保证 results 列表与题目数同长
            if self._results is None:
                self._results = [None] * len(self.questions)
            self._results[self.current_index] = result
            self._judged_indices.add(self.current_index)
            return result

        return None

    @trace
    def go_next(self) -> bool:
        """
        移动到下一题。

        Returns:
            True 如果还有下一题，False 表示已到最后
        """
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            return True
        return False

    @trace
    def go_prev(self) -> bool:
        """
        移动到上一题。

        Returns:
            True 如果还有上一题，False 表示已到第一题
        """
        if self.current_index > 0:
            self.current_index -= 1
            return True
        return False

    @trace
    def go_to(self, index: int) -> bool:
        """
        跳转到指定题号（从1开始）。

        Returns:
            True 如果跳转成功
        """
        if 0 <= index < len(self.questions):
            self.current_index = index
            return True
        return False

    @trace
    def finish(self) -> tuple[float, float, list[ScoreResult]]:
        """
        结束答题，返回评分结果。

        在延迟反馈模式下，这是计算评分的唯一时机。
        即时反馈模式下结果已预计算，此方法返回缓存值。

        Returns:
            (total_score, max_score, results)
        """
        if self._results is None:
            # 延迟反馈模式：补全未评分的答案
            from .scorer import score_question
            self._results = []
            for i, q in enumerate(self.questions):
                answer = self._answers.get(i, "")
                self._results.append(score_question(answer, q))

        total = sum(r.score_obtained for r in self._results)
        maximum = sum(q.score for q in self.questions)
        return total, maximum, self._results

    @property
    @trace
    def answered_count(self) -> int:
        """已作答题目数"""
        return len(self._answers)

    @trace
    def get_wrong_results(self) -> list[ScoreResult]:
        """获取错题列表（含完全错误和部分正确）"""
        if self._results is None:
            return []
        return [r for r in self._results if not r.correct]
