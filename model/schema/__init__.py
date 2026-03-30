"""
Pydantic Schema 导出模块

所有API入参和出参模型统一从此模块导入
"""

# 用户相关
from .user_schema import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserInfoResponse,
    RoleInfoResponse,
    PermissionResponse as UserPermissionResponse,
)

# 认证相关
from .auth_schema import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    TokenPayload,
)

# 角色权限相关
from .role_schema import (
    PermissionCreate,
    PermissionUpdate,
    PermissionResponse,
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    RoleSimpleResponse,
)

# 工单相关
from .ticket_schema import (
    TicketPriority,
    TicketStatus,
    TicketCreate,
    TicketUpdate,
    TicketStatusUpdate,
    TicketAssignRequest,
    TicketResponse,
    TicketListRequest,
    PaginationInfo,
    TicketListResponse,
    TicketStatisticsResponse,
    UserSimpleResponse,
)

__all__ = [
    # 用户
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInfoResponse",
    "RoleInfoResponse",
    "UserPermissionResponse",
    
    # 认证
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "RefreshTokenRequest",
    "TokenPayload",
    
    # 角色权限
    "PermissionCreate",
    "PermissionUpdate",
    "PermissionResponse",
    "RoleCreate",
    "RoleUpdate",
    "RoleResponse",
    "RoleSimpleResponse",
    
    # 工单
    "TicketPriority",
    "TicketStatus",
    "TicketCreate",
    "TicketUpdate",
    "TicketStatusUpdate",
    "TicketAssignRequest",
    "TicketResponse",
    "TicketListRequest",
    "PaginationInfo",
    "TicketListResponse",
    "TicketStatisticsResponse",
    "UserSimpleResponse",
]
