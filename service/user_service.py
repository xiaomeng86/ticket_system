"""
用户服务层 - 处理用户注册、信息查询等业务逻辑
"""
from datetime import datetime
from typing import Optional
from passlib.context import CryptContext

from dal.user_dal import UserDAL
from dal.role_dal import RoleDAL
from exceptions.business_exception import BusinessException


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """用户业务服务类"""
    
    def __init__(self, user_dal: UserDAL, role_dal: RoleDAL):
        self.user_dal = user_dal
        self.role_dal = role_dal
    
    async def register(
        self, 
        email: str, 
        username: str, 
        password: str,
        default_role_code: str = "user"
    ) -> dict:
        """
        用户注册
        
        Args:
            email: 邮箱
            username: 用户名
            password: 明文密码
            default_role_code: 默认角色代码
            
        Returns:
            创建的用户信息
            
        Raises:
            BusinessException: 邮箱已存在或其他业务错误
        """
        # 检查邮箱是否已存在
        existing_user = await self.user_dal.get_by_email(email)
        if existing_user:
            raise BusinessException(
                message="该邮箱已被注册",
                code="EMAIL_EXISTS"
            )
        
        # 检查用户名是否已存在
        existing_username = await self.user_dal.get_by_username(username)
        if existing_username:
            raise BusinessException(
                message="该用户名已被使用",
                code="USERNAME_EXISTS"
            )
        
        # 密码加密
        password_hash = pwd_context.hash(password)
        
        # 获取默认角色
        default_role = await self.role_dal.get_by_code(default_role_code)
        if not default_role:
            raise BusinessException(
                message=f"默认角色 {default_role_code} 不存在",
                code="ROLE_NOT_FOUND"
            )
        
        try:
            # 创建用户
            user = await self.user_dal.create(
                email=email,
                username=username,
                password_hash=password_hash,
                is_active=True,
                created_at=datetime.utcnow()
            )
            
            # 分配默认角色
            await self.role_dal.assign_role_to_user(user.id, default_role.id)
            
            return {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "is_active": user.is_active,
                "created_at": user.created_at,
                "roles": [default_role.code]
            }
            
        except Exception as e:
            raise BusinessException(
                message=f"用户注册失败: {str(e)}",
                code="REGISTER_FAILED"
            )
    
    async def get_user_info(self, user_id: int) -> dict:
        """
        获取用户信息（包含角色和权限）
        
        Args:
            user_id: 用户ID
            
        Returns:
            完整的用户信息
            
        Raises:
            BusinessException: 用户不存在
        """
        # 获取用户基本信息
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 获取用户角色
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        role_list = [role.code for role in roles]
        
        # 获取用户所有权限
        permissions = await self.role_dal.get_permissions_by_user_id(user_id)
        permission_list = [perm.code for perm in permissions]
        
        return {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "is_active": user.is_active,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
            "roles": role_list,
            "permissions": permission_list
        }
    
    async def check_email_exists(self, email: str) -> bool:
        """
        检查邮箱是否已存在
        
        Args:
            email: 邮箱地址
            
        Returns:
            True if exists, False otherwise
        """
        user = await self.user_dal.get_by_email(email)
        return user is not None
    
    async def update_user(
        self, 
        user_id: int, 
        data: dict,
        is_admin: bool = False
    ) -> dict:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            data: 更新数据
            is_admin: 是否是管理员操作
            
        Returns:
            更新后的用户信息
        """
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 检查邮箱是否被其他用户使用
        if "email" in data and data["email"] != user.email:
            if await self.check_email_exists(data["email"]):
                raise BusinessException(
                    message="该邮箱已被其他用户使用",
                    code="EMAIL_EXISTS"
                )
        
        # 检查用户名是否被其他用户使用
        if "username" in data and data["username"] != user.username:
            existing = await self.user_dal.get_by_username(data["username"])
            if existing:
                raise BusinessException(
                    message="该用户名已被其他用户使用",
                    code="USERNAME_EXISTS"
                )
        
        # 非管理员不能修改某些字段
        if not is_admin:
            restricted_fields = ["is_active", "is_superuser", "roles"]
            for field in restricted_fields:
                if field in data:
                    del data[field]
        
        try:
            updated_user = await self.user_dal.update(user_id, data)
            return {
                "id": updated_user.id,
                "email": updated_user.email,
                "username": updated_user.username,
                "is_active": updated_user.is_active,
                "updated_at": updated_user.updated_at
            }
        except Exception as e:
            raise BusinessException(
                message=f"用户更新失败: {str(e)}",
                code="UPDATE_FAILED"
            )
    
    async def change_password(
        self, 
        user_id: int, 
        old_password: str, 
        new_password: str
    ) -> bool:
        """
        修改密码
        
        Args:
            user_id: 用户ID
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            True if success
        """
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 验证旧密码
        if not pwd_context.verify(old_password, user.password_hash):
            raise BusinessException(
                message="旧密码不正确",
                code="INVALID_PASSWORD"
            )
        
        # 加密新密码并更新
        new_password_hash = pwd_context.hash(new_password)
        try:
            await self.user_dal.update(user_id, {"password_hash": new_password_hash})
            return True
        except Exception as e:
            raise BusinessException(
                message=f"密码修改失败: {str(e)}",
                code="PASSWORD_CHANGE_FAILED"
            )


# 导出单例实例
user_service = UserService(UserDAL(), RoleDAL())
