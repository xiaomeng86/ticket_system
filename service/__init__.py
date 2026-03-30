"""
Service层入口 - 导出所有Service实例

使用方法：
    from service import user_service, auth_service, role_service, ticket_service
    # 或
    from service.user_service import user_service
"""

from service.user_service import UserService, user_service
from service.auth_service import AuthService, auth_service
from service.role_service import RoleService, role_service
from service.ticket_service import TicketService, ticket_service

__all__ = [
    # Service类
    "UserService",
    "AuthService",
    "RoleService",
    "TicketService",
    # Service实例
    "user_service",
    "auth_service",
    "role_service",
    "ticket_service",
]
