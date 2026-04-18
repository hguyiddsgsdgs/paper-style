# Paper Style MCP - AutoDL部署版本

这是Paper Style MCP的HTTP服务器版本，专为AutoDL平台部署优化。

## 快速开始

### 1. 环境验证

```bash
python3 test_env.py
```

### 2. 启动服务

```bash
# 方式1：使用启动脚本
bash start.sh

# 方式2：使用Python脚本
python3 start.py
```

### 3. 访问服务

- **健康检查**: http://localhost:6006/health
- **配置信息**: http://localhost:6006/config
- **API文档**: http://localhost:6006/docs

## 主要变更

相比原版MCP服务器，HTTP版本的主要变更：

1. ✅ **通信协议**: stdio → HTTP/REST API
2. ✅ **端口**: 使用AutoDL支持的6006端口
3. ✅ **配置端点**: `/config` 返回客户端配置JSON
4. ✅ **文件上传**: 支持通过HTTP上传手稿文件
5. ✅ **API文档**: 自动生成的Swagger文档
6. ✅ **健康检查**: `/health` 端点用于监控

## API端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 服务信息 |
| `/health` | GET | 健康检查 |
| `/config` | GET | 客户端配置 |
| `/tools` | GET | 工具列表 |
| `/docs` | GET | API文档 |
| `/upload` | POST | 上传文件 |
| `/generate_paper` | POST | 生成论文 |
| `/parse_manuscript` | POST | 解析手稿 |
| `/generate_figures` | POST | 生成图表 |
| `/find_citations` | POST | 查找引用 |
| `/compile_latex` | POST | 编译LaTeX |

## 使用示例

### Python客户端

```python
import requests

# 获取配置
config = requests.get("http://localhost:6006/config").json()
print(config)

# 上传文件
with open("manuscript.txt", "rb") as f:
    response = requests.post(
        "http://localhost:6006/upload",
        files={"file": f}
    )
    print(response.json())

# 生成论文
response = requests.post(
    "http://localhost:6006/generate_paper",
    json={
        "manuscript_path": "/path/to/manuscript.txt",
        "template": "cvpr",
        "output_name": "my_paper"
    }
)
print(response.json())
```

### cURL

```bash
# 健康检查
curl http://localhost:6006/health

# 获取配置
curl http://localhost:6006/config

# 上传文件
curl -X POST http://localhost:6006/upload \
  -F "file=@manuscript.txt"

# 生成论文
curl -X POST http://localhost:6006/generate_paper \
  -H "Content-Type: application/json" \
  -d '{
    "manuscript_path": "/path/to/manuscript.txt",
    "template": "cvpr",
    "output_name": "my_paper"
  }'
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `HOST` | `0.0.0.0` | 监听地址 |
| `PORT` | `6006` | 监听端口 |
| `ANTHROPIC_API_KEY` | - | API密钥 |
| `SERVER_URL` | `http://localhost:6006` | 服务器URL |

## 部署到AutoDL

详细的部署指南请参考 [BUILD.md](BUILD.md)

### 快速部署步骤

1. Clone代码到 `/root/paper-style`
2. 安装依赖: `pip3 install -e .`
3. 验证环境: `python3 test_env.py`
4. 启动服务: `bash start.sh`

## 测试

```bash
# 运行环境验证
python3 test_env.py

# 运行客户端测试
python3 test_client.py

# 测试特定端点
python3 test_client.py http://your-server:6006
```

## 文件说明

- `http_server.py` - HTTP服务器实现
- `start.py` - Python启动脚本
- `start.sh` - Bash启动脚本
- `test_env.py` - 环境验证脚本
- `test_client.py` - 客户端测试脚本
- `BUILD.md` - 详细构建指南

## 原MCP服务器

原始的stdio MCP服务器仍然保留在 `server.py` 中，可以继续用于Claude Desktop集成。

## 技术栈

- **Web框架**: FastAPI
- **ASGI服务器**: Uvicorn
- **MCP协议**: Model Context Protocol
- **AI**: Anthropic Claude
- **图表**: Matplotlib, Seaborn
- **LaTeX**: pdflatex

## 许可证

MIT License

## 更多信息

详细文档请参考主 [README.md](README.md)
