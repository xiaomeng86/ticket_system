"""
认证相关的Pydantic Schema模型
"""

from pydantic import BaseModel, Field, EmailStr, ConfigDict


class RegisterRequest(BaseModel):
    """注册请求"""
    email: EmailStr = Field(
        ...,
        description="注册邮箱地址",
        examples=["newuser@example.com"]
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="用户名，3-50个字符，支持字母、数字、下划线",
        examples=["new_user_2024"],
        json_schema_extra={"pattern": r"^[a-zA-Z0-9_]+$"}
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=128,
        description="密码，至少6个字符，需包含字母和数字",
        examples=["SecurePass123!"],
        json_schema_extra={"pattern": r"^(?=.*[a-zA-Z])(?=.*\d).+$"}
    )


class LoginRequest(BaseModel):
    """登录请求"""
    email: EmailStr = Field(
        ...,
        description="登录邮箱地址",
        examples=["user@example.com"]
    )
    password: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="登录密码",
        examples=["your_password_here"]
    )


class TokenResponse(BaseModel):
    """Token响应"""
    model_config = ConfigDict(from_attributes=True)
    
    access_token: str = Field(
        ...,
        description="访问令牌，用于API认证",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    refresh_token: str = Field(
        ...,
        description="刷新令牌，用于获取新的访问令牌",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    token_type: str = Field(
        default="bearer",
        description="令牌类型",
        examples=["bearer"]
    )
    expires_in: int = Field(
        ...,
        description="访问令牌过期时间（秒）",
        examples=[3600]
    )


class RefreshTokenRequest(BaseModel):
    """刷新Token请求"""
    refresh_token: str = Field(
        ...,
        description="刷新令牌",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )


class TokenPayload(BaseModel):
    """Token载荷（内部使用）"""
    sub: str | int = Field(..., description="主题，通常是用户ID")
    exp: int | None = Field(default=None, description="过期时间戳")
    type: str | None = Field(default=None, description="令牌类型")
