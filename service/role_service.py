"""
角色权限服务层 - 处理角色、权限查询与验证等业务逻辑
"""
from typing import List, Optional
from dal.role_dal import RoleDAL
from dal.user_dal import UserDAL
from exceptions.business_exception import BusinessException


class RoleService:
    """角色权限业务服务类"""
    
    def __init__(self, role_dal: RoleDAL, user_dal: UserDAL):
        self.role_dal = role_dal
        self.user_dal = user_dal
    
    async def get_user_permissions(self, user_id: int) -> List[str]:
        """
        获取用户所有权限代码列表
        
        Args:
            user_id: 用户ID
            
        Returns:
            权限代码列表
            
        Raises:
            BusinessException: 用户不存在
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 获取用户所有权限
        permissions = await self.role_dal.get_permissions_by_user_id(user_id)
        return [perm.code for perm in permissions]
    
    async def check_permission(self, user_id: int, permission_code: str) -> bool:
        """
        检查用户是否拥有指定权限
        
        Args:
            user_id: 用户ID
            permission_code: 权限代码
            
        Returns:
            True if has permission, False otherwise
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            return False
        
        # 超级管理员拥有所有权限
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        for role in roles:
            if role.code == "superadmin" or role.is_super:
                return True
        
        # 检查具体权限
        permissions = await self.role_dal.get_permissions_by_user_id(user_id)
        permission_codes = [perm.code for perm in permissions]
        
        return permission_code in permission_codes
    
    async def check_permissions_any(self, user_id: int, permission_codes: List[str]) -> bool:
        """
        检查用户是否拥有指定权限中的任意一个
        
        Args:
            user_id: 用户ID
            permission_codes: 权限代码列表
            
        Returns:
            True if has any permission, False otherwise
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            return False
        
        # 超级管理员拥有所有权限
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        for role in roles:
            if role.code == "superadmin" or role.is_super:
                return True
        
        # 检查是否有任意权限
        permissions = await self.role_dal.get_permissions_by_user_id(user_id)
        user_permission_codes = {perm.code for perm in permissions}
        
        return bool(user_permission_codes & set(permission_codes))
    
    async def check_permissions_all(self, user_id: int, permission_codes: List[str]) -> bool:
        """
        检查用户是否拥有指定权限中的所有权限
        
        Args:
            user_id: 用户ID
            permission_codes: 权限代码列表
            
        Returns:
            True if has all permissions, False otherwise
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            return False
        
        # 超级管理员拥有所有权限
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        for role in roles:
            if role.code == "superadmin" or role.is_super:
                return True
        
        # 检查是否拥有所有权限
        permissions = await self.role_dal.get_permissions_by_user_id(user_id)
        user_permission_codes = {perm.code for perm in permissions}
        
        return set(permission_codes).issubset(user_permission_codes)
    
    async def get_user_roles(self, user_id: int) -> List[dict]:
        """
        获取用户角色列表
        
        Args:
            user_id: 用户ID
            
        Returns:
            角色信息列表
            
        Raises:
            BusinessException: 用户不存在
        """
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        return [
            {
                "id": role.id,
                "code": role.code,
                "name": role.name,
                "description": role.description,
                "is_super": role.is_super
            }
            for role in roles
        ]
    
    async def get_user_role_codes(self, user_id: int) -> List[str]:
        """
        获取用户角色代码列表
        
        Args:
            user_id: 用户ID
            
        Returns:
            角色代码列表
        """
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            return []
        
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        return [role.code for role in roles]
    
    async def assign_role_to_user(
        self, 
        user_id: int, 
        role_id: int,
        operator_id: int
    ) -> bool:
        """
        为用户分配角色（管理员操作）
        
        Args:
            user_id: 目标用户ID
            role_id: 角色ID
            operator_id: 操作者ID（用于权限检查）
            
        Returns:
            True if success
        """
        # 检查操作者权限
        if not await self.check_permission(operator_id, "role:assign"):
            raise BusinessException(
                message="无权执行此操作",
                code="PERMISSION_DENIED"
            )
        
        # 验证用户存在
        user = await self.user_dal.get_by_id(user_id)
        if not user:
            raise BusinessException(
                message="用户不存在",
                code="USER_NOT_FOUND"
            )
        
        # 验证角色存在
        role = await self.role_dal.get_by_id(role_id)
        if not role:
            raise BusinessException(
                message="角色不存在",
                code="ROLE_NOT_FOUND"
            )
        
        try:
            await self.role_dal.assign_role_to_user(user_id, role_id)
            return True
        except Exception as e:
            raise BusinessException(
                message=f"角色分配失败: {str(e)}",
                code="ROLE_ASSIGN_FAILED"
            )
    
    async def remove_role_from_user(
        self, 
        user_id: int, 
        role_id: int,
        operator_id: int
    ) -> bool:
        """
        移除用户角色（管理员操作）
        
        Args:
            user_id: 目标用户ID
            role_id: 角色ID
            operator_id: 操作者ID（用于权限检查）
            
        Returns:
            True if success
        """
        # 检查操作者权限
        if not await self.check_permission(operator_id, "role:remove"):
            raise BusinessException(
                message="无权执行此操作",
                code="PERMISSION_DENIED"
            )
        
        try:
            await self.role_dal.remove_role_from_user(user_id, role_id)
            return True
        except Exception as e:
            raise BusinessException(
                message=f"角色移除失败: {str(e)}",
                code="ROLE_REMOVE_FAILED"
            )
    
    async def is_admin(self, user_id: int) -> bool:
        """
        检查用户是否为管理员
        
        Args:
            user_id: 用户ID
            
        Returns:
            True if is admin
        """
        roles = await self.get_user_role_codes(user_id)
        admin_roles = {"admin", "superadmin"}
        return bool(set(roles) & admin_roles)
    
    async def is_super_admin(self, user_id: int) -> bool:
        """
        检查用户是否为超级管理员
        
        Args:
            user_id: 用户ID
            
        Returns:
            True if is super admin
        """
        roles = await self.role_dal.get_roles_by_user_id(user_id)
        for role in roles:
            if role.code == "superadmin" or role.is_super:
                return True
        return False


# 导出单例实例
role_service = RoleService(RoleDAL(), UserDAL())
