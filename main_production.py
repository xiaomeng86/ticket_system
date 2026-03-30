"""
FastAPI工单系统 - 最终落地版本
连接本地MySQL和Redis
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

# 导入核心模块
from core.handler import exception_handlers
from core.config import settings

# 导入数据库模块
from db.session import engine

# 导入API路由
try:
    from api.v1 import auth
    from api.v1 import ticket
    API_ROUTER_AVAILABLE = True
except ImportError as e:
    print(f"API路由导入失败: {e}")
    API_ROUTER_AVAILABLE = False

# 应用配置常量
APP_TITLE = "FastAPI工单系统"
APP_DESCRIPTION = "基于FastAPI的企业级工单管理系统"
APP_VERSION = "1.0.0"

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("ticket_system")


async def test_database_connection() -> bool:
    """测试数据库连接"""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            await conn.commit()
        logger.info("✓ 数据库连接测试成功")
        return True
    except Exception as e:
        logger.error(f"✗ 数据库连接测试失败: {e}")
        return False


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理器"""
    logger.info("=" * 50)
    logger.info(f"应用启动中... {APP_TITLE} v{APP_VERSION}")
    logger.info("=" * 50)
    
    db_ok = await test_database_connection()
    if db_ok:
        logger.info("✓ 数据库连接正常")
    else:
        logger.warning("✗ 数据库连接失败")
    
    logger.info("应用启动完成，开始接收请求")
    yield
    
    logger.info("应用关闭中...")
    await engine.dispose()
    logger.info("✓ 数据库连接池已关闭")
    logger.info("应用已安全关闭")


app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

for exc_class, handler in exception_handlers.items():
    app.add_exception_handler(exc_class, handler)
logger.info(f"已注册 {len(exception_handlers)} 个全局异常处理器")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)
logger.info("CORS中间件已配置")

if API_ROUTER_AVAILABLE:
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
    app.include_router(ticket.router, prefix="/api/v1/tickets", tags=["工单"])
    logger.info("API路由已注册: /api/v1")
else:
    logger.warning("API路由未找到")


@app.get("/health", tags=["健康检查"], status_code=status.HTTP_200_OK)
async def health_check() -> dict:
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": APP_TITLE,
        "version": APP_VERSION,
    }


@app.get("/", tags=["根路径"], include_in_schema=False)
async def root() -> dict:
    """根路径重定向"""
    return {
        "message": f"欢迎使用{APP_TITLE}",
        "version": APP_VERSION,
        "docs": "/docs",
        "health": "/health",
        "说明": "最终落地版本，连接本地数据库！",
    }


logger.info(f"FastAPI应用实例已创建: {APP_TITLE} v{APP_VERSION}")
