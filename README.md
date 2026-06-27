# HUpdate - Python 热更新工具

一个轻量级的 Python 热更新工具，允许客户端从远端服务器动态加载并执行代码。

## 特性

- 🚀 **简单调用**: 一行代码即可加载远端程序
- 📦 **自动依赖**: 自动检测并安装程序依赖
- 🔄 **模块支持**: 支持多文件模块的导入和使用
- 💾 **本地缓存**: 下载的程序会缓存到本地，提高加载速度
- 🔒 **安全机制**: 路径遍历保护，安全的代码执行环境

## 快速开始

### 安装依赖

```bash
pip install fastapi uvicorn requests
```

### 启动服务器

```bash
python server.py
```

服务器默认在 `0.0.0.0:7789` 启动。

### 在客户端使用

```python
from client import run

# 基本用法
run("127.0.0.1", port=7789, program_id="hello")

# 使用默认端口
run("192.168.1.100", program_id="my_program")
```

### 命令行使用

```bash
python client.py 127.0.0.1 -p 7789 hello
```

## 项目结构

```
hupdate/
├── server.py          # 服务端代码
├── client.py          # 客户端代码
├── test.py            # 集成测试
├── README.md          # 项目说明
└── programs/          # 程序存储目录
    ├── hello/         # Hello World 示例
    │   ├── metadata.json
    │   └── main.py
    ├── multi_module/  # 多模块示例
    │   ├── metadata.json
    │   ├── main.py
    │   ├── math_ops.py
    │   └── utils.py
    └── with_deps/     # 依赖管理示例
        ├── metadata.json
        ├── main.py
        └── requirements.txt
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 服务器状态 |
| `/programs` | GET | 列出所有程序 |
| `/programs/{id}/metadata` | GET | 获取程序元数据 |
| `/programs/{id}/file?path=x` | GET | 获取单个文件 |
| `/programs/{id}/download` | GET | 下载程序(ZIP) |
| `/programs/{id}/requirements` | GET | 获取依赖列表 |

## 创建新程序

1. 在 `programs/` 下创建新目录
2. 创建 `metadata.json`:

```json
{
    "name": "程序名称",
    "version": "1.0.0",
    "description": "程序描述",
    "author": "作者",
    "entry": "main.py"
}
```

3. 创建程序文件（如 `main.py`）
4. 如有外部依赖，创建 `requirements.txt`

## 运行测试

```bash
python test.py
```

## License

MIT
