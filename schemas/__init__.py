"""
schemas 模块 - 兼容性重定向
从 model.schema 导入所有内容
"""

from model.schema import (
    # 用户
    UserCreate,
    UserUpdate,
    UserResponse,
    UserInfoResponse,
    RoleInfoResponse,
    UserPermissionResponse,
    
    # 认证
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    TokenPayload,
    
    # 角色权限
    PermissionCreate,
    PermissionUpdate,
    PermissionResponse,
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    RoleSimpleResponse,
    
    # 工单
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
