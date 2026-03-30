"""数据库依赖模块

提供FastAPI依赖注入所需的数据库会话管理功能。
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_session as _get_session


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话
    
    用于FastAPI依赖注入，提供异步数据库会话。
    会话会在请求结束后自动关闭。
    
    Yields:
        AsyncSession: 异步数据库会话
    """
    async for session in _get_session():
        yield session
