"""
角色和权限相关的Pydantic Schema模型
"""

from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class PermissionBase(BaseModel):
    """权限基础模型"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="权限名称",
        examples=["ticket:read"]
    )
    code: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="权限代码（唯一标识）",
        examples=["TICKET_READ"],
        json_schema_extra={"pattern": r"^[A-Z_]+$"}
    )
    description: str | None = Field(
        default=None,
        max_length=255,
        description="权限描述",
        examples=["查看工单列表和详情"]
    )


class PermissionCreate(PermissionBase):
    """创建权限入参"""
    pass


class PermissionUpdate(BaseModel):
    """更新权限入参"""
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="权限名称",
        examples=["ticket:write"]
    )
    description: str | None = Field(
        default=None,
        max_length=255,
        description="权限描述",
        examples=["创建和编辑工单"]
    )


class PermissionResponse(PermissionBase):
    """权限响应"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="权限ID", examples=[1])
    created_at: datetime = Field(..., description="创建时间", examples=["2024-01-15T10:30:00"])


class RoleBase(BaseModel):
    """角色基础模型"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="角色名称",
        examples=["admin"]
    )
    description: str | None = Field(
        default=None,
        max_length=255,
        description="角色描述",
        examples=["系统管理员，拥有所有权限"]
    )


class RoleCreate(RoleBase):
    """创建角色入参"""
    permission_ids: list[int] = Field(
        default_factory=list,
        description="关联的权限ID列表",
        examples=[[1, 2, 3]]
    )


class RoleUpdate(BaseModel):
    """更新角色入参"""
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=50,
        description="角色名称",
        examples=["super_admin"]
    )
    description: str | None = Field(
        default=None,
        max_length=255,
        description="角色描述",
        examples=["超级管理员"]
    )
    permission_ids: list[int] | None = Field(
        default=None,
        description="新的权限ID列表（完全替换）",
        examples=[[1, 2, 3, 4, 5]]
    )


class RoleResponse(RoleBase):
    """角色响应"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="角色ID", examples=[1])
    created_at: datetime = Field(..., description="创建时间", examples=["2024-01-15T10:30:00"])
    updated_at: datetime | None = Field(
        default=None,
        description="更新时间",
        examples=["2024-01-20T14:22:00"]
    )
    permissions: list[PermissionResponse] = Field(
        default_factory=list,
        description="角色拥有的权限列表"
    )


class RoleSimpleResponse(RoleBase):
    """角色简单响应（不含权限详情）"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="角色ID", examples=[1])
    permission_count: int = Field(
        default=0,
        description="权限数量",
        examples=[5]
    )
