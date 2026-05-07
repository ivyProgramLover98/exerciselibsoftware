"""题目筛选与排序（无状态函数）"""

import random
from typing import Sequence

from ..parser.question_model import Question
from ..utils.tracer import trace


class QuizMode:
    """出题模式枚举"""
    SEQUENTIAL = "sequential"   # 顺序
    RANDOM = "random"          # 随机


@trace
def select_questions(
    questions: Sequence[Question],
    mode: str,
    count: int | None = None,
) -> list[Question]:
    """
    按模式和数量筛选题目。

    Args:
        questions: 原始题目列表
        mode: 出题模式，SEQUENTIAL 或 RANDOM
        count: 选取数量，None 表示全部

    Returns:
        筛选后的题目列表
    """
    selected = list(questions)
    if mode == QuizMode.RANDOM:
        random.seed()
        random.shuffle(selected)

    if count is not None and count > 0 and count < len(selected):
        selected = selected[:count]

    return selected
