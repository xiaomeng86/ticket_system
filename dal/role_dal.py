"""
角色数据访问层
"""
from typing import Optional, List
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base_dal import BaseDAL
from ..models.role import Role


class RoleDAL(BaseDAL[Role]):
    """角色数据访问层"""
    
    def __init__(self):
        super().__init__(Role)
    
    async def get_by_code(
        self,
        session: AsyncSession,
        code: str,
        include_deleted: bool = False
    ) -> Optional[Role]:
        """
        根据角色代码获取角色
        
        Args:
            session: 数据库会话
            code: 角色代码
            include_deleted: 是否包含已删除角色
            
        Returns:
            角色对象或None
        """
        stmt = select(Role).where(Role.code == code)
        
        if not include_deleted and hasattr(Role, 'is_deleted'):
            stmt = stmt.where(Role.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_with_permissions(
        self,
        session: AsyncSession,
        role_id: int,
        include_deleted: bool = False
    ) -> Optional[Role]:
        """
        获取角色及其权限信息
        
        Args:
            session: 数据库会话
            role_id: 角色ID
            include_deleted: 是否包含已删除角色
            
        Returns:
            包含权限的角色对象或None
        """
        stmt = (
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.id == role_id)
        )
        
        if not include_deleted and hasattr(Role, 'is_deleted'):
            stmt = stmt.where(Role.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_permissions_by_user_id(
        self,
        session: AsyncSession,
        user_id: int
    ) -> List:
        """
        获取用户的所有权限（通过角色关联）
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            
        Returns:
            权限对象列表
        """
        from ..models.user import User
        from ..models.permission import Permission
        
        # 通过用户-角色-权限关联查询
        stmt = (
            select(Permission)
            .distinct()
            .join(Role.permissions)
            .join(User.roles)
            .where(User.id == user_id)
            .where(User.is_deleted == False if hasattr(User, 'is_deleted') else True)
            .where(Role.is_deleted == False if hasattr(Role, 'is_deleted') else True)
        )
        
        result = await session.execute(stmt)
        return list(result.scalars().all())
