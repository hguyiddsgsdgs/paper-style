# 快速开始指南

## 本地测试（开发环境）

```bash
# 1. 安装依赖
pip install -e .

# 2. 启动服务
python3 start.py

# 3. 访问服务
# 浏览器打开: http://localhost:6006/docs
```

## AutoDL部署

```bash
# 1. Clone代码
cd /root
git clone https://github.com/yourusername/paper-style.git
cd paper-style

# 2. 安装依赖
pip3 install -e .

# 3. 验证环境
python3 test_env.py

# 4. 启动服务
bash start.sh
```

## 测试服务

```bash
# 健康检查
curl http://localhost:6006/health

# 获取配置
curl http://localhost:6006/config

# 查看API文档
# 浏览器访问: http://localhost:6006/docs
```

## 使用示例

```python
import requests

# 上传文件
with open("manuscript.txt", "rb") as f:
    response = requests.post(
        "http://localhost:6006/upload",
        files={"file": f}
    )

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

详细文档请查看：
- **BUILD.md** - 镜像构建指南
- **README_HTTP.md** - HTTP版本说明
- **SUMMARY.md** - 完整总结
