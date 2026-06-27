"""
HUpdate 热更新客户端
从远端服务器下载并运行程序，自动处理依赖
"""

import os
import sys
import json
import shutil
import zipfile
import io
import subprocess
import logging
import importlib
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("hupdate.client")

# 本地缓存目录
CACHE_DIR = Path(__file__).parent / ".cache" / "programs"


def _api_get(url: str) -> bytes:
    """发送GET请求并返回响应内容"""
    try:
        req = Request(url)
        with urlopen(req, timeout=30) as response:
            return response.read()
    except HTTPError as e:
        raise RuntimeError(f"HTTP错误 {e.code}: {e.reason} (URL: {url})")
    except URLError as e:
        raise RuntimeError(f"连接错误: {e.reason} (URL: {url})")


def _api_get_json(url: str) -> dict:
    """发送GET请求并返回JSON数据"""
    data = _api_get(url)
    return json.loads(data.decode("utf-8"))


def _install_requirements(requirements: list, program_cache_dir: Path):
    """安装程序依赖"""
    if not requirements:
        logger.info("没有额外依赖需要安装")
        return

    logger.info(f"正在安装 {len(requirements)} 个依赖...")
    for req in requirements:
        logger.info(f"  安装: {req}")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", req, "-q"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE
            )
            logger.info(f"  ✓ {req} 安装成功")
        except subprocess.CalledProcessError as e:
            logger.warning(f"  ✗ {req} 安装失败: {e.stderr.decode('utf-8', errors='replace')}")
            raise RuntimeError(f"依赖安装失败: {req}")


def _download_program(server_url: str, program_id: str, program_cache_dir: Path):
    """从服务器下载程序"""
    # 获取元数据
    logger.info(f"正在获取程序 '{program_id}' 的元数据...")
    metadata = _api_get_json(f"{server_url}/programs/{program_id}/metadata")
    logger.info(f"程序名称: {metadata.get('name', program_id)}")
    logger.info(f"版本: {metadata.get('version', 'unknown')}")

    # 获取依赖列表
    logger.info(f"正在获取依赖信息...")
    req_data = _api_get_json(f"{server_url}/programs/{program_id}/requirements")
    requirements = req_data.get("requirements", [])

    # 下载程序文件（ZIP格式）
    logger.info(f"正在下载程序文件...")
    zip_data = _api_get(f"{server_url}/programs/{program_id}/download")

    # 解压到缓存目录
    if program_cache_dir.exists():
        shutil.rmtree(program_cache_dir)
    program_cache_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(io.BytesIO(zip_data), "r") as zipf:
        zipf.extractall(program_cache_dir)
    logger.info(f"程序文件已解压到: {program_cache_dir}")

    # 安装依赖
    _install_requirements(requirements, program_cache_dir)

    # 保存元数据
    meta_path = program_cache_dir / "_hupdate_meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({
            "server": server_url,
            "program_id": program_id,
            "metadata": metadata,
            "requirements": requirements
        }, f, ensure_ascii=False, indent=2)

    logger.info(f"程序 '{program_id}' 下载完成")
    return metadata


def run(server: str, port: int = 7789, program_id: str = None):
    """
    从远端服务器加载并运行程序

    Args:
        server: 服务器IP地址或主机名
        port: 服务器端口号，默认7789
        program_id: 程序ID
    """
    if program_id is None:
        raise ValueError("必须指定 program_id")

    # 构建服务器URL
    server_url = f"http://{server}:{port}".rstrip("/")
    logger.info(f"正在连接服务器: {server_url}")
    logger.info(f"程序ID: {program_id}")

    # 设置缓存目录
    program_cache_dir = CACHE_DIR / program_id

    # 下载程序
    metadata = _download_program(server_url, program_id, program_cache_dir)

    # 确定入口文件
    entry_file = metadata.get("entry", "main.py")
    entry_path = program_cache_dir / entry_file

    if not entry_path.exists():
        raise FileNotFoundError(f"入口文件 '{entry_file}' 不存在")

    logger.info(f"正在执行: {entry_path}")
    logger.info("=" * 50)

    # 将程序目录添加到 sys.path 并执行
    sys.path.insert(0, str(program_cache_dir))
    try:
        # 动态加载并执行入口模块
        module_name = entry_file.replace(".py", "").replace("/", ".").replace("\\", ".")
        spec = importlib.util.spec_from_file_location(module_name, str(entry_path))
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        # 如果有 main 函数则调用
        if hasattr(module, "main"):
            module.main()
    except Exception as e:
        logger.error(f"程序执行出错: {e}")
        raise
    finally:
        # 清理 sys.path
        if str(program_cache_dir) in sys.path:
            sys.path.remove(str(program_cache_dir))

    logger.info("=" * 50)
    logger.info("程序执行完成")


if __name__ == "__main__":
    # 命令行入口
    import argparse
    parser = argparse.ArgumentParser(description="HUpdate 热更新客户端")
    parser.add_argument("server", help="服务器地址")
    parser.add_argument("-p", "--port", type=int, default=7789, help="服务器端口")
    parser.add_argument("program_id", help="程序ID")
    args = parser.parse_args()
    run(args.server, args.port, args.program_id)
