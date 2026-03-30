"""简化版FastAPI工单系统主应用 - 使用模拟数据，无需数据库"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 导入我们创建的简化路由
from api.v1.auth_simple import router as auth_router
from api.v1.ticket_simple import router as ticket_router

# 创建FastAPI应用实例
app = FastAPI(
    title="FastAPI工单系统 (简化版)",
    description="基于FastAPI的企业级工单管理系统 - 简化版本，使用模拟数据",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册API路由
app.include_router(auth_router, prefix="/api/v1")
app.include_router(ticket_router, prefix="/api/v1")


@app.get("/", tags=["根路径"])
async def root():
    """根路径"""
    return {
        "message": "欢迎使用FastAPI工单系统 (简化版)",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "FastAPI工单系统 (简化版)",
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
