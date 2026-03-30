"""
models 模块 - 兼容性重定向
从 model.db_model 导入所有内容
"""

from model.db_model import (
    Base,
    User,
    Ticket,
    Permission,
    RolePermission,
    UserRole,
    UserStatus,
    TicketStatus,
    TicketPriority,
)

__all__ = [
    "Base",
    "User",
    "Ticket",
    "Permission",
    "RolePermission",
    "UserRole",
    "UserStatus",
    "TicketStatus",
    "TicketPriority",
]
