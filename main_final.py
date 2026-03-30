"""
完全独立的启动文件
直接导入简化路由
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# 确保能找到模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 直接导入简化路由
from api.v1.auth_simple import router as auth_router
from api.v1.ticket_simple import router as ticket_router

print("✓ 简化路由导入成功")

app = FastAPI(
    title="FastAPI工单系统",
    description="基于FastAPI的企业级工单管理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

print("✓ FastAPI应用创建成功")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("✓ CORS中间件配置成功")

app.include_router(auth_router, prefix="/api/v1")
app.include_router(ticket_router, prefix="/api/v1")
print("✓ API路由已注册")


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "FastAPI工单系统",
        "version": "1.0.0",
    }


@app.get("/", tags=["根路径"])
async def root():
    """根路径"""
    return {
        "message": "欢迎使用FastAPI工单系统",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "说明": "这是英文简化版，接口是完整的！",
    }


print("✓ 应用启动中...")
print("✓ 访问 http://localhost:8000/docs 查看API文档")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
