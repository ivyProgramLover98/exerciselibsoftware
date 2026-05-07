# 题库练习软件

一个基于 Python + CustomTkinter 的现代化桌面端题库练习软件，支持单选题和多选题，提供即时/延迟反馈模式。

## 🎯 核心功能

- ✅ Markdown格式题库解析
- ✅ 顺序/随机出题模式
- ✅ 即时反馈 / 延迟反馈
- ✅ 亮色/暗色主题切换
- ✅ 答题进度追踪
- ✅ 错题解析展示
- ✅ **函数调用追踪系统**（新增！）

## 🚀 快速开始

### 环境要求
- Python 3.8+
- CustomTkinter >= 5.2.0

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行程序
```bash
python main.py
```

### 运行测试
```bash
python test_tracer.py
```

## 📁 项目结构

```
题库练习软件/
├── main.py                    # 程序入口
├── requirements.txt           # 依赖列表
├── questions/                 # 题库文件夹（放置.md文件）
│
├── src/
│   ├── parser/               # 数据解析层
│   │   ├── question_model.py # 题目数据模型
│   │   └── md_parser.py      # Markdown解析器
│   │
│   ├── engine/               # 业务逻辑层
│   │   ├── session.py        # 答题会话管理
│   │   ├── scorer.py         # 评分逻辑
│   │   └── filter.py         # 题目筛选
│   │
│   ├── gui/                  # GUI表现层
│   │   ├── app.py            # 应用主窗口
│   │   ├── theme.py          # 主题配置
│   │   ├── pages/            # 页面组件
│   │   │   ├── home_page.py      # 首页
│   │   │   ├── quiz_page.py      # 答题页
│   │   │   └── result_page.py    # 结果页
│   │   └── widgets/          # UI组件
│   │       ├── question_card.py    # 题目卡片
│   │       ├── nav_panel.py        # 导航面板
│   │       ├── feedback_panel.py   # 反馈面板
│   │       └── score_panel.py      # 得分面板
│   │
│   └── utils/                # 工具模块（新增！）
│       ├── __init__.py
│       └── tracer.py         # 函数追踪装饰器
│
├── test_tracer.py            # 追踪装饰器测试脚本
├── FUNCTION_TRACING.md       # 追踪功能详细说明
├── QUICK_REFERENCE.md        # 快速参考
├── TRACE_EXAMPLES.md         # 使用示例
├── SUMMARY.md                # 项目总结
└── CHECKLIST.md              # 完成清单
```

## 🆕 新功能：函数调用追踪系统

### 什么是函数追踪？

为项目中**所有70+个函数**添加了调用追踪装饰器，可以实时查看：
- 🔍 函数调用链
- 📊 执行时间
- 📝 参数和返回值
- ⚠️ 异常信息
- 🎯 调用层级

### 如何使用？

#### 1. 运行程序查看追踪日志
```bash
python main.py
```

控制台会输出类似：
```
▶ CALL main()
  ▶ CALL QuizApp.__init__(questions_folder='...')
    ▶ CALL apply_theme()
    ◀ RETURN apply_theme -> None [0.0010s]
    ▶ CALL HomePage._show_home()
      ▶ CALL md_parser.list_banks()
      ◀ RETURN list_banks -> [...] [0.0020s]
    ...
```

#### 2. 运行测试脚本
```bash
python test_tracer.py
```

查看各种追踪场景的演示。

#### 3. 在自己的代码中使用
```python
from src.utils.tracer import trace, trace_call

# 简单用法
@trace
def my_function(arg1, arg2):
    return arg1 + arg2

# 自定义配置
@trace_call(verbose=True, log_level='INFO')
def process_data(data):
    return transform(data)
```

### 文档资源

- 📖 **[FUNCTION_TRACING.md](FUNCTION_TRACING.md)** - 完整使用说明
- 📋 **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - 快速参考卡片
- 💡 **[TRACE_EXAMPLES.md](TRACE_EXAMPLES.md)** - 可视化示例
- 📊 **[SUMMARY.md](SUMMARY.md)** - 项目总结
- ✅ **[CHECKLIST.md](CHECKLIST.md)** - 完成清单

### 应用场景

1. **调试问题**: 快速定位bug位置
2. **性能分析**: 识别慢函数
3. **学习代码**: 理解执行流程
4. **开发新功能**: 验证集成正确性

## 📖 题库格式

题库文件使用Markdown格式，放置在 `questions/` 目录下：

```markdown
---
title: Python基础题库
---

## Q001

**题型**: 单选题
**分值**: 2
**题干**: Python中哪个关键字用于定义函数？
- A. class
- B. def
- C. function
- D. method
**答案**: B
**解析**: def是Python中定义函数的关键字。

---

## Q002

**题型**: 多选题
**分值**: 3
**题干**: 以下哪些是Python的内置数据类型？
- A. list
- B. dict
- C. array
- D. tuple
**答案**: A,B,D
**解析**: list、dict、tuple都是Python内置类型，array需要导入array模块。
```

## ⚙️ 配置选项

### 环境变量
```bash
# 指定题库文件夹路径
export QUESTIONS_FOLDER="/path/to/questions"

# Windows PowerShell
$env:QUESTIONS_FOLDER="C:\path\to\questions"
```

### 调整追踪日志级别
编辑 `src/utils/tracer.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # 改为 INFO, WARNING, ERROR
    format='...'
)
```

## 🎨 界面特性

- 现代化的CustomTkinter界面
- 支持亮色/暗色主题
- 响应式布局
- 直观的题号导航
- 清晰的答题反馈

## 🔧 技术栈

- **GUI框架**: CustomTkinter (基于Tkinter)
- **语言**: Python 3.8+
- **架构**: MVC分层架构
- **特色**: 函数调用追踪系统

## 📝 开发说明

### 添加新函数时自动获得追踪能力

只需导入并使用装饰器：
```python
from src.utils.tracer import trace

@trace
def new_feature():
    # 你的代码
    pass
```

### 排除不需要追踪的函数

```python
from src.utils.tracer import no_trace

@no_trace
def internal_helper():
    # 不会被追踪
    pass
```

## 🐛 调试技巧

### 查看特定模块的调用
```bash
# PowerShell
python main.py 2>&1 | Select-String "parser"

# Bash
python main.py 2>&1 | grep "scorer"
```

### 查找性能瓶颈
关注日志中的执行时间 `[X.XXXXs]`，数值较大的函数可能是瓶颈。

## 📄 许可证

本项目仅供学习和个人使用。

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📮 联系方式

如有问题或建议，请提Issue。

---

**享受刷题的乐趣！** 🎓✨

*最后更新: 2024-01-01*
*版本: 1.0.0 (带函数追踪)*
