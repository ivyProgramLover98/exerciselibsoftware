"""
函数调用追踪装饰器

用于记录函数的调用信息，包括：
- 函数名称
- 调用参数
- 返回值
- 执行时间
- 调用层级（支持嵌套调用）
"""

import functools
import time
import logging
from typing import Any, Callable, Optional

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('function_tracer')

# 调用层级追踪（线程安全的实现可以使用 threading.local）
_call_depth = 0


def trace_call(verbose: bool = False, log_level: str = 'DEBUG') -> Callable:
    """
    函数调用追踪装饰器
    
    Args:
        verbose: 是否显示详细参数信息
        log_level: 日志级别 ('DEBUG', 'INFO', 'WARNING', 'ERROR')
    
    Returns:
        装饰器函数
    
    Example:
        @trace_call()
        def my_function(arg1, arg2):
            return arg1 + arg2
    """
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            global _call_depth
            
            # 获取日志级别对应的日志函数
            log_func = getattr(logger, log_level.lower(), logger.debug)
            
            # 构建调用信息
            indent = "  " * _call_depth
            func_name = f"{func.__module__}.{func.__qualname__}"
            
            # 格式化参数
            if verbose:
                args_str = ", ".join([repr(a) for a in args])
                kwargs_str = ", ".join([f"{k}={v!r}" for k, v in kwargs.items()])
                all_args = []
                if args_str:
                    all_args.append(args_str)
                if kwargs_str:
                    all_args.append(kwargs_str)
                args_display = ", ".join(all_args)
            else:
                args_display = "..."
            
            # 记录调用开始
            _call_depth += 1
            start_time = time.time()
            log_func(f"{indent}▶ CALL {func_name}({args_display})")
            
            try:
                # 执行函数
                result = func(*args, **kwargs)
                
                # 计算执行时间
                elapsed = time.time() - start_time
                
                # 记录返回结果
                if verbose:
                    result_display = repr(result)
                    # 如果结果太长，截断显示
                    if len(result_display) > 100:
                        result_display = result_display[:97] + "..."
                else:
                    result_display = "..."
                
                log_func(f"{indent}◀ RETURN {func_name} -> {result_display} [{elapsed:.4f}s]")
                
                return result
                
            except Exception as e:
                # 记录异常
                elapsed = time.time() - start_time
                log_func(f"{indent}✗ EXCEPTION {func_name} -> {type(e).__name__}: {e} [{elapsed:.4f}s]")
                raise
            
            finally:
                _call_depth -= 1
        
        return wrapper
    return decorator


# 简化版本：不带参数的装饰器
def trace(func: Callable) -> Callable:
    """
    简化的函数调用追踪装饰器（默认配置）
    
    Example:
        @trace
        def my_function(arg1, arg2):
            return arg1 + arg2
    """
    return trace_call(verbose=False)(func)


# 禁用追踪的装饰器（用于不想被追踪的函数）
def no_trace(func: Callable) -> Callable:
    """
    标记函数不需要被追踪
    
    Example:
        @no_trace
        def internal_function():
            pass
    """
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return wrapper
