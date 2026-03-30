"""FastAPI工单系统 - 启动测试版本"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="FastAPI工单系统",
    description="基于FastAPI的企业级工单管理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查"""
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
        "说明": "这是一个测试版本，中文界面已加载！",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
