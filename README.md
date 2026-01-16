# PDF Parser 微服务

## 功能

快速解析数字 PDF，提取文本内容。使用 pdfplumber 库，适合 90% 的简历 PDF。

## 安装

```bash
cd /home/user/pdf-parser-service

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

## 运行

### 开发模式
```bash
python app.py
```

### 生产模式（使用 gunicorn）
```bash
gunicorn -w 4 -b 0.0.0.0:8080 app:app
```

## API 接口

### 1. 健康检查
```bash
GET /health

返回:
{
  "status": "ok",
  "service": "pdf-parser"
}
```

### 2. 解析 PDF
```bash
POST /parse
Content-Type: multipart/form-data

参数:
- file: PDF 文件

返回:
{
  "success": true,
  "text": "提取的文本内容...",
  "pages": 2,
  "duration_ms": 1234,
  "file_size": 102400,
  "method": "pdfplumber"
}
```

### 3. 分析 PDF 类型
```bash
POST /analyze
Content-Type: multipart/form-data

参数:
- file: PDF 文件

返回:
{
  "success": true,
  "pages": 2,
  "is_scanned": false,
  "sample_text_length": 1500,
  "has_images": false
}
```

## Docker 部署（可选）

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8080

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8080", "app:app"]
```

```bash
# 构建镜像
docker build -t pdf-parser-service .

# 运行容器
docker run -d -p 8080:8080 pdf-parser-service
```

## 测试

```bash
# 测试健康检查
curl http://localhost:8080/health

# 测试解析 PDF
curl -X POST http://localhost:8080/parse \
  -F "file=@/path/to/resume.pdf"

# 测试分析 PDF
curl -X POST http://localhost:8080/analyze \
  -F "file=@/path/to/resume.pdf"
```

## 部署到云服务

### Railway.app（推荐 - 免费且简单）
1. 注册 Railway.app
2. 连接 GitHub 仓库
3. 自动检测 Python 项目并部署
4. 获取公网 URL: `https://your-service.railway.app`

### Render.com
1. 注册 Render.com
2. 创建 Web Service
3. 连接仓库并部署
4. 获取公网 URL

### Vercel Serverless Functions
虽然 Vercel 主要支持 Node.js，但也支持 Python：
```python
# api/parse.py
from http.server import BaseHTTPRequestHandler
import pdfplumber
# ... 实现逻辑
```

## 性能优化

- 使用 gunicorn 多进程提升并发
- 添加 Redis 缓存重复文件
- 限制文件大小（如 10MB）
- 设置超时时间（如 30秒）

## 安全建议

- 添加 API Key 认证
- 限制请求频率（Rate Limiting）
- 文件大小限制
- 文件类型验证
