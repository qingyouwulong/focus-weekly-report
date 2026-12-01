FROM python:3.13-slim

WORKDIR /app

# 用国内镜像源装依赖，避免 docker build 卡在 PyPI 超时
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY app ./app

# 数据目录：容器内固定为 /app/data，由 docker-compose 挂载到宿主机
RUN mkdir -p /app/data

EXPOSE 8000

# 监听 0.0.0.0 而不是 127.0.0.1，否则容器外（宿主机 / 小程序）访问不到
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
