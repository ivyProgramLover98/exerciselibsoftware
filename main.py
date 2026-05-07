"""
题库练习软件 - 程序入口

用法：
    python main.py

题库文件夹默认为同目录下的 questions/，
可通过环境变量 QUESTIONS_FOLDER 覆盖。
"""

import os
import sys

# 确保 src/ 可被导入
_SRC_ROOT = os.path.dirname(os.path.abspath(__file__))
if _SRC_ROOT not in sys.path:
    sys.path.insert(0, _SRC_ROOT)

from src.utils.tracer import trace


@trace
def main():
    # 题库文件夹路径
    questions_folder = os.environ.get(
        "QUESTIONS_FOLDER",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions")
    )

    if not os.path.isdir(questions_folder):
        print(f"[警告] 题库文件夹不存在：{questions_folder}")
        print(f"请在项目根目录下创建 questions/ 文件夹并放入 .md 题库文件。")
        input("按 Enter 退出...")
        sys.exit(1)

    from src.gui.app import QuizApp

    app = QuizApp(questions_folder=questions_folder)
    app.run()


if __name__ == "__main__":
    main()
