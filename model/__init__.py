"""模型模块导出

导出所有数据模型（数据库模型和Pydantic模型）。
"""

# 数据库模型
from models import (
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

# Pydantic模型（Schema）
try:
    from model.schema.user_schema import (
        UserCreate,
        UserUpdate,
        UserResponse,
        UserInDB,
    )
    from model.schema.ticket_schema import (
        TicketCreate,
        TicketUpdate,
        TicketResponse,
        TicketInDB,
    )
    from model.schema.auth_schema import (
        Token,
        TokenPayload,
        LoginRequest,
        RegisterRequest,
    )
    from model.schema.role_schema import (
        RoleCreate,
        RoleUpdate,
        RoleResponse,
    )
    SCHEMA_AVAILABLE = True
except ImportError:
    SCHEMA_AVAILABLE = False

__all__ = [
    # 数据库模型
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

# 如果有Schema可用，也导出
if SCHEMA_AVAILABLE:
    __all__.extend([
        # 用户Schema
        "UserCreate",
        "UserUpdate",
        "UserResponse",
        "UserInDB",
        # 工单Schema
        "TicketCreate",
        "TicketUpdate",
        "TicketResponse",
        "TicketInDB",
        # 认证Schema
        "Token",
        "TokenPayload",
        "LoginRequest",
        "RegisterRequest",
        # 角色Schema
        "RoleCreate",
        "RoleUpdate",
        "RoleResponse",
    ])
