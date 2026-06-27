"""
工具模块
提供格式化和辅助功能
"""


def format_result(operation, result):
    """格式化运算结果"""
    return f"  {operation} = {result}"


def separator():
    """返回分隔线"""
    return "=" * 40
