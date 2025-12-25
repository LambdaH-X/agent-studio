# Nginx反向代理服务Dockerfile
FROM docker.xuanyuan.run/nginx:alpine

# 复制nginx配置文件
COPY nginx.conf /etc/nginx/nginx.conf

# 创建日志目录
RUN mkdir -p /var/log/nginx

# 暴露端口
EXPOSE 80 8080

# 启动nginx服务
CMD ["nginx", "-g", "daemon off;"]