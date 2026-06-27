"""
Hello World 示例程序
这是最简单的 HUpdate 热更新程序示例
"""


def main():
    print("=" * 40)
    print("  Hello, HUpdate!")
    print("  热更新程序运行成功！")
    print("=" * 40)
    print(f"  当前时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 40)


if __name__ == "__main__":
    main()
