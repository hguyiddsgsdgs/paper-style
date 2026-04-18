# 镜像构建

## 基本环境

**框架及版本**
- Python 3.10+
- FastAPI 0.136.0
- Uvicorn 0.24.0+
- MCP (Model Context Protocol) 1.0.0+
- Anthropic SDK 0.40.0+

**CUDA版本**
- 不需要CUDA（纯CPU应用）

**操作系统**
- Ubuntu 20.04/22.04 或兼容Linux发行版

## 构建过程

### 代码Clone

```bash
cd /root
git clone https://github.com/yourusername/paper-style.git
cd paper-style
```

> **注意**: 请将 `yourusername` 替换为你的实际GitHub用户名

### 依赖安装

#### 1. 系统依赖安装

```bash
# 更新包管理器
apt-get update

# 安装Python和基础工具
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

#### 2. Python依赖安装

```bash
# 升级pip
pip3 install --upgrade pip

# 方式1：使用pip安装（推荐）
pip3 install -e .

# 方式2：使用uv安装（更快）
pip3 install uv
uv pip install -e .

# 确保HTTP服务器依赖已安装
pip3 install fastapi uvicorn[standard] python-multipart
```

#### 3. 创建必要目录

```bash
mkdir -p output temp/uploads
```

## 环境验证代码

执行命令: `python3 test_env.py`

**验证内容**:
- Python版本检查（>= 3.10）
- 所有必需依赖包检查
- 项目目录结构验证
- LaTeX安装检查（可选）
- 模块导入测试
- 服务器初始化测试

**预期输出**:
```
============================================================
Paper Style MCP - Environment Validation
============================================================

Checking Python version...
✅ Python 3.10.x

Checking dependencies...
✅ fastapi
✅ uvicorn
✅ mcp
✅ anthropic
✅ matplotlib
✅ seaborn
✅ pillow
✅ requests
✅ pydantic
✅ numpy
✅ pandas

Checking project structure...
✅ src/paper_style_mcp
✅ src/paper_style_mcp/http_server.py
✅ src/paper_style_mcp/parser.py
✅ templates
✅ output
✅ temp

Checking LaTeX installation...
✅ pdfTeX 3.x

Testing module import...
✅ paper_style_mcp.http_server imported successfully

Testing server initialization...
✅ FastAPI app initialized successfully
   Available endpoints: 11

============================================================
Validation Summary
============================================================
✅ PASS: Python Version
✅ PASS: Dependencies
✅ PASS: Project Structure
✅ PASS: LaTeX
✅ PASS: Module Import
✅ PASS: Server Initialization

Total: 6/6 checks passed

🎉 Environment validation successful!
You can now start the server with: python3 start.py
```

## 服务启动

### 启动命令

```bash
# 方式1：使用启动脚本（推荐）
bash start.sh

# 方式2：使用Python脚本
python3 start.py

# 方式3：直接使用uvicorn
export PYTHONPATH=/root/paper-style/src:$PYTHONPATH
uvicorn paper_style_mcp.http_server:app --host 0.0.0.0 --port 6006
```

### 服务验证

服务启动后，执行以下命令验证：

```bash
# 健康检查
curl http://localhost:6006/health

# 预期输出
{"status":"healthy","service":"paper-style-mcp"}

# 获取配置信息
curl http://localhost:6006/config

# 预期输出（JSON格式的完整配置）
{
  "server": {
    "url": "http://localhost:6006",
    "protocol": "http",
    "version": "0.1.0"
  },
  "endpoints": {
    "generate_paper": "http://localhost:6006/generate_paper",
    ...
  }
}
```

## 端口配置

- **默认端口**: 6006（AutoDL Web UI支持）
- **备选端口**: 6008
- **配置方式**: 通过环境变量 `PORT` 修改

```bash
export PORT=6008
bash start.sh
```

## 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `HOST` | `0.0.0.0` | 服务监听地址 |
| `PORT` | `6006` | 服务端口 |
| `ANTHROPIC_API_KEY` | - | Anthropic API密钥（可选） |
| `SERVER_URL` | `http://localhost:6006` | 服务器URL |
| `PYTHONPATH` | - | Python模块搜索路径 |

## 完整构建脚本

```bash
#!/bin/bash
# AutoDL镜像构建完整脚本

set -e

echo "=========================================="
echo "Paper Style MCP - 镜像构建"
echo "=========================================="

# 1. 更新系统
apt-get update

# 2. 安装系统依赖
apt-get install -y python3.10 python3-pip git wget curl \
    texlive-latex-base texlive-latex-extra \
    texlive-fonts-recommended texlive-fonts-extra \
    texlive-bibtex-extra

# 3. Clone代码
cd /root
git clone https://github.com/yourusername/paper-style.git
cd paper-style

# 4. 安装Python依赖
pip3 install --upgrade pip
pip3 install -e .

# 5. 创建必要目录
mkdir -p output temp/uploads

# 6. 验证环境
python3 test_env.py

# 7. 测试服务启动
echo "Testing server startup..."
python3 start.py &
SERVER_PID=$!
sleep 5

# 8. 验证服务
curl http://localhost:6006/health

# 9. 停止测试服务
kill $SERVER_PID

echo "=========================================="
echo "✅ 镜像构建完成！"
echo "=========================================="
echo "启动服务: bash start.sh"
echo "访问文档: http://localhost:6006/docs"
```

## 故障排查

### 问题1: 依赖安装失败

```bash
# 清理pip缓存
pip3 cache purge

# 使用国内镜像源
pip3 install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题2: 端口被占用

```bash
# 检查端口占用
lsof -i :6006

# 使用其他端口
export PORT=6008
bash start.sh
```

### 问题3: 模块导入错误

```bash
# 设置PYTHONPATH
export PYTHONPATH=/root/paper-style/src:$PYTHONPATH

# 验证导入
python3 -c "from paper_style_mcp import http_server; print('OK')"
```

### 问题4: LaTeX编译失败

```bash
# 检查LaTeX安装
pdflatex --version

# 重新安装
apt-get install --reinstall texlive-latex-base
```

## 镜像审核标准

根据AutoDL要求，本镜像满足以下标准：

1. ✅ **代码位置**: 代码位于 `/root/paper-style` 目录
2. ✅ **环境验证**: 提供 `test_env.py` 脚本验证环境配置
3. ✅ **可执行代码**: 所有脚本可正常执行
4. ✅ **端口支持**: 使用AutoDL支持的6006端口
5. ✅ **文档完整**: 提供完整的构建和使用文档
6. ✅ **依赖明确**: 所有依赖在 `pyproject.toml` 中声明

## 技术支持

- **项目地址**: https://github.com/yourusername/paper-style
- **问题反馈**: 提交Issue到GitHub仓库
- **使用文档**: 查看 `README_HTTP.md` 和 `BUILD.md`
