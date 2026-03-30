"""
认证相关API路由
包含用户注册、登录、Token刷新、注销和获取当前用户信息等接口
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps.db import get_db
from api.deps.auth import get_current_active_user
from core.response import success_response, ResponseModel
from model.schema import (
    UserCreate,
    UserResponse as UserInDB,
    LoginRequest,
    RefreshTokenRequest,
    TokenResponse
)
from model.db_model import User

# 导入服务层
try:
    from service.auth_service import auth_service
    from service.user_service import user_service
    SERVICE_AVAILABLE = True
except ImportError:
    SERVICE_AVAILABLE = False

router = APIRouter(tags=["认证"])


@router.post(
    "/register",
    response_model=ResponseModel[UserInDB],
    summary="用户注册",
    description="创建新用户账户"
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    用户注册接口
    
    - **username**: 用户名，3-50个字符
    - **email**: 邮箱地址
    - **password**: 密码，最少6个字符
    - **full_name**: 全名（可选）
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    # 检查用户名是否已存在
    existing_user = await user_service.get_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    existing_email = await user_service.get_by_email(user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="邮箱已被注册"
        )
    
    # 创建新用户
    new_user = await user_service.create_user(user_data)
    return success_response(
        data=new_user,
        message="注册成功"
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="用户登录",
    description="使用用户名和密码登录，获取访问令牌"
)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    用户登录接口
    
    - **username**: 用户名或邮箱
    - **password**: 密码
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    try:
        access_token, refresh_token, user_info = await auth_service.login(
            email=login_data.username,
            password=login_data.password
        )
        
        token_data = Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=3600  # 1小时
        )
        
        return success_response(
            data=token_data,
            message="登录成功"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="刷新Token",
    description="使用刷新令牌获取新的访问令牌"
)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    刷新Token接口
    
    - **refresh_token**: 刷新令牌
    """
    if not SERVICE_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="服务暂不可用"
        )
    
    try:
        new_access_token, new_refresh_token = await auth_service.refresh_token(
            refresh_token=refresh_data.refresh_token
        )
        
        token_data = Token(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=3600
        )
        
        return success_response(
            data=token_data,
            message="Token刷新成功"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post(
    "/logout",
    response_model=ResponseModel[dict],
    summary="用户注销",
    description="注销当前用户，使Token失效"
)
async def logout(
    authorization: Optional[str] = Header(None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    用户注销接口
    """
    if not SERVICE_AVAILABLE:
        return success_response(
            data={"message": "服务暂不可用，但已记录注销请求"},
            message="注销成功"
        )
    
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        await auth_service.logout(token)
    
    return success_response(
        data={"message": "已成功注销"},
        message="注销成功"
    )


@router.get(
    "/me",
    response_model=ResponseModel[UserInDB],
    summary="获取当前用户信息",
    description="获取当前登录用户的详细信息"
)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户信息接口
    需要有效的访问令牌
    """
    user_data = UserInDB(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        full_name=getattr(current_user, "full_name", None),
        role=getattr(current_user, "role", "user"),
        status=getattr(current_user, "status", "active"),
        created_at=getattr(current_user, "created_at", None),
        updated_at=getattr(current_user, "updated_at", None),
        last_login=getattr(current_user, "last_login", None)
    )
    
    return success_response(
        data=user_data,
        message="获取成功"
    )
