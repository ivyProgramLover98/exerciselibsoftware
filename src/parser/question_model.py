"""题目数据模型定义"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from ..utils.tracer import trace


class QuestionType(Enum):
    """题型枚举"""
    SINGLE = "单选题"      # 单选题
    MULTIPLE = "多选题"    # 多选题


@dataclass
class Option:
    """单个选项"""
    key: str          # 选项标识，如 "A", "B", "C", "D"
    text: str         # 选项文本

    def __repr__(self) -> str:
        return f"Option({self.key}. {self.text})"


@dataclass
class Question:
    """
    题目数据模型

    Attributes:
        id:           题目标识符，如 "Q001"
        question_type: 题型
        stem:         题干
        options:      选项列表
        answer:       正确答案（单选题为单字符串如 "C"，多选题为逗号分隔如 "A,C,D"）
        score:        分值
        explanation:  解析
        source_file:  来源文件名（用于提示用户）
    """
    id: str
    question_type: QuestionType
    stem: str
    options: list[Option]
    answer: str          # 单选: "C"  多选: "A,C,D"
    score: float
    explanation: str = ""
    source_file: str = ""

    @property
    @trace
    def is_multiple(self) -> bool:
        """是否为多选题"""
        return self.question_type == QuestionType.MULTIPLE

    @trace
    def get_answer_keys(self) -> list[str]:
        """将 answer 解析为选项 key 列表"""
        return [k.strip().upper() for k in self.answer.split(",") if k.strip()]

    @trace
    def get_option_text(self, key: str) -> Optional[str]:
        """根据选项 key 查找选项文本"""
        key = key.strip().upper()
        for opt in self.options:
            if opt.key.strip().upper() == key:
                return opt.text
        return None

    def __repr__(self) -> str:
        return f"<Question {self.id}: {self.stem[:30]}...>"
