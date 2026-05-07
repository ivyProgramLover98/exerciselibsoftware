"""计分逻辑（无状态函数）"""

from typing import Sequence

from ..parser.question_model import Question
from ..utils.tracer import trace


class ScoreResult:
    """单题得分结果"""

    def __init__(
        self,
        question: Question,
        user_answer: str,
        correct: bool,
        partial: bool,
        score_obtained: float,
    ):
        self.question = question
        self.user_answer = user_answer      # 用户提交的原始输入
        self.correct = correct              # 完全正确
        self.partial = partial              # 部分正确（仅多选）
        self.score_obtained = score_obtained


@trace
def score_question(user_answer: str, question: Question) -> ScoreResult:
    """
    评判一道题。

    Args:
        user_answer: 用户提交的答案字符串
                    - 单选题：单字符如 "C"
                    - 多选题：逗号分隔如 "A,C,D"
        question: 题目对象

    Returns:
        ScoreResult 对象
    """
    user_keys = set(k.strip().upper() for k in user_answer.split(",") if k.strip())
    correct_keys = set(question.get_answer_keys())

    if question.is_multiple:
        # 多选题：用户选择的完全覆盖正确答案 → 完全正确
        # 部分覆盖 → 部分正确（得一半分）
        # 有多余选择或缺少选择 → 错误
        if user_keys == correct_keys:
            return ScoreResult(question, user_answer, correct=True, partial=False,
                               score_obtained=question.score)
        elif user_keys and user_keys <= correct_keys:
            # 子集且非空，得一半分
            return ScoreResult(question, user_answer, correct=False, partial=True,
                               score_obtained=question.score / 2)
        else:
            return ScoreResult(question, user_answer, correct=False, partial=False,
                               score_obtained=0.0)
    else:
        # 单选题：必须完全匹配
        correct = (user_keys == correct_keys)
        return ScoreResult(question, user_answer, correct=correct, partial=False,
                           score_obtained=question.score if correct else 0.0)


@trace
def score_all(
    answers: dict[int, str],
    questions: Sequence[Question],
) -> tuple[float, float, list[ScoreResult]]:
    """
    统计一组答题结果。

    Args:
        answers: {题目索引: 用户答案}
        questions: 题目列表

    Returns:
        (total_score, max_score, results)
        total_score: 实际得分
        max_score: 满分
        results: 每题的 ScoreResult 列表（按题目顺序）
    """
    results: list[ScoreResult] = []
    total_score = 0.0
    max_score = 0.0

    for i, q in enumerate(questions):
        user_answer = answers.get(i, "")
        result = score_question(user_answer, q)
        results.append(result)
        total_score += result.score_obtained
        max_score += q.score

    return total_score, max_score, results
