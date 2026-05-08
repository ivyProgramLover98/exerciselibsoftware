"""Markdown 题库解析器

题库 Markdown 格式约定：
- 文件顶部 YAML frontmatter（可选）存放题库元信息
- 题目以 "## Qxxx" 标题分隔
- 每道题内部字段以 **粗体标签** + 值的形式呈现
- 题型仅支持：单选题 / 多选题
"""

import re
import yaml
from pathlib import Path
from typing import Optional

from .question_model import Question, QuestionType, Option
from ..utils.tracer import trace


# 字段标签的正则模式
# 注意：答案/分值/题型 只在同一行内，正则自身用 lookahead (?=\n) 止于换行
# 题干：从 **题干**: 捕获到 **答案**: 之前（含代码块等所有内容）
# 解析：从 **解析**: 捕获到 --- 或文件末尾（含代码块等所有内容）
FIELD_PATTERNS = {
    "题型":    r"\*\*题型\*\*[:：]\s*(.+?)(?=\n)",
    "分值":    r"\*\*分值\*\*[:：]\s*(\d+\.?\d*)",
    "题干":    r"\*\*题干\*\*[:：]\s*(.+?)(?=\n- )",
    "答案":    r"\*\*答案\*\*[:：]\s*(.+?)(?=\n)",
    "解析":    r"\*\*解析\*\*[:：]\s*(.+?)(?=\n---|\Z)",
}

# 选项的正则：- A. xxx  或  - A xxx  或  - A) xxx
OPTION_PATTERN = re.compile(r"^- ?([A-Za-z])[.)]\s*(.+)", re.MULTILINE)

# 题型字符串映射
TYPE_MAP: dict[str, QuestionType] = {
    "单选题": QuestionType.SINGLE,
    "单选": QuestionType.SINGLE,
    "多选题": QuestionType.MULTIPLE,
    "多选": QuestionType.MULTIPLE,
}

# 题目标题正则：## Q001 或 ## Q001 xxx
QUESTION_TITLE_PATTERN = re.compile(r"^## (Q\d+)[^\n]*", re.MULTILINE)

# YAML frontmatter 包裹符
FRONTMATTER_PATTERN = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


class ParseError(Exception):
    """解析错误"""


@trace
def _extract_field(text: str, pattern: str) -> Optional[str]:
    """从文本中提取单个字段，返回去首尾空白的值"""
    m = re.search(pattern, text, re.DOTALL)
    return m.group(1).strip() if m else None


@trace
def _parse_type(type_str: str) -> QuestionType:
    """将题型字符串转为枚举"""
    for key, val in TYPE_MAP.items():
        if key in type_str:
            return val
    raise ParseError(f"未知的题型：{type_str!r}，仅支持单选题/多选题")


@trace
def _parse_options(block: str) -> list[Option]:
    """从题目块中提取选项列表"""
    matches = OPTION_PATTERN.findall(block)
    if not matches:
        raise ParseError(f"未找到选项，块内容：{block[:100]}")
    return [Option(key=m[0].strip(), text=m[1].strip()) for m in matches]


@trace
def _clean_stem(stem: str) -> str:
    """清理题干：移除多余换行，合并为单行（保留段落用 \n 分隔）"""
    # 移除多余的连续空行
    stem = re.sub(r"\n{3,}", "\n\n", stem)
    stem = re.sub(" ","", stem)
    return stem.strip()


@trace
def parse_file(file_path: str | Path) -> tuple[list[Question], list[str]]:
    """
    解析单个 Markdown 题库文件。

    Args:
        file_path: .md 文件路径

    Returns:
        (questions, warnings)
        questions: 解析成功的题目列表
        warnings: 解析过程中的警告信息列表
    """
    file_path = Path(file_path)
    content = file_path.read_text(encoding="utf-8")

    # 去掉 frontmatter
    content = FRONTMATTER_PATTERN.sub("", content)

    questions: list[Question] = []
    warnings: list[str] = []

    # 按题目标题分割
    raw_blocks = QUESTION_TITLE_PATTERN.split(content)

    # raw_blocks[0] 是第一个 ## 标题之前的内容（通常是题库名等元信息），忽略
    # 之后每两项为一组：[标题行完整内容（含##前缀）, 题目块内容]
    # 但 split 结果的奇偶性需要对齐，正确模式是：
    # 第一个是标题（含## Q001），第二个是到下一个##之间的内容

    # 重新按 ## Qxxx 标题定位，分割
    titles = QUESTION_TITLE_PATTERN.findall(content)
    # 找到每个标题的位置
    positions = [(m.start(), m.group(1)) for m in QUESTION_TITLE_PATTERN.finditer(content)]
    print(positions)

    for i, (start_pos, qid) in enumerate(positions):
        # 计算块范围：标题开始到下一个标题开始（或文件末尾）
        end_pos = positions[i + 1][0] if i + 1 < len(positions) else len(content)
        block = content[start_pos:end_pos]

        try:
            q = _parse_block(block, qid, file_path.name)
            questions.append(q)
        except ParseError as e:
            warnings.append(f"[{file_path.name}] {qid}: {e}")
        except Exception as e:
            warnings.append(f"[{file_path.name}] {qid}: 未知错误 {e}")

    return questions, warnings


@trace
def _parse_block(block: str, qid: str, source_file: str) -> Question:
    """解析单道题的块"""
    # 提取字段
    type_str = _extract_field(block, FIELD_PATTERNS["题型"])
    score_str = _extract_field(block, FIELD_PATTERNS["分值"])
    stem = _extract_field(block, FIELD_PATTERNS["题干"])
    answer = _extract_field(block, FIELD_PATTERNS["答案"])
    explanation = _extract_field(block, FIELD_PATTERNS["解析"])

    # stem 可能跨多行，需要更宽泛的提取
    if not stem:
        # 尝试从题目标题之后到第一个选项之间提取题干
        m = re.search(r"^##[^\n]+\n(.*?)(?=^- )", block, re.DOTALL)
        stem = m.group(1).strip() if m else ""

    # 选项
    options = _parse_options(block)

    # 验证必填字段
    if not type_str:
        raise ParseError("缺少【题型】字段")
    if not stem:
        raise ParseError("缺少【题干】字段")
    if not answer:
        raise ParseError("缺少【答案】字段")
    if not score_str:
        score = 1.0
    else:
        score = float(score_str)

    return Question(
        id=qid,
        question_type=_parse_type(type_str),
        stem=_clean_stem(stem),
        options=options,
        answer=answer.strip().upper(),
        score=score,
        explanation=explanation or "",
        source_file=source_file,
    )


@trace
def load_question_bank(folder_path: str | Path) -> tuple[list[Question], list[str]]:
    """
    加载文件夹下所有 .md 题库文件。

    Args:
        folder_path: 题库文件夹路径

    Returns:
        (questions, warnings)
    """
    folder = Path(folder_path)
    all_questions: list[Question] = []
    all_warnings: list[str] = []

    md_files = sorted(folder.rglob("*.md"))
    for md_file in md_files:
        qs, ws = parse_file(md_file)
        all_questions.extend(qs)
        all_warnings.extend(ws)

    return all_questions, all_warnings


@trace
def list_banks(folder_path: str | Path) -> list[Path]:
    """
    列出文件夹中所有可用的题库文件（.md），按相对路径排序。
    """
    folder = Path(folder_path)
    return sorted(folder.rglob("*.md"))
