"""
数据访问层导出模块
提供所有DAL实例的单例访问
"""
from .user_dal import UserDAL
from .role_dal import RoleDAL
from .ticket_dal import TicketDAL

# 创建单例实例
user_dal = UserDAL()
role_dal = RoleDAL()
ticket_dal = TicketDAL()

__all__ = [
    "user_dal",
    "role_dal",
    "ticket_dal",
    "UserDAL",
    "RoleDAL",
    "TicketDAL",
]
