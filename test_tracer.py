"""
函数调用追踪装饰器测试脚本

运行此脚本可以查看追踪装饰器的实际效果
"""

import sys
import os

# 确保可以导入src模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.tracer import trace, trace_call


# 测试1: 基本追踪
@trace
def add(a: int, b: int) -> int:
    """简单的加法函数"""
    return a + b


# 测试2: 嵌套调用
@trace
def multiply(x: int, y: int) -> int:
    """乘法函数"""
    return x * y


@trace
def calculate(a: int, b: int, c: int) -> int:
    """计算: (a + b) * c"""
    sum_result = add(a, b)
    return multiply(sum_result, c)


# 测试3: 异常处理
@trace
def divide(a: int, b: int) -> float:
    """除法函数（可能抛出异常）"""
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b


# 测试4: 递归函数
@trace
def factorial(n: int) -> int:
    """递归计算阶乘"""
    if n <= 1:
        return 1
    return n * factorial(n - 1)


# 测试5: 自定义配置
@trace_call(verbose=False, log_level='INFO')
def process_data(data: list) -> list:
    """处理数据（简化模式）"""
    return [x * 2 for x in data]


# 测试6: 不被追踪的函数
from src.utils.tracer import no_trace

@no_trace
def internal_helper():
    """内部辅助函数（不会被追踪）"""
    return "helper result"


@trace
def use_helper():
    """使用内部辅助函数"""
    result = internal_helper()
    return f"Result: {result}"


def main():
    print("=" * 60)
    print("函数调用追踪装饰器 - 测试演示")
    print("=" * 60)
    print()
    
    # 测试1: 基本调用
    print("\n【测试1】基本函数调用")
    result = add(5, 3)
    print(f"结果: {result}\n")
    
    # 测试2: 嵌套调用
    print("【测试2】嵌套函数调用")
    result = calculate(2, 3, 4)
    print(f"结果: (2 + 3) * 4 = {result}\n")
    
    # 测试3: 异常处理
    print("【测试3】异常处理")
    try:
        divide(10, 0)
    except ValueError as e:
        print(f"捕获异常: {e}\n")
    
    # 测试4: 递归调用
    print("【测试4】递归函数调用")
    result = factorial(5)
    print(f"结果: 5! = {result}\n")
    
    # 测试5: 自定义配置
    print("【测试5】自定义配置（简化模式）")
    result = process_data([1, 2, 3, 4, 5])
    print(f"结果: {result}\n")
    
    # 测试6: 排除追踪
    print("【测试6】排除追踪的函数")
    result = use_helper()
    print(f"结果: {result}\n")
    
    print("=" * 60)
    print("测试完成！请查看上方的日志输出")
    print("=" * 60)


if __name__ == "__main__":
    main()
