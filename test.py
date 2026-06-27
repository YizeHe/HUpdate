"""
HUpdate 热更新工具 - 本地集成测试
同时启动服务器和客户端进行测试
"""

import os
import sys
import time
import signal
import subprocess
import requests
from pathlib import Path

# 设置 UTF-8 编码（解决 Windows 终端编码问题）
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    os.environ["PYTHONIOENCODING"] = "utf-8"

# 测试配置
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 17789  # 使用非默认端口避免冲突
BASE_DIR = Path(__file__).parent


def wait_for_server(host, port, timeout=15):
    """等待服务器启动"""
    url = f"http://{host}:{port}"
    start = time.time()
    while time.time() - start < timeout:
        try:
            resp = requests.get(url, timeout=2)
            if resp.status_code == 200:
                return True
        except (requests.ConnectionError, requests.Timeout):
            pass
        time.sleep(0.5)
    return False


def test_server_api(host, port):
    """测试服务器 API"""
    base = f"http://{host}:{port}"
    print("\n" + "=" * 50)
    print("  测试服务器 API")
    print("=" * 50)

    # 测试根路径
    resp = requests.get(base)
    data = resp.json()
    print(f"\n  [1] 服务器状态: {data['status']}")
    assert data["status"] == "running", "服务器状态异常"

    # 测试程序列表
    resp = requests.get(f"{base}/programs")
    data = resp.json()
    programs = data["programs"]
    print(f"  [2] 可用程序数量: {len(programs)}")
    for p in programs:
        print(f"      - {p['id']}: {p['name']} v{p['version']}")
    assert len(programs) >= 2, "程序数量不足"

    # 测试元数据
    resp = requests.get(f"{base}/programs/hello/metadata")
    meta = resp.json()
    print(f"  [3] Hello 程序: {meta['name']} v{meta['version']}")
    assert meta["name"] == "Hello World"

    # 测试依赖查询
    resp = requests.get(f"{base}/programs/with_deps/requirements")
    req_data = resp.json()
    print(f"  [4] 依赖示例的依赖: {req_data['requirements']}")
    assert "requests" in req_data["requirements"][0]

    # 测试文件下载
    resp = requests.get(f"{base}/programs/hello/file?path=main.py")
    file_data = resp.json()
    print(f"  [5] 文件下载: {file_data['path']} ({len(file_data['content'])} 字节)")
    assert "Hello" in file_data["content"]

    # 测试ZIP下载
    resp = requests.get(f"{base}/programs/hello/download")
    print(f"  [6] ZIP 下载: {len(resp.content)} 字节")
    assert resp.headers["Content-Type"] == "application/zip"

    print("\n  [OK] 所有 API 测试通过！")


def test_client_run(host, port):
    """测试客户端运行"""
    print("\n" + "=" * 50)
    print("  测试客户端运行")
    print("=" * 50)

    # 继承当前环境变量并设置 UTF-8 编码
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    # 测试 hello 程序
    print("\n  [测试 1] Hello World 程序:")
    print("  " + "-" * 40)
    result = subprocess.run(
        [sys.executable, "client.py", host, "-p", str(port), "hello"],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        env=env
    )
    print(result.stdout)
    if result.stderr:
        print(f"  STDERR: {result.stderr}")
    assert result.returncode == 0, f"Hello 程序运行失败 (exit code: {result.returncode})"
    assert "Hello, HUpdate!" in result.stdout, "Hello 程序输出异常"
    print("  [OK] Hello World 测试通过！")

    # 测试多模块程序
    print("\n  [测试 2] 多模块程序:")
    print("  " + "-" * 40)
    result = subprocess.run(
        [sys.executable, "client.py", host, "-p", str(port), "multi_module"],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        env=env
    )
    print(result.stdout)
    if result.stderr:
        print(f"  STDERR: {result.stderr}")
    assert result.returncode == 0, f"多模块程序运行失败 (exit code: {result.returncode})"
    assert "多模块示例程序" in result.stdout, "多模块程序输出异常"
    assert "加法" in result.stdout, "模块导入失败"
    print("  [OK] 多模块测试通过！")

    # 测试依赖程序
    print("\n  [测试 3] 依赖管理程序:")
    print("  " + "-" * 40)
    result = subprocess.run(
        [sys.executable, "client.py", host, "-p", str(port), "with_deps"],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        env=env
    )
    print(result.stdout)
    if result.stderr:
        print(f"  STDERR: {result.stderr}")
    assert result.returncode == 0, f"依赖程序运行失败 (exit code: {result.returncode})"
    assert "依赖管理示例" in result.stdout, "依赖程序输出异常"
    print("  [OK] 依赖管理测试通过！")


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("   HUpdate 热更新工具 - 本地集成测试")
    print("=" * 60)

    server_proc = None
    try:
        # 设置环境变量供服务器使用（必须在启动服务器之前）
        env = os.environ.copy()
        env["HUPDATE_PORT"] = str(SERVER_PORT)
        env["PYTHONIOENCODING"] = "utf-8"

        # 启动服务器
        print(f"\n  正在启动服务器 ({SERVER_HOST}:{SERVER_PORT})...")
        server_proc = subprocess.Popen(
            [sys.executable, "server.py"],
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env
        )

        # 等待服务器启动
        if not wait_for_server(SERVER_HOST, SERVER_PORT, timeout=20):
            print("  [FAIL] 服务器启动超时！")
            try:
                server_proc.kill()
                stdout, stderr = server_proc.communicate(timeout=2)
                print(f"  STDOUT: {stdout.decode('utf-8', errors='replace')}")
                print(f"  STDERR: {stderr.decode('utf-8', errors='replace')}")
            except:
                pass
            return False
        print("  [OK] 服务器已启动")

        # 运行 API 测试
        test_server_api(SERVER_HOST, SERVER_PORT)

        # 运行客户端测试
        test_client_run(SERVER_HOST, SERVER_PORT)

        print("\n" + "=" * 60)
        print("   [OK] 所有测试通过！")
        print("=" * 60 + "\n")
        return True

    except Exception as e:
        print(f"\n  [FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        # 关闭服务器
        if server_proc:
            print("  正在关闭服务器...")
            try:
                server_proc.terminate()
                server_proc.wait(timeout=5)
            except:
                server_proc.kill()
            print("  [OK] 服务器已关闭")


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
