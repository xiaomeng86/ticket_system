"""认证依赖模块

提供FastAPI依赖注入所需的认证和权限验证功能。
"""

from http import HTTPStatus
from typing import Optional, Callable

from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User, UserRole, UserStatus
from schemas import TokenPayload
from api.deps.db import get_db

# 安全配置（实际项目中应从环境变量或配置文件读取）
SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

# 安全方案
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """获取当前认证用户
    
    验证请求中的JWT Token，并返回对应的用户对象。
    
    Args:
        credentials: HTTP认证凭据，包含Bearer Token
        db: 数据库会话
        
    Returns:
        User: 当前认证的用户对象
        
    Raises:
        HTTPException: Token无效或用户不存在时抛出401错误
        
    Example:
        >>> @router.get("/protected")
        ... async def protected_route(
        ...     current_user: User = Depends(get_current_user)
        ... ):
        ...     return {"user": current_user.username}
    """
    credentials_exception = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 解析Token
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # 验证Token类型
        token_type = payload.get("type")
        if token_type != "access":
            raise credentials_exception
        
        # 获取用户ID
        user_id: Optional[int] = payload.get("sub")
        if user_id is None:
            raise credentials_exception
            
        token_data = TokenPayload(**payload)
        
    except JWTError:
        raise credentials_exception
    
    # 查询用户
    result = await db.execute(
        select(User).where(User.id == int(token_data.sub))
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户
    
    验证用户是否处于激活状态。
    
    Args:
        current_user: 当前认证用户
        
    Returns:
        User: 当前活跃用户对象
        
    Raises:
        HTTPException: 用户未激活时抛出403错误
        
    Example:
        >>> @router.get("/active-only")
        ... async def active_only_route(
        ...     current_user: User = Depends(get_current_active_user)
        ... ):
        ...     return {"user": current_user.username}
    """
    if current_user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail="用户账户未激活"
        )
    return current_user


def check_permission(permission_code: str) -> Callable:
    """权限检查依赖工厂
    
    创建一个依赖函数，用于检查用户是否具有特定权限。
    
    Args:
        permission_code: 权限代码，如 "ticket:create", "user:delete" 等
        
    Returns:
        Callable: 返回一个依赖函数，用于FastAPI的Depends
        
    Raises:
        HTTPException: 用户权限不足时抛出403错误
        
    Example:
        >>> @router.post("/tickets")
        ... async def create_ticket(
        ...     current_user: User = Depends(check_permission("ticket:create"))
        ... ):
        ...     pass
        
        >>> @router.delete("/tickets/{ticket_id}")
        ... async def delete_ticket(
        ...     current_user: User = Depends(check_permission("ticket:delete"))
        ... ):
        ...     pass
    """
    async def permission_checker(
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_db)
    ) -> User:
        # 管理员拥有所有权限
        if current_user.role == UserRole.ADMIN:
            return current_user
        
        # 根据角色和权限代码检查权限
        # 这里简化处理，实际项目中应从数据库查询角色权限映射
        role_permissions = {
            UserRole.USER: ["ticket:create", "ticket:read", "ticket:update"],
            UserRole.SUPPORT: [
                "ticket:create", "ticket:read", "ticket:update", 
                "ticket:status_update", "user:read"
            ],
            UserRole.ADMIN: ["*"]
        }
        
        user_permissions = role_permissions.get(current_user.role, [])
        
        if "*" not in user_permissions and permission_code not in user_permissions:
            raise HTTPException(
                status_code=HTTPStatus.FORBIDDEN,
                detail=f"权限不足，需要权限: {permission_code}"
            )
        
        return current_user
    
    return permission_checker


# 便捷权限检查依赖
check_admin = check_permission("admin")
check_ticket_create = check_permission("ticket:create")
check_ticket_delete = check_permission("ticket:delete")
check_user_manage = check_permission("user:manage")
