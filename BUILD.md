# Paper Style MCP - AutoDL 镜像构建指南

## 基本环境

- **框架**: Python 3.10+, FastAPI, MCP
- **CUDA版本**: 不需要（纯CPU应用）
- **Python版本**: 3.10 或更高
- **操作系统**: Ubuntu 20.04/22.04 或兼容系统

## 构建过程

### 1. 代码Clone

```bash
cd /root
git clone https://github.com/yourusername/paper-style.git
cd paper-style
```

> 注意：请将 `yourusername` 替换为你的实际GitHub用户名

### 2. 依赖安装

#### 2.1 系统依赖

```bash
# 更新包管理器
apt-get update

# 安装基础工具
apt-get install -y \
    python3.10 \
    python3-pip \
    git \
    wget \
    curl

# 安装LaTeX（可选，用于PDF编译）
apt-get install -y \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-fonts-extra \
    texlive-bibtex-extra
```

#### 2.2 Python依赖

```bash
# 升级pip
pip3 install --upgrade pip

# 安装uv（推荐的包管理器）
pip3 install uv

# 使用uv安装项目依赖
uv pip install -e .

# 或使用传统pip安装
pip3 install -e .

# 额外安装HTTP服务器依赖
pip3 install fastapi uvicorn[standard]
```

#### 2.3 验证安装

```bash
# 运行环境验证脚本
python3 test_env.py
```

预期输出应显示所有检查项通过：
```
✅ Python Version
✅ Dependencies
✅ Project Structure
✅ LaTeX
✅ Module Import
✅ Server Initialization

Total: 6/6 checks passed
🎉 Environment validation successful!
```

## 环境验证代码

执行命令: `python3 test_env.py`

该脚本会检查：
- Python版本（>= 3.10）
- 所有必需的Python包
- 项目目录结构
- LaTeX安装（可选）
- 模块导入
- 服务器初始化

## 服务启动

### 启动命令

```bash
# 方式1：使用启动脚本（推荐）
bash start.sh

# 方式2：直接使用Python
python3 start.py

# 方式3：使用uvicorn直接启动
cd /root/paper-style
export PYTHONPATH=/root/paper-style/src:$PYTHONPATH
uvicorn paper_style_mcp.http_server:app --host 0.0.0.0 --port 6006
```

### 端口配置

服务默认运行在 **6006** 端口（AutoDL支持的Web UI端口）

可通过环境变量修改：
```bash
export PORT=6008  # 使用6008端口
bash start.sh
```

### 验证服务运行

服务启动后，访问以下端点验证：

1. **健康检查**: `http://localhost:6006/health`
2. **配置信息**: `http://localhost:6006/config`
3. **API文档**: `http://localhost:6006/docs`

## 客户端配置

服务启动后，访问 `http://your-server:6006/config` 获取完整的客户端配置JSON：

```json
{
  "server": {
    "url": "http://localhost:6006",
    "protocol": "http",
    "version": "0.1.0"
  },
  "endpoints": {
    "generate_paper": "http://localhost:6006/generate_paper",
    "parse_manuscript": "http://localhost:6006/parse_manuscript",
    "generate_figures": "http://localhost:6006/generate_figures",
    "find_citations": "http://localhost:6006/find_citations",
    "compile_latex": "http://localhost:6006/compile_latex",
    "upload": "http://localhost:6006/upload"
  },
  "usage": {
    "description": "Paper Style MCP - Convert manuscripts to publication-ready papers",
    "example": {
      "method": "POST",
      "url": "http://localhost:6006/generate_paper",
      "body": {
        "manuscript_path": "/path/to/manuscript.txt",
        "template": "cvpr",
        "output_name": "my_paper",
        "anthropic_api_key": "your-api-key"
      }
    }
  }
}
```

## API使用示例

### 1. 上传手稿文件

```bash
curl -X POST http://localhost:6006/upload \
  -F "file=@manuscript.txt"
```

### 2. 生成论文

```bash
curl -X POST http://localhost:6006/generate_paper \
  -H "Content-Type: application/json" \
  -d '{
    "manuscript_path": "/root/paper-style/temp/uploads/manuscript.txt",
    "template": "cvpr",
    "output_name": "my_paper",
    "anthropic_api_key": "your-api-key"
  }'
```

### 3. 解析手稿

```bash
curl -X POST http://localhost:6006/parse_manuscript \
  -H "Content-Type: application/json" \
  -d '{
    "manuscript_path": "/root/paper-style/temp/uploads/manuscript.txt"
  }'
```

## 目录结构

```
/root/paper-style/
├── src/
│   └── paper_style_mcp/
│       ├── __init__.py
│       ├── http_server.py          # HTTP服务器（新增）
│       ├── server.py                # 原MCP服务器
│       ├── parser.py
│       ├── latex_generator.py
│       ├── figure_generator.py
│       ├── architecture_generator.py
│       ├── reference_finder.py
│       └── compiler.py
├── templates/                       # LaTeX模板
│   └── cvpr/
├── output/                          # 生成的论文输出
├── temp/                            # 临时文件
│   └── uploads/                     # 上传的文件
├── examples/                        # 示例文件
├── start.py                         # Python启动脚本
├── start.sh                         # Bash启动脚本
├── test_env.py                      # 环境验证脚本
├── pyproject.toml                   # 项目配置
└── README.md                        # 项目说明
```

## 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `HOST` | `0.0.0.0` | 服务监听地址 |
| `PORT` | `6006` | 服务端口 |
| `ANTHROPIC_API_KEY` | - | Anthropic API密钥（可选） |
| `SERVER_URL` | `http://localhost:6006` | 服务器URL |

## 故障排查

### 问题1：端口被占用

```bash
# 检查端口占用
lsof -i :6006

# 使用其他端口
export PORT=6008
bash start.sh
```

### 问题2：依赖安装失败

```bash
# 清理pip缓存
pip3 cache purge

# 重新安装
pip3 install --no-cache-dir -e .
```

### 问题3：LaTeX编译失败

```bash
# 检查LaTeX安装
pdflatex --version

# 重新安装LaTeX
apt-get install --reinstall texlive-latex-base
```

### 问题4：模块导入错误

```bash
# 设置PYTHONPATH
export PYTHONPATH=/root/paper-style/src:$PYTHONPATH

# 验证
python3 -c "from paper_style_mcp import http_server; print('OK')"
```

## 性能优化

### 1. 使用Gunicorn（生产环境）

```bash
pip3 install gunicorn

gunicorn paper_style_mcp.http_server:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:6006
```

### 2. 启用日志

```bash
export LOG_LEVEL=info
python3 start.py
```

## 安全建议

1. **API密钥管理**: 使用环境变量存储API密钥，不要硬编码
2. **访问控制**: 在生产环境中配置防火墙规则
3. **HTTPS**: 建议使用反向代理（如Nginx）配置HTTPS
4. **文件上传限制**: 限制上传文件大小和类型

## 技术支持

- **项目地址**: https://github.com/yourusername/paper-style
- **问题反馈**: 提交Issue到GitHub仓库
- **文档**: 查看README.md获取更多信息

## 更新日志

### v0.1.0 (2026-04-18)
- ✅ 添加HTTP服务器支持
- ✅ 支持AutoDL平台部署
- ✅ 添加配置端点
- ✅ 添加环境验证脚本
- ✅ 添加启动脚本
