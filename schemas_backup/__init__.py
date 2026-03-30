from datetime import datetime
from enum import Enum
from typing import Optional, List, Generic, TypeVar

from pydantic import BaseModel, EmailStr, Field

T = TypeVar('T')

# ==================== 枚举类型 ====================

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class UserRole(str, Enum):
    ADMIN = "admin"
    SUPPORT = "support"
    USER = "user"

class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

# ==================== 基础响应模型 ====================

class ResponseModel(BaseModel, Generic[T]):
    """统一响应模型"""
    code: int = Field(200, description="状态码")
    message: str = Field("success", description="响应消息")
    data: Optional[T] = Field(None, description="响应数据")
    
    class Config:
        from_attributes = True

class PaginationModel(BaseModel, Generic[T]):
    """分页响应模型"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    items: List[T] = Field(..., description="数据列表")

class PaginatedResponse(ResponseModel[PaginationModel[T]]):
    """分页响应包装器"""
    pass

# ==================== 用户相关Schema ====================

class UserBase(BaseModel):
    """用户基础信息"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")

class UserCreate(UserBase):
    """用户注册请求"""
    password: str = Field(..., min_length=6, max_length=100, description="密码")

class UserUpdate(BaseModel):
    """用户更新请求"""
    email: Optional[EmailStr] = Field(None, description="邮箱")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")
    status: Optional[UserStatus] = Field(None, description="用户状态")

class UserInDB(UserBase):
    """数据库中的用户模型"""
    id: int
    role: UserRole
    status: UserStatus
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserResponse(ResponseModel[UserInDB]):
    """用户响应模型"""
    pass

# ==================== 认证相关Schema ====================

class Token(BaseModel):
    """Token信息"""
    access_token: str = Field(..., description="访问令牌")
    refresh_token: str = Field(..., description="刷新令牌")
    token_type: str = Field("bearer", description="令牌类型")
    expires_in: int = Field(..., description="过期时间（秒）")

class TokenResponse(ResponseModel[Token]):
    """Token响应模型"""
    pass

class TokenPayload(BaseModel):
    """Token载荷"""
    sub: Optional[int] = None
    exp: Optional[datetime] = None
    type: Optional[str] = None

class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")

class RefreshTokenRequest(BaseModel):
    """刷新Token请求"""
    refresh_token: str = Field(..., description="刷新令牌")

# ==================== 工单相关Schema ====================

class TicketBase(BaseModel):
    """工单基础信息"""
    title: str = Field(..., min_length=1, max_length=200, description="标题")
    description: Optional[str] = Field(None, description="描述")
    priority: TicketPriority = Field(TicketPriority.MEDIUM, description="优先级")

class TicketCreate(TicketBase):
    """创建工单请求"""
    pass

class TicketUpdate(BaseModel):
    """更新工单请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="标题")
    description: Optional[str] = Field(None, description="描述")
    priority: Optional[TicketPriority] = Field(None, description="优先级")

class TicketStatusUpdate(BaseModel):
    """更新工单状态请求"""
    status: TicketStatus = Field(..., description="状态")

class TicketAssign(BaseModel):
    """分配工单请求"""
    assigned_to: Optional[int] = Field(None, description="分配给的用户ID")

class TicketInDB(TicketBase):
    """数据库中的工单模型"""
    id: int
    status: TicketStatus
    created_by: int
    assigned_to: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TicketDetail(TicketInDB):
    """工单详情（包含关联信息）"""
    creator: Optional[UserInDB] = None
    assignee: Optional[UserInDB] = None

class TicketListResponse(PaginatedResponse[TicketInDB]):
    """工单列表响应"""
    pass

class TicketResponse(ResponseModel[TicketDetail]):
    """工单详情响应"""
    pass

# ==================== 权限相关Schema ====================

class PermissionBase(BaseModel):
    """权限基础信息"""
    code: str = Field(..., description="权限代码")
    name: str = Field(..., description="权限名称")
    description: Optional[str] = Field(None, description="权限描述")

class PermissionInDB(PermissionBase):
    """数据库中的权限模型"""
    id: int
    
    class Config:
        from_attributes = True

class RolePermissions(BaseModel):
    """角色权限"""
    role: UserRole
    permissions: List[str]
