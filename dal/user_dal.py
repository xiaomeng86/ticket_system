"""
用户数据访问层
"""
from typing import Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base_dal import BaseDAL
from ..models.user import User


class UserDAL(BaseDAL[User]):
    """用户数据访问层"""
    
    def __init__(self):
        super().__init__(User)
    
    async def get_by_email(
        self,
        session: AsyncSession,
        email: str,
        include_deleted: bool = False
    ) -> Optional[User]:
        """
        根据邮箱获取用户
        
        Args:
            session: 数据库会话
            email: 用户邮箱
            include_deleted: 是否包含已删除用户
            
        Returns:
            用户对象或None
        """
        stmt = select(User).where(User.email == email)
        
        if not include_deleted and hasattr(User, 'is_deleted'):
            stmt = stmt.where(User.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_username(
        self,
        session: AsyncSession,
        username: str,
        include_deleted: bool = False
    ) -> Optional[User]:
        """
        根据用户名获取用户
        
        Args:
            session: 数据库会话
            username: 用户名
            include_deleted: 是否包含已删除用户
            
        Returns:
            用户对象或None
        """
        stmt = select(User).where(User.username == username)
        
        if not include_deleted and hasattr(User, 'is_deleted'):
            stmt = stmt.where(User.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_with_roles(
        self,
        session: AsyncSession,
        user_id: int,
        include_deleted: bool = False
    ) -> Optional[User]:
        """
        获取用户及其角色信息
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            include_deleted: 是否包含已删除用户
            
        Returns:
            包含角色的用户对象或None
        """
        stmt = (
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id)
        )
        
        if not include_deleted and hasattr(User, 'is_deleted'):
            stmt = stmt.where(User.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def create_with_roles(
        self,
        session: AsyncSession,
        user_data: dict,
        role_ids: list[int]
    ) -> Optional[User]:
        """
        创建用户并分配角色
        
        Args:
            session: 数据库会话
            user_data: 用户数据
            role_ids: 角色ID列表
            
        Returns:
            创建的用户对象或None
        """
        from ..models.role import Role
        
        # 创建用户
        user = self.model_class(**user_data)
        session.add(user)
        await session.flush()  # 获取user.id
        
        # 获取角色并关联
        if role_ids:
            roles_stmt = select(Role).where(
                and_(
                    Role.id.in_(role_ids),
                    Role.is_deleted == False if hasattr(Role, 'is_deleted') else True
                )
            )
            roles_result = await session.execute(roles_stmt)
            roles = roles_result.scalars().all()
            
            for role in roles:
                user.roles.append(role)
        
        await session.commit()
        await session.refresh(user)
        return user
