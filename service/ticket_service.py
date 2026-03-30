"""
工单服务层 - 处理工单的创建、更新、查询、删除等业务逻辑
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum

from dal.ticket_dal import TicketDAL
from dal.user_dal import UserDAL
from exceptions.business_exception import BusinessException


class TicketStatus(Enum):
    """工单状态枚举"""
    OPEN = "open"           # 待处理
    IN_PROGRESS = "in_progress"  # 处理中
    PENDING = "pending"     # 等待用户回复
    RESOLVED = "resolved"   # 已解决
    CLOSED = "closed"       # 已关闭


class TicketPriority(Enum):
    """工单优先级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketService:
    """工单业务服务类"""
    
    # 状态流转规则：当前状态 -> 允许的新状态列表
    STATUS_TRANSITIONS = {
        TicketStatus.OPEN.value: [TicketStatus.IN_PROGRESS.value, TicketStatus.CLOSED.value],
        TicketStatus.IN_PROGRESS.value: [TicketStatus.PENDING.value, TicketStatus.RESOLVED.value],
        TicketStatus.PENDING.value: [TicketStatus.IN_PROGRESS.value, TicketStatus.CLOSED.value],
        TicketStatus.RESOLVED.value: [TicketStatus.CLOSED.value, TicketStatus.OPEN.value],
        TicketStatus.CLOSED.value: []  # 已关闭状态不能再流转
    }
    
    def __init__(self, ticket_dal: TicketDAL, user_dal: UserDAL):
        self.ticket_dal = ticket_dal
        self.user_dal = user_dal
    
    async def create_ticket(
        self,
        user_id: int,
        title: str,
        content: str,
        priority: str = "medium",
        category: Optional[str] = None
    ) -> dict:
        """
        创建工单
        
        Args:
            user_id: 创建者用户ID
            title: 工单标题
            content: 工单内容
            priority: 优先级 (low/medium/high/urgent)
            category: 分类
            
        Returns:
            创建的工单信息
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 验证优先级
        if priority not in [p.value for p in TicketPriority]:
            raise BusinessException(
                message=f"无效的优先级: {priority}",
                code="INVALID_PRIORITY"
            )
        
        try:
            ticket = await self.ticket_dal.create(
                user_id=user_id,
                title=title,
                content=content,
                status=TicketStatus.OPEN.value,
                priority=priority,
                category=category,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            return {
                "id": ticket.id,
                "user_id": ticket.user_id,
                "title": ticket.title,
                "content": ticket.content,
                "status": ticket.status,
                "priority": ticket.priority,
                "category": ticket.category,
                "created_at": ticket.created_at,
                "updated_at": ticket.updated_at
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"工单创建失败: {str(e)}",
                code="TICKET_CREATE_FAILED"
            )
    
    async def update_ticket(
        self,
        ticket_id: int,
        user_id: int,
        is_admin: bool,
        data: Dict[str, Any]
    ) -> dict:
        """
        更新工单信息
        
        Args:
            ticket_id: 工单ID
            user_id: 操作用户ID
            is_admin: 是否为管理员
            data: 更新数据
            
        Returns:
            更新后的工单信息
        """
        # 获取工单
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 权限检查
        if not await self._check_ticket_permission(ticket, user_id, is_admin):
            raise BusinessException(
                message="无权操作此工单",
                code="PERMISSION_DENIED"
            )
        
        # 已关闭工单不能修改
        if ticket.status == TicketStatus.CLOSED.value and not is_admin:
            raise BusinessException(
                message="已关闭工单不能修改",
                code="TICKET_CLOSED"
            )
        
        # 非管理员只能修改部分内容
        if not is_admin:
            allowed_fields = {"title", "content"}
            data = {k: v for k, v in data.items() if k in allowed_fields}
        
        try:
            updated_ticket = await self.ticket_dal.update(
                ticket_id=ticket_id,
                data={**data, "updated_at": datetime.utcnow()}
            )
            
            return {
                "id": updated_ticket.id,
                "user_id": updated_ticket.user_id,
                "title": updated_ticket.title,
                "content": updated_ticket.content,
                "status": updated_ticket.status,
                "priority": updated_ticket.priority,
                "category": updated_ticket.category,
                "assignee_id": updated_ticket.assignee_id,
                "updated_at": updated_ticket.updated_at
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"工单更新失败: {str(e)}",
                code="TICKET_UPDATE_FAILED"
            )
    
    async def update_status(
        self,
        ticket_id: int,
        user_id: int,
        is_admin: bool,
        new_status: str
    ) -> dict:
        """
        更新工单状态（状态流转）
        
        Args:
            ticket_id: 工单ID
            user_id: 操作用户ID
            is_admin: 是否为管理员
            new_status: 新状态
            
        Returns:
            更新后的工单信息
        """
        # 获取工单
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 验证新状态有效
        if new_status not in [s.value for s in TicketStatus]:
            raise BusinessException(
                message=f"无效的状态: {new_status}",
                code="INVALID_STATUS"
            )
        
        # 权限检查
        if not await self._check_ticket_permission(ticket, user_id, is_admin):
            raise BusinessException(
                message="无权操作此工单",
                code="PERMISSION_DENIED"
            )
        
        # 检查状态流转是否允许
        current_status = ticket.status
        allowed_transitions = self.STATUS_TRANSITIONS.get(current_status, [])
        
        # 用户只能将状态改为 pending（等待回复）
        if not is_admin and new_status not in [TicketStatus.PENDING.value]:
            # 用户可以 reopen 自己的工单
            if not (current_status == TicketStatus.RESOLVED.value and new_status == TicketStatus.OPEN.value):
                raise BusinessException(
                    message="用户只能将工单标记为等待回复",
                    code="STATUS_TRANSITION_NOT_ALLOWED"
                )
        
        if new_status not in allowed_transitions:
            raise BusinessException(
                message=f"不允许从 {current_status} 变更为 {new_status}",
                code="STATUS_TRANSITION_NOT_ALLOWED"
            )
        
        try:
            update_data = {
                "status": new_status,
                "updated_at": datetime.utcnow()
            }
            
            # 如果是解决或关闭，记录时间
            if new_status == TicketStatus.RESOLVED.value:
                update_data["resolved_at"] = datetime.utcnow()
            elif new_status == TicketStatus.CLOSED.value:
                update_data["closed_at"] = datetime.utcnow()
            
            updated_ticket = await self.ticket_dal.update(ticket_id, update_data)
            
            return {
                "id": updated_ticket.id,
                "status": updated_ticket.status,
                "updated_at": updated_ticket.updated_at
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"状态更新失败: {str(e)}",
                code="STATUS_UPDATE_FAILED"
            )
    
    async def get_ticket_detail(
        self,
        ticket_id: int,
        user_id: int,
        is_admin: bool
    ) -> dict:
        """
        获取工单详情
        
        Args:
            ticket_id: 工单ID
            user_id: 操作用户ID
            is_admin: 是否为管理员
            
        Returns:
            工单详情（包含回复记录）
        """
        # 获取工单
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 权限检查
        if not await self._check_ticket_permission(ticket, user_id, is_admin):
            raise BusinessException(
                message="无权查看此工单",
                code="PERMISSION_DENIED"
            )
        
        # 获取工单回复
        replies = await self.ticket_dal.get_replies(ticket_id)
        
        return {
            "id": ticket.id,
            "user_id": ticket.user_id,
            "title": ticket.title,
            "content": ticket.content,
            "status": ticket.status,
            "priority": ticket.priority,
            "category": ticket.category,
            "assignee_id": ticket.assignee_id,
            "created_at": ticket.created_at,
            "updated_at": ticket.updated_at,
            "resolved_at": ticket.resolved_at,
            "closed_at": ticket.closed_at,
            "replies": [
                {
                    "id": reply.id,
                    "user_id": reply.user_id,
                    "content": reply.content,
                    "is_internal": reply.is_internal if is_admin else False,
                    "created_at": reply.created_at
                }
                for reply in replies
                # 非管理员不显示内部回复
                if is_admin or not getattr(reply, 'is_internal', False)
            ]
        }
    
    async def list_tickets(
        self,
        user_id: int,
        is_admin: bool,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        分页查询工单列表
        
        Args:
            user_id: 操作用户ID
            is_admin: 是否为管理员
            filters: 过滤条件
                - status: 状态筛选
                - priority: 优先级筛选
                - category: 分类筛选
                - keyword: 关键词搜索
                - page: 页码（默认1）
                - page_size: 每页数量（默认20）
                
        Returns:
            {
                "items": [...],
                "total": 总数,
                "page": 当前页,
                "page_size": 每页数量,
                "pages": 总页数
            }
        """
        filters = filters or {}
        
        # 非管理员只能查看自己的工单
        if not is_admin:
            filters["user_id"] = user_id
        
        # 获取分页参数
        page = filters.get("page", 1)
        page_size = filters.get("page_size", 20)
        
        try:
            result = await self.ticket_dal.list_tickets(
                filters=filters,
                page=page,
                page_size=page_size
            )
            
            return {
                "items": [
                    {
                        "id": ticket.id,
                        "user_id": ticket.user_id,
                        "title": ticket.title,
                        "status": ticket.status,
                        "priority": ticket.priority,
                        "category": ticket.category,
                        "assignee_id": ticket.assignee_id,
                        "created_at": ticket.created_at,
                        "updated_at": ticket.updated_at
                    }
                    for ticket in result["items"]
                ],
                "total": result["total"],
                "page": page,
                "page_size": page_size,
                "pages": (result["total"] + page_size - 1) // page_size
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"工单查询失败: {str(e)}",
                code="TICKET_LIST_FAILED"
            )
    
    async def delete_ticket(
        self,
        ticket_id: int,
        user_id: int,
        is_admin: bool
    ) -> bool:
        """
        删除工单（软删除）
        
        Args:
            ticket_id: 工单ID
            user_id: 操作用户ID
            is_admin: 是否为管理员
            
        Returns:
            True if success
        """
        # 获取工单
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 权限检查
        if not await self._check_ticket_permission(ticket, user_id, is_admin):
            raise BusinessException(
                message="无权删除此工单",
                code="PERMISSION_DENIED"
            )
        
        # 只有管理员可以删除非自己创建的工单
        if not is_admin and ticket.user_id != user_id:
            raise BusinessException(
                message="只能删除自己创建的工单",
                code="PERMISSION_DENIED"
            )
        
        try:
            await self.ticket_dal.soft_delete(ticket_id)
            return True
            
        except Exception as e:
            raise BusinessException(
                message=f"工单删除失败: {str(e)}",
                code="TICKET_DELETE_FAILED"
            )
    
    async def assign_ticket(
        self,
        ticket_id: int,
        assignee_id: Optional[int],
        operator_id: int
    ) -> dict:
        """
        分配工单给处理人
        
        Args:
            ticket_id: 工单ID
            assignee_id: 分配给的用户ID（None表示取消分配）
            operator_id: 操作者ID
            
        Returns:
            更新后的工单信息
        """
        from service.role_service import role_service
        
        # 检查操作者权限
        if not await role_service.check_permission(operator_id, "ticket:assign"):
            raise BusinessException(
                message="无权分配工单",
                code="PERMISSION_DENIED"
            )
        
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 验证被指派人存在（如果指定了）
        if assignee_id:
            assignee = await self.user_dal.get_by_id(assignee_id)
            if not assignee:
                raise BusinessException(
                    message="被指派人不存在",
                    code="USER_NOT_FOUND"
                )
        
        try:
            updated_ticket = await self.ticket_dal.update(
                ticket_id,
                {
                    "assignee_id": assignee_id,
                    "updated_at": datetime.utcnow()
                }
            )
            
            return {
                "id": updated_ticket.id,
                "assignee_id": updated_ticket.assignee_id,
                "updated_at": updated_ticket.updated_at
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"工单分配失败: {str(e)}",
                code="TICKET_ASSIGN_FAILED"
            )
    
    async def add_reply(
        self,
        ticket_id: int,
        user_id: int,
        content: str,
        is_admin: bool,
        is_internal: bool = False
    ) -> dict:
        """
        添加工单回复
        
        Args:
            ticket_id: 工单ID
            user_id: 回复者ID
            content: 回复内容
            is_admin: 是否为管理员
            is_internal: 是否为内部回复（仅管理员可见）
            
        Returns:
            回复信息
        """
        # 获取工单
        ticket = await self.ticket_dal.get_by_id(ticket_id)
        if not ticket:
            raise BusinessException(
                message="工单不存在",
                code="TICKET_NOT_FOUND"
            )
        
        # 权限检查
        if not await self._check_ticket_permission(ticket, user_id, is_admin):
            raise BusinessException(
                message="无权回复此工单",
                code="PERMISSION_DENIED"
            )
        
        # 已关闭工单不能回复
        if ticket.status == TicketStatus.CLOSED.value:
            raise BusinessException(
                message="已关闭工单不能回复",
                code="TICKET_CLOSED"
            )
        
        # 只有管理员可以添加内部回复
        if is_internal and not is_admin:
            raise BusinessException(
                message="无权添加内部回复",
                code="PERMISSION_DENIED"
            )
        
        try:
            reply = await self.ticket_dal.add_reply(
                ticket_id=ticket_id,
                user_id=user_id,
                content=content,
                is_internal=is_internal,
                created_at=datetime.utcnow()
            )
            
            # 更新工单状态
            if is_admin and ticket.status == TicketStatus.OPEN.value:
                await self.ticket_dal.update(
                    ticket_id,
                    {"status": TicketStatus.IN_PROGRESS.value, "updated_at": datetime.utcnow()}
                )
            elif not is_admin and ticket.status in [TicketStatus.IN_PROGRESS.value, TicketStatus.PENDING.value]:
                await self.ticket_dal.update(
                    ticket_id,
                    {"status": TicketStatus.IN_PROGRESS.value, "updated_at": datetime.utcnow()}
                )
            
            return {
                "id": reply.id,
                "ticket_id": reply.ticket_id,
                "user_id": reply.user_id,
                "content": reply.content,
                "is_internal": reply.is_internal,
                "created_at": reply.created_at
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"回复添加失败: {str(e)}",
                code="REPLY_ADD_FAILED"
            )
    
    async def _check_ticket_permission(
        self,
        ticket: Any,
        user_id: int,
        is_admin: bool
    ) -> bool:
        """
        检查工单操作权限
        
        Args:
            ticket: 工单对象
            user_id: 操作用户ID
            is_admin: 是否为管理员
            
        Returns:
            True if has permission
        """
        # 管理员拥有所有权限
        if is_admin:
            return True
        
        # 工单创建者可以操作自己的工单
        if ticket.user_id == user_id:
            return True
        
        # 被指派的处理人可以操作
        if getattr(ticket, 'assignee_id', None) == user_id:
            return True
        
        return False


# 导出单例实例
ticket_service = TicketService(TicketDAL(), UserDAL())
