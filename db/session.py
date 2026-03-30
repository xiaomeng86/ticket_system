"""Database session configuration for FastAPI ticket system.

This module provides SQLAlchemy 2.0 async database session management.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.config import settings

# Create async database engine
# pool_pre_ping=True: Verify connections before using them (prevents stale connections)
# echo=False: Disable SQL logging in production
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)

# Create async session factory
# expire_on_commit=False: Keep objects detached from session after commit
# class_=AsyncSession: Use SQLAlchemy 2.0 async session
SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Get database session as an async context manager.
    
    This function is designed to be used as a FastAPI dependency.
    It automatically commits on success and rolls back on exception.
    
    Yields:
        AsyncSession: SQLAlchemy async session
        
    Example:
        @router.get("/tickets")
        async def list_tickets(session: AsyncSession = Depends(get_session)):
            result = await session.execute(select(Ticket))
            return result.scalars().all()
    """
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
