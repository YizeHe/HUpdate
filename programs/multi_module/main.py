"""
多模块示例程序
演示如何在 HUpdate 程序中导入同项目的其他模块
"""

from utils import format_result, separator
import math_ops


def main():
    print(separator())
    print("  多模块示例程序")
    print(separator())

    # 使用 math_ops 模块
    a, b = 15, 4
    print(f"\n  数值: a = {a}, b = {b}")
    print(format_result("加法", math_ops.add(a, b)))
    print(format_result("减法", math_ops.subtract(a, b)))
    print(format_result("乘法", math_ops.multiply(a, b)))
    print(format_result("除法", math_ops.divide(a, b)))
    print(format_result("幂运算", math_ops.power(a, b)))

    print(f"\n  斐波那契数列前10项:")
    fib = [math_ops.fibonacci(i) for i in range(10)]
    print(f"  {fib}")

    print(separator())


if __name__ == "__main__":
    main()
