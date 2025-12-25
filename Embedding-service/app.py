from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import uvicorn
import os

app = FastAPI()

MODEL_NAME = "BAAI/bge-small-zh-v1.5"
# 优先使用本地模型路径，如果不存在或不完整则从国内镜像源加载
LOCAL_MODEL_PATH = "./model/bge-small-zh-v1.5"

def is_model_complete(model_path):
    """检查模型目录是否包含必需的权重文件"""
    if not os.path.exists(model_path) or not os.path.isdir(model_path):
        return False
    # 检查是否存在模型权重文件
    required_files = ["pytorch_model.bin", "model.safetensors"]
    for file in required_files:
        if os.path.exists(os.path.join(model_path, file)):
            return True
    return False

# 在Docker构建时优先设置国内镜像源
print("设置国内镜像源下载模型...")
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# 尝试使用本地模型，如果不完整则使用国内镜像源下载
if is_model_complete(LOCAL_MODEL_PATH):
    print(f"使用本地模型: {LOCAL_MODEL_PATH}")
    model = SentenceTransformer(LOCAL_MODEL_PATH)
else:
    print(f"本地模型不完整，从国内镜像源下载: {MODEL_NAME}")
    
    try:
        print("使用国内镜像源下载模型...")
        model = SentenceTransformer(MODEL_NAME)
        print("模型下载成功！")
        
        # 保存模型到本地，避免下次重新下载
        model.save(LOCAL_MODEL_PATH)
        print(f"模型已保存到: {LOCAL_MODEL_PATH}")
    except Exception as e:
        print(f"国内镜像源下载失败: {e}")
        print("尝试备用方案...")
        
        # 备用方案：使用Hugging Face官方源
        try:
            print("尝试使用Hugging Face官方源...")
            if "HF_ENDPOINT" in os.environ:
                del os.environ["HF_ENDPOINT"]
            model = SentenceTransformer(MODEL_NAME)
            print("使用Hugging Face官方源加载成功！")
            
            # 保存模型到本地
            model.save(LOCAL_MODEL_PATH)
            print(f"模型已保存到: {LOCAL_MODEL_PATH}")
        except Exception as e2:
            print(f"所有下载方法都失败: {e2}")
            print("请检查网络连接或使用代理")
            raise


class EmbeddingRequest(BaseModel):
    input: list[str]


@app.get("/health")
async def health():
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/embeddings")
async def create_embeddings(req: EmbeddingRequest):
    # normalize_embeddings=True 方便后续用余弦相似度
    vectors = model.encode(req.input, normalize_embeddings=True)
    data = [
        {"index": idx, "embedding": vec.tolist()}
        for idx, vec in enumerate(vectors)
    ]
    return {"data": data, "model": MODEL_NAME}


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=9000)

