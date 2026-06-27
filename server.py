"""
HUpdate 热更新服务端
提供程序的注册、管理和分发功能
"""

import os
import json
import zipfile
import io
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("hupdate.server")

# 程序存储根目录
PROGRAMS_DIR = Path(__file__).parent / "programs"

app = FastAPI(
    title="HUpdate Server",
    description="热更新代码分发服务器",
    version="1.0.0"
)


def get_program_dir(program_id: str) -> Path:
    """获取程序目录路径"""
    return PROGRAMS_DIR / program_id


def get_metadata_path(program_id: str) -> Path:
    """获取程序元数据文件路径"""
    return get_program_dir(program_id) / "metadata.json"


def load_metadata(program_id: str) -> dict:
    """加载程序元数据"""
    meta_path = get_metadata_path(program_id)
    if not meta_path.exists():
        raise HTTPException(status_code=404, detail=f"程序 '{program_id}' 不存在")
    with open(meta_path, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/")
async def root():
    """服务器状态检查"""
    return {
        "service": "HUpdate Server",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/programs")
async def list_programs():
    """列出所有可用程序"""
    programs = []
    if PROGRAMS_DIR.exists():
        for item in PROGRAMS_DIR.iterdir():
            if item.is_dir():
                meta_path = item / "metadata.json"
                if meta_path.exists():
                    try:
                        with open(meta_path, "r", encoding="utf-8") as f:
                            meta = json.load(f)
                        programs.append({
                            "id": item.name,
                            "name": meta.get("name", item.name),
                            "version": meta.get("version", "unknown"),
                            "description": meta.get("description", "")
                        })
                    except (json.JSONDecodeError, IOError):
                        continue
    return {"programs": programs}


@app.get("/programs/{program_id}/metadata")
async def get_program_metadata(program_id: str):
    """获取程序元数据"""
    return load_metadata(program_id)


@app.get("/programs/{program_id}/file")
async def get_program_file(program_id: str, path: str):
    """获取程序的单个文件"""
    program_dir = get_program_dir(program_id)
    if not program_dir.exists():
        raise HTTPException(status_code=404, detail=f"程序 '{program_id}' 不存在")

    file_path = program_dir / path
    # 安全检查：防止路径遍历攻击
    try:
        file_path = file_path.resolve()
        program_dir_resolved = program_dir.resolve()
        if not str(file_path).startswith(str(program_dir_resolved)):
            raise HTTPException(status_code=403, detail="禁止访问该路径")
    except (ValueError, OSError):
        raise HTTPException(status_code=400, detail="无效的文件路径")

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail=f"文件 '{path}' 不存在")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    return {"path": path, "content": content}


@app.get("/programs/{program_id}/download")
async def download_program(program_id: str):
    """打包下载整个程序（ZIP格式）"""
    program_dir = get_program_dir(program_id)
    if not program_dir.exists():
        raise HTTPException(status_code=404, detail=f"程序 '{program_id}' 不存在")

    # 创建内存中的ZIP文件
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file_path in program_dir.rglob("*"):
            if file_path.is_file():
                arcname = str(file_path.relative_to(program_dir)).replace("\\", "/")
                zipf.write(file_path, arcname)

    zip_buffer.seek(0)
    logger.info(f"程序 '{program_id}' 已打包下载")
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={program_id}.zip"}
    )


@app.get("/programs/{program_id}/requirements")
async def get_program_requirements(program_id: str):
    """获取程序的依赖列表"""
    program_dir = get_program_dir(program_id)
    if not program_dir.exists():
        raise HTTPException(status_code=404, detail=f"程序 '{program_id}' 不存在")

    req_path = program_dir / "requirements.txt"
    requirements = []
    if req_path.exists():
        with open(req_path, "r", encoding="utf-8") as f:
            requirements = [
                line.strip() for line in f.readlines()
                if line.strip() and not line.strip().startswith("#")
            ]

    return {"program_id": program_id, "requirements": requirements}


def start_server(host: str = "0.0.0.0", port: int = None):
    """启动服务器"""
    # 从环境变量读取端口，默认为 7789
    if port is None:
        port = int(os.environ.get("HUPDATE_PORT", 7789))
    # 确保程序目录存在
    PROGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"HUpdate 服务器启动于 http://{host}:{port}")
    logger.info(f"程序目录: {PROGRAMS_DIR}")
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    start_server()
