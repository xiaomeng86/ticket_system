"""FastAPI工单系统主应用入口模块

简化版本，直接挂载路由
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
try:
    from db.session import engine
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    engine = None

# 导入API路由
try:
    from api.v1 import auth
    from api.v1 import ticket
    API_ROUTER_AVAILABLE = True
except ImportError as e:
    logging.warning(f"API路由导入失败: {e}")
    API_ROUTER_AVAILABLE = False

# 应用配置常量
APP_TITLE = "FastAPI工单系统"
APP_DESCRIPTION = "基于FastAPI的企业级工单管理系统"
APP_VERSION = "1.0.0"

# 获取日志记录器
logger = logging.getLogger("ticket_system")
logging.basicConfig(level=logging.INFO)


async def test_database_connection() -> bool:
    """测试数据库连接"""
    if not DB_AVAILABLE or engine is None:
        logger.warning("数据库模块未加载")
        return False
    
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            await conn.commit()
        logger.info("数据库连接测试成功")
        return True
    except Exception as e:
        logger.error(f"数据库连接测试失败: {e}")
        return False


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理器"""
    # ===== 启动事件 =====
    logger.info("=" * 50)
    logger.info(f"应用启动中... {APP_TITLE} v{APP_VERSION}")
    logger.info("=" * 50)
    
    # 测试数据库连接
    db_status = await test_database_connection()
    if db_status:
        logger.info("✓ 数据库连接正常")
    else:
        logger.warning("✗ 数据库连接失败")
    
    logger.info("应用启动完成，开始接收请求")
    
    yield
    
    # ===== 关闭事件 =====
    logger.info("应用关闭中...")
    if engine is not None:
        await engine.dispose()
        logger.info("✓ 数据库连接池已关闭")
    logger.info("应用已安全关闭")


# 创建FastAPI应用实例
app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# 注册全局异常处理器
for exc_class, handler in exception_handlers.items():
    app.add_exception_handler(exc_class, handler)
logger.info(f"已注册 {len(exception_handlers)} 个全局异常处理器")

# 配置CORS中间件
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

# 注册API路由
if API_ROUTER_AVAILABLE:
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
    app.include_router(ticket.router, prefix="/api/v1/tickets", tags=["工单"])
    logger.info("API路由已注册: /api/v1")
else:
    logger.warning("API路由未找到，应用将以最小模式运行")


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
    }


# 应用启动日志
logger.info(f"FastAPI应用实例已创建: {APP_TITLE} v{APP_VERSION}")
