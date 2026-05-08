"""
全局主题配置
集中管理颜色、字体、尺寸等设计常量，避免散落在各处。
"""

import customtkinter as ctk
from ..utils.tracer import trace

# CustomTkinter 主题配置
APPEARANCE_MODE = "dark"   # "light" | "dark" | "system"
COLOR_THEME = "green"       # "blue" | "green" | "dark-blue"

# 字体（Windows 安全字体）
FONT_TITLE    = ("Microsoft YaHei", 22, "bold")
FONT_SUBTITLE  = ("Microsoft YaHei", 16, "bold")
FONT_BODY      = ("Microsoft YaHei", 14)
FONT_OPTION    = ("Microsoft YaHei", 13)
FONT_SMALL     = ("Microsoft YaHei", 11)
FONT_MONO      = ("Consolas", 12)

# 圆角
CORNER_RADIUS_LARGE  = 14
CORNER_RADIUS_MEDIUM = 10
CORNER_RADIUS_SMALL  = 6

# 按钮尺寸
BUTTON_HEIGHT    = 44
BUTTON_WIDTH_MIN = 120
OPTION_HEIGHT    = 38

# 间距
PAD_SMALL  = 8
PAD_MEDIUM = 16
PAD_LARGE  = 24

# 答题卡题号按钮尺寸
NAV_BTN_SIZE = 36

# 颜色语义（实际由 CTk 主题决定）
COLOR_CORRECT     = "#28a745"   # 绿色——正确
COLOR_WRONG       = "#dc3545"   # 红色——错误
COLOR_PARTIAL     = "#fd7e14"   # 橙色——部分正确
COLOR_SELECTED    = "#0d6efd"   # 蓝色——当前题目
COLOR_UNANSWERED  = "#6c757d"   # 灰色——未作答
COLOR_ANSWERED    = "#140974"   # 深蓝色——已作答（延迟反馈）
COLOR_NORMAL      = "#20BFDF"  # 淡蓝色——正常

@trace
def apply_theme():
    """初始化 CustomTkinter 主题（调用一次即可）"""
    ctk.set_appearance_mode(APPEARANCE_MODE)
    ctk.set_default_color_theme(COLOR_THEME)
