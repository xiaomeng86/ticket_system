"""API依赖模块

导出所有FastAPI依赖函数，供路由层使用。
"""

from api.deps.db import get_db
from api.deps.auth import (
    get_current_user,
    get_current_active_user,
    check_permission,
    check_admin,
    check_ticket_create,
    check_ticket_delete,
    check_user_manage,
)

__all__ = [
    # 数据库依赖
    "get_db",
    # 认证依赖
    "get_current_user",
    "get_current_active_user",
    "check_permission",
    "check_admin",
    "check_ticket_create",
    "check_ticket_delete",
    "check_user_manage",
]
