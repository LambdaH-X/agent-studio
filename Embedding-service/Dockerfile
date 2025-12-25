FROM docker.xuanyuan.run/python:3.11-slim

WORKDIR /app

# 设置国内镜像源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
# 复制本地模型目录到容器中（如果存在）
COPY model/ ./model/

EXPOSE 9000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "9000"]

