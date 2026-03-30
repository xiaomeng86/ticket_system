"""
工单数据访问层
"""
from typing import Optional, Any
from sqlalchemy import select, and_, update as sql_update, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base_dal import BaseDAL
from ..models.ticket import Ticket


class TicketDAL(BaseDAL[Ticket]):
    """工单数据访问层"""
    
    def __init__(self):
        super().__init__(Ticket)
    
    async def get_by_creator(
        self,
        session: AsyncSession,
        creator_id: int,
        filters: Optional[dict] = None,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False
    ) -> tuple[list[Ticket], int]:
        """
        获取指定创建者的工单列表
        
        Args:
            session: 数据库会话
            creator_id: 创建者用户ID
            filters: 额外过滤条件
            skip: 跳过记录数
            limit: 返回记录数限制
            include_deleted: 是否包含已删除工单
            
        Returns:
            (工单列表, 总记录数)
        """
        # 基础条件：创建者ID
        base_conditions = [Ticket.creator_id == creator_id]
        
        # 软删除过滤
        if not include_deleted and hasattr(Ticket, 'is_deleted'):
            base_conditions.append(Ticket.is_deleted == False)
        
        # 添加额外过滤条件
        if filters:
            for key, value in filters.items():
                if hasattr(Ticket, key):
                    base_conditions.append(getattr(Ticket, key) == value)
        
        # 查询工单列表
        stmt = (
            select(Ticket)
            .where(and_(*base_conditions))
            .order_by(Ticket.created_at.desc() if hasattr(Ticket, 'created_at') else Ticket.id.desc())
            .offset(skip)
            .limit(limit)
        )
        
        # 查询总数
        count_stmt = select(func.count()).select_from(Ticket).where(and_(*base_conditions))
        
        result = await session.execute(stmt)
        count_result = await session.execute(count_stmt)
        
        items = result.scalars().all()
        total = count_result.scalar()
        
        return list(items), total
    
    async def get_all(
        self,
        session: AsyncSession,
        filters: Optional[dict] = None,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False
    ) -> tuple[list[Ticket], int]:
        """
        获取所有工单（管理员使用）
        
        Args:
            session: 数据库会话
            filters: 过滤条件
            skip: 跳过记录数
            limit: 返回记录数限制
            include_deleted: 是否包含已删除工单
            
        Returns:
            (工单列表, 总记录数)
        """
        conditions = []
        
        # 软删除过滤
        if not include_deleted and hasattr(Ticket, 'is_deleted'):
            conditions.append(Ticket.is_deleted == False)
        
        # 添加过滤条件
        if filters:
            for key, value in filters.items():
                if hasattr(Ticket, key):
                    conditions.append(getattr(Ticket, key) == value)
        
        # 构建查询
        if conditions:
            stmt = select(Ticket).where(and_(*conditions))
            count_stmt = select(func.count()).select_from(Ticket).where(and_(*conditions))
        else:
            stmt = select(Ticket)
            count_stmt = select(func.count()).select_from(Ticket)
        
        # 排序和分页
        stmt = stmt.order_by(
            Ticket.created_at.desc() if hasattr(Ticket, 'created_at') else Ticket.id.desc()
        ).offset(skip).limit(limit)
        
        result = await session.execute(stmt)
        count_result = await session.execute(count_stmt)
        
        items = result.scalars().all()
        total = count_result.scalar()
        
        return list(items), total
    
    async def get_with_creator(
        self,
        session: AsyncSession,
        ticket_id: int,
        include_deleted: bool = False
    ) -> Optional[Ticket]:
        """
        获取工单及其创建者信息
        
        Args:
            session: 数据库会话
            ticket_id: 工单ID
            include_deleted: 是否包含已删除工单
            
        Returns:
            包含创建者信息的工单对象或None
        """
        stmt = (
            select(Ticket)
            .options(selectinload(Ticket.creator))
            .where(Ticket.id == ticket_id)
        )
        
        if not include_deleted and hasattr(Ticket, 'is_deleted'):
            stmt = stmt.where(Ticket.is_deleted == False)
        
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_status(
        self,
        session: AsyncSession,
        ticket_id: int,
        status: str
    ) -> Optional[Ticket]:
        """
        更新工单状态
        
        Args:
            session: 数据库会话
            ticket_id: 工单ID
            status: 新状态
            
        Returns:
            更新后的工单对象或None
        """
        ticket = await self.get_by_id(session, ticket_id)
        if not ticket:
            return None
        
        ticket.status = status
        await session.commit()
        await session.refresh(ticket)
        return ticket
    
    async def assign_handler(
        self,
        session: AsyncSession,
        ticket_id: int,
        handler_id: int
    ) -> Optional[Ticket]:
        """
        分配工单处理人
        
        Args:
            session: 数据库会话
            ticket_id: 工单ID
            handler_id: 处理人用户ID
            
        Returns:
            更新后的工单对象或None
        """
        ticket = await self.get_by_id(session, ticket_id)
        if not ticket:
            return None
        
        ticket.handler_id = handler_id
        # 更新状态为"已分配"
        if hasattr(ticket, 'status'):
            ticket.status = "assigned"
        
        await session.commit()
        await session.refresh(ticket)
        return ticket
