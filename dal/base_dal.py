"""
基础数据访问层
提供通用CRUD操作，支持软删除
"""
from typing import Any, Generic, TypeVar, Type, Optional
from sqlalchemy import select, update as sql_update, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

ModelType = TypeVar("ModelType", bound=DeclarativeBase)


class BaseDAL(Generic[ModelType]):
    """基础数据访问层，提供通用CRUD操作"""
    
    def __init__(self, model_class: Type[ModelType]):
        """
        初始化DAL
        
        Args:
            model_class: SQLAlchemy模型类
        """
        self.model_class = model_class
    
    async def get_by_id(
        self, 
        session: AsyncSession, 
        id: Any,
        include_deleted: bool = False
    ) -> Optional[ModelType]:
        """
        根据ID获取记录
        
        Args:
            session: 数据库会话
            id: 记录ID
            include_deleted: 是否包含已软删除的记录
            
        Returns:
            记录对象或None
        """
        stmt = select(self.model_class).where(self.model_class.id == id)
        
        # 如果不包含已删除记录，添加过滤条件
        if not include_deleted and hasattr(self.model_class, 'is_deleted'):
            stmt = stmt.where(self.model_class.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_multi(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict] = None,
        include_deleted: bool = False
    ) -> tuple[list[ModelType], int]:
        """
        获取多条记录，支持分页和过滤
        
        Args:
            session: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数限制
            filters: 过滤条件字典
            include_deleted: 是否包含已软删除的记录
            
        Returns:
            (记录列表, 总记录数)
        """
        # 构建基础查询
        stmt = select(self.model_class)
        
        # 软删除过滤
        if not include_deleted and hasattr(self.model_class, 'is_deleted'):
            stmt = stmt.where(self.model_class.is_deleted == False)
        
        # 应用额外过滤条件
        if filters:
            conditions = []
            for key, value in filters.items():
                if hasattr(self.model_class, key):
                    conditions.append(getattr(self.model_class, key) == value)
            if conditions:
                stmt = stmt.where(and_(*conditions))
        
        # 获取总数
        count_stmt = select(func.count()).select_from(self.model_class)
        if not include_deleted and hasattr(self.model_class, 'is_deleted'):
            count_stmt = count_stmt.where(self.model_class.is_deleted == False)
        if filters:
            conditions = []
            for key, value in filters.items():
                if hasattr(self.model_class, key):
                    conditions.append(getattr(self.model_class, key) == value)
            if conditions:
                count_stmt = count_stmt.where(and_(*conditions))
        
        total = (await session.execute(count_stmt)).scalar()
        
        # 分页查询
        stmt = stmt.offset(skip).limit(limit)
        result = await session.execute(stmt)
        items = result.scalars().all()
        
        return list(items), total
    
    async def create(
        self,
        session: AsyncSession,
        data: dict[str, Any]
    ) -> ModelType:
        """
        创建新记录
        
        Args:
            session: 数据库会话
            data: 记录数据字典
            
        Returns:
            创建的记录对象
        """
        db_obj = self.model_class(**data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj
    
    async def update(
        self,
        session: AsyncSession,
        id: Any,
        data: dict[str, Any],
        include_deleted: bool = False
    ) -> Optional[ModelType]:
        """
        更新记录
        
        Args:
            session: 数据库会话
            id: 记录ID
            data: 更新的数据字典
            include_deleted: 是否允许更新已软删除的记录
            
        Returns:
            更新后的记录对象或None
        """
        # 先获取记录
        db_obj = await self.get_by_id(session, id, include_deleted)
        if not db_obj:
            return None
        
        # 更新字段
        for key, value in data.items():
            if hasattr(db_obj, key):
                setattr(db_obj, key, value)
        
        await session.commit()
        await session.refresh(db_obj)
        return db_obj
    
    async def delete(
        self,
        session: AsyncSession,
        id: Any,
        soft_delete: bool = True
    ) -> bool:
        """
        删除记录（支持软删除）
        
        Args:
            session: 数据库会话
            id: 记录ID
            soft_delete: 是否使用软删除（设置is_deleted=True）
            
        Returns:
            是否成功删除
        """
        if soft_delete and hasattr(self.model_class, 'is_deleted'):
            # 软删除
            stmt = (
                sql_update(self.model_class)
                .where(self.model_class.id == id)
                .where(self.model_class.is_deleted == False)
                .values(is_deleted=True)
            )
            result = await session.execute(stmt)
            await session.commit()
            return result.rowcount > 0
        else:
            # 硬删除
            db_obj = await self.get_by_id(session, id, include_deleted=True)
            if not db_obj:
                return False
            
            await session.delete(db_obj)
            await session.commit()
            return True
