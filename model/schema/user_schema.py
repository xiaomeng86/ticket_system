"""
用户相关的Pydantic Schema模型
"""

from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class UserBase(BaseModel):
    """用户基础模型"""
    email: EmailStr = Field(
        ...,  # 必填
        description="用户邮箱地址",
        examples=["user@example.com"],
        json_schema_extra={"pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"}
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="用户名，3-50个字符",
        examples=["john_doe"]
    )


class UserCreate(UserBase):
    """用户注册入参"""
    password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="用户密码，至少6个字符",
        examples=["SecurePass123!"],
        json_schema_extra={"pattern": r"^(?=.*[a-zA-Z])(?=.*\d).+$"}
    )


class UserUpdate(BaseModel):
    """用户更新入参"""
    email: EmailStr | None = Field(
        default=None,
        description="新邮箱地址",
        examples=["new_email@example.com"]
    )
    username: str | None = Field(
        default=None,
        min_length=3,
        max_length=50,
        description="新用户名",
        examples=["new_username"]
    )
    password: str | None = Field(
        default=None,
        min_length=6,
        max_length=128,
        description="新密码",
        examples=["NewSecurePass456!"]
    )
    is_active: bool | None = Field(
        default=None,
        description="是否激活",
        examples=[True]
    )


class UserResponse(BaseModel):
    """用户响应模型"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="用户ID", examples=[1])
    email: EmailStr = Field(..., description="用户邮箱", examples=["user@example.com"])
    username: str = Field(..., description="用户名", examples=["john_doe"])
    is_active: bool = Field(..., description="是否激活", examples=[True])
    created_at: datetime = Field(..., description="创建时间", examples=["2024-01-15T10:30:00"])
    updated_at: datetime | None = Field(
        default=None,
        description="更新时间",
        examples=["2024-01-20T14:22:00"]
    )


class PermissionResponse(BaseModel):
    """权限响应（嵌套使用）"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="权限ID", examples=[1])
    name: str = Field(..., description="权限名称", examples=["ticket:read"])
    code: str = Field(..., description="权限代码", examples=["TICKET_READ"])
    description: str | None = Field(
        default=None,
        description="权限描述",
        examples=["查看工单权限"]
    )


class RoleInfoResponse(BaseModel):
    """角色信息（嵌套使用）"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="角色ID", examples=[1])
    name: str = Field(..., description="角色名称", examples=["admin"])
    description: str | None = Field(
        default=None,
        description="角色描述",
        examples=["系统管理员"]
    )
    permissions: list[PermissionResponse] = Field(
        default_factory=list,
        description="角色拥有的权限列表"
    )


class UserInfoResponse(UserResponse):
    """当前用户信息（含角色权限）"""
    roles: list[RoleInfoResponse] = Field(
        default_factory=list,
        description="用户拥有的角色列表"
    )
    permissions: list[str] = Field(
        default_factory=list,
        description="用户所有权限代码列表",
        examples=[["ticket:read", "ticket:write", "user:read"]]
    )
