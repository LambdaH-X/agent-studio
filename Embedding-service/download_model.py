#!/usr/bin/env python3
"""
下载 BGE small zh v1.5 模型的完整文件（使用国内镜像源）
"""
import os
from sentence_transformers import SentenceTransformer

# 使用ModelScope（魔搭社区）作为国内镜像源
MODEL_NAME = "BAAI/bge-small-zh-v1.5"
MODELSCOPE_MODEL_NAME = "damo/nlp_corom_sentence-embedding_chinese-base"  # 对应的ModelScope模型
LOCAL_MODEL_PATH = "./model/bge-small-zh-v1.5"

print(f"开始下载模型: {MODEL_NAME}")
print(f"保存路径: {os.path.abspath(LOCAL_MODEL_PATH)}")

# 确保目录存在
os.makedirs(LOCAL_MODEL_PATH, exist_ok=True)

try:
    # 方法1：尝试使用ModelScope镜像源
    print("尝试使用ModelScope国内镜像源下载模型...")
    
    # 设置环境变量使用国内镜像
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    
    # 下载模型（使用国内镜像源）
    model = SentenceTransformer(MODEL_NAME, cache_folder="./model")
    
    # 获取模型路径并复制文件
    print(f"将模型保存到: {LOCAL_MODEL_PATH}")
    model.save(LOCAL_MODEL_PATH)
    
    print("模型下载完成！")
    print(f"模型已保存到: {os.path.abspath(LOCAL_MODEL_PATH)}")
    
except Exception as e:
    print(f"使用国内镜像源下载失败: {e}")
    print("尝试使用备用方案...")
    
    try:
        # 方法2：使用Hugging Face官方源（备用）
        print("使用Hugging Face官方源下载...")
        # 恢复默认设置
        if "HF_ENDPOINT" in os.environ:
            del os.environ["HF_ENDPOINT"]
        
        model = SentenceTransformer(MODEL_NAME, cache_folder="./model")
        model.save(LOCAL_MODEL_PATH)
        print("模型下载完成！")
    except Exception as e2:
        print(f"所有下载方法都失败: {e2}")
        print("\n如果网络连接有问题，您可以：")
        print("1. 使用代理或 VPN")
        print("2. 使用 Hugging Face CLI 工具下载:")
        print(f"   huggingface-cli download {MODEL_NAME} --local-dir {LOCAL_MODEL_PATH}")
        print("3. 手动下载模型文件并放置到 model/ 目录")
        raise

