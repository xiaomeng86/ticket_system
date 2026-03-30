"""
认证服务层 - 处理登录、Token生成与验证、登出等业务逻辑
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from jose import JWTError, jwt
from passlib.context import CryptContext

from dal.user_dal import UserDAL
from dal.auth_dal import AuthDAL
from exceptions.business_exception import BusinessException
from core.config import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """认证业务服务类"""
    
    def __init__(self, user_dal: UserDAL, auth_dal: AuthDAL):
        self.user_dal = user_dal
        self.auth_dal = auth_dal
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
    
    def _create_access_token(self, user_id: int, roles: list) -> str:
        """创建Access Token"""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=self.access_token_expire_minutes)
        
        payload = {
            "sub": str(user_id),
            "type": "access",
            "roles": roles,
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp())
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _create_refresh_token(self, user_id: int) -> str:
        """创建Refresh Token"""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(days=self.refresh_token_expire_days)
        
        payload = {
            "sub": str(user_id),
            "type": "refresh",
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp()),
            "jti": self._generate_token_id()  # 唯一标识，用于黑名单
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _generate_token_id(self) -> str:
        """生成Token唯一标识"""
        import uuid
        return str(uuid.uuid4())
    
    async def login(self, email: str, password: str) -> Tuple[str, str, dict]:
        """
        用户登录
        
        Args:
            email: 邮箱
            password: 明文密码
            
        Returns:
            (access_token, refresh_token, user_info)
            
        Raises:
            BusinessException: 认证失败
        """
        # 获取用户信息
        user = await self.user_dal.get_by_email(email)
        if not user:
            raise BusinessException(
                message="邮箱或密码错误",
                code="INVALID_CREDENTIALS"
            )
        
        # 验证密码
        if not pwd_context.verify(password, user.password_hash):
            raise BusinessException(
                message="邮箱或密码错误",
                code="INVALID_CREDENTIALS"
            )
        
        # 检查用户状态
        if not user.is_active:
            raise BusinessException(
                message="账号已被禁用",
                code="ACCOUNT_DISABLED"
            )
        
        # 获取用户角色
        from dal.role_dal import RoleDAL
        role_dal = RoleDAL()
        roles = await role_dal.get_roles_by_user_id(user.id)
        role_codes = [role.code for role in roles]
        
        # 生成双Token
        access_token = self._create_access_token(user.id, role_codes)
        refresh_token = self._create_refresh_token(user.id)
        
        # 记录登录日志
        await self.auth_dal.save_login_log(
            user_id=user.id,
            login_time=datetime.utcnow(),
            ip_address=None,  # 可从request获取
            user_agent=None   # 可从request获取
        )
        
        user_info = {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "roles": role_codes
        }
        
        return access_token, refresh_token, user_info
    
    async def refresh_token(self, refresh_token: str) -> Tuple[str, str]:
        """
        刷新Access Token
        
        Args:
            refresh_token: Refresh Token
            
        Returns:
            (new_access_token, new_refresh_token)
            
        Raises:
            BusinessException: Token无效或已过期
        """
        try:
            # 解码Refresh Token
            payload = jwt.decode(
                refresh_token, 
                self.secret_key, 
                algorithms=[self.algorithm]
            )
            
            # 验证Token类型
            if payload.get("type") != "refresh":
                raise BusinessException(
                    message="无效的Token类型",
                    code="INVALID_TOKEN_TYPE"
                )
            
            # 检查是否在黑名单中
            token_id = payload.get("jti")
            if token_id and await self.auth_dal.is_token_blacklisted(token_id):
                raise BusinessException(
                    message="Token已被撤销",
                    code="TOKEN_REVOKED"
                )
            
            user_id = int(payload.get("sub"))
            
            # 获取用户最新角色信息
            from dal.role_dal import RoleDAL
            role_dal = RoleDAL()
            roles = await role_dal.get_roles_by_user_id(user_id)
            role_codes = [role.code for role in roles]
            
            # 生成新的双Token
            new_access_token = self._create_access_token(user_id, role_codes)
            new_refresh_token = self._create_refresh_token(user_id)
            
            # 将旧Refresh Token加入黑名单
            if token_id:
                await self.auth_dal.add_to_blacklist(
                    token_id=token_id,
                    user_id=user_id,
                    expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
                )
            
            return new_access_token, new_refresh_token
            
        except JWTError:
            raise BusinessException(
                message="无效的Token",
                code="INVALID_TOKEN"
            )
    
    async def logout(self, token: str) -> bool:
        """
        用户登出 - 将Token加入黑名单
        
        Args:
            token: Access Token 或 Refresh Token
            
        Returns:
            True if success
        """
        try:
            # 解码Token获取信息
            payload = jwt.decode(
                token, 
                self.secret_key, 
                algorithms=[self.algorithm]
            )
            
            token_id = payload.get("jti")
            if not token_id:
                # Access Token可能没有jti，使用整个token的hash作为唯一标识
                import hashlib
                token_id = hashlib.sha256(token.encode()).hexdigest()[:32]
            
            user_id = int(payload.get("sub"))
            expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
            
            # 加入黑名单
            await self.auth_dal.add_to_blacklist(
                token_id=token_id,
                user_id=user_id,
                expires_at=expires_at
            )
            
            return True
            
        except JWTError:
            # Token已过期或无效，无需加入黑名单
            return True
    
    async def verify_token(self, token: str) -> dict:
        """
        验证Token有效且不在黑名单中
        
        Args:
            token: Access Token
            
        Returns:
            Token payload
            
        Raises:
            BusinessException: Token无效、过期或在黑名单中
        """
        try:
            payload = jwt.decode(
                token, 
                self.secret_key, 
                algorithms=[self.algorithm]
            )
            
            # 验证Token类型
            if payload.get("type") != "access":
                raise BusinessException(
                    message="Token类型错误，请使用Access Token",
                    code="WRONG_TOKEN_TYPE"
                )
            
            # 检查是否在黑名单中
            token_id = payload.get("jti")
            if token_id and await self.auth_dal.is_token_blacklisted(token_id):
                raise BusinessException(
                    message="Token已失效",
                    code="TOKEN_REVOKED"
                )
            
            # 检查用户是否仍然有效
            user_id = int(payload.get("sub"))
            user = await self.user_dal.get_by_id(user_id)
            if not user or not user.is_active:
                raise BusinessException(
                    message="用户账号已禁用",
                    code="ACCOUNT_DISABLED"
                )
            
            return payload
            
        except JWTError as e:
            raise BusinessException(
                message="Token无效或已过期",
                code="TOKEN_INVALID"
            )
    
    async def get_current_user_id(self, token: str) -> int:
        """
        从Token中获取当前用户ID
        
        Args:
            token: Access Token
            
        Returns:
            用户ID
        """
        payload = await self.verify_token(token)
        return int(payload.get("sub"))


# 导出单例实例
auth_service = AuthService(UserDAL(), AuthDAL())
