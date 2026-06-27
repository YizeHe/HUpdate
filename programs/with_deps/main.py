"""
依赖示例程序
演示 HUpdate 如何自动处理外部依赖
"""


def main():
    print("=" * 40)
    print("  依赖管理示例")
    print("=" * 40)

    try:
        import requests
        print(f"\n  ✓ requests 库已安装")
        print(f"  ✓ 版本: {requests.__version__}")

        # 简单测试网络请求
        print("\n  正在测试网络请求...")
        try:
            resp = requests.get("http://httpbin.org/ip", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                print(f"  ✓ 外网IP: {data.get('origin', 'unknown')}")
            else:
                print(f"  ⚠ 请求返回状态码: {resp.status_code}")
        except Exception as e:
            print(f"  ⚠ 网络请求失败（可能是网络问题）: {e}")

    except ImportError:
        print("  ✗ requests 库未安装，依赖安装可能失败")

    print("\n" + "=" * 40)
    print("  依赖管理测试完成！")
    print("=" * 40)


if __name__ == "__main__":
    main()
