"""
安全工具模块
处理JWT生成、验证和密码加密
这是面试高频考点：JWT双Token机制的实现
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status

from core.config import settings

# 密码加密上下文 - 使用bcrypt算法
# CryptContext是passlib提供的工具，支持多种哈希算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码
    
    使用bcrypt比对明文密码和加密后的密码哈希
    bcrypt会自动处理salt，无需手动管理
    
    Args:
        plain_password: 明文密码
        hashed_password: 加密后的密码哈希
        
    Returns:
        bool: 验证是否通过
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希
    
    使用bcrypt算法对密码进行加盐哈希
    这是企业级安全标准，不可逆加密
    
    Args:
        password: 明文密码
        
    Returns:
        str: 密码哈希值
    """
    return pwd_context.hash(password)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """创建Access Token
    
    Access Token用于接口访问认证，有效期较短(默认2小时)
    这是JWT双Token机制中的短期令牌
    
    双Token机制的优势：
    1. Access Token短期有效，降低泄露风险
    2. Refresh Token长期有效，用于获取新的Access Token
    3. 用户无需频繁重新登录，同时保证安全性
    
    Args:
        data: 要编码的数据(通常包含用户ID)
        expires_delta: 自定义过期时间
        
    Returns:
        str: JWT Token字符串
    """
    to_encode = data.copy()
    
    # 计算过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(seconds=settings.ACCESS_TOKEN_EXPIRE_SECONDS)
    
    # 添加过期时间到payload
    to_encode.update({"exp": expire, "type": "access"})
    
    # 使用HS256算法签名JWT
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """创建Refresh Token
    
    Refresh Token用于刷新Access Token，有效期较长(默认7天)
    这是JWT双Token机制中的长期令牌
    
    安全建议：
    1. Refresh Token通常只用于特定的刷新接口
    2. 可以配合Redis存储Refresh Token，实现单设备登录控制
    3. 发现异常时可以使Refresh Token失效
    
    Args:
        data: 要编码的数据
        
    Returns:
        str: JWT Refresh Token字符串
    """
    to_encode = data.copy()
    
    # Refresh Token过期时间更长
    expire = datetime.utcnow() + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRE_SECONDS)
    to_encode.update({"exp": expire, "type": "refresh"})
    
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """解码并验证JWT Token
    
    验证Token的签名和过期时间
    如果验证失败返回None
    
    Args:
        token: JWT Token字符串
        
    Returns:
        Optional[Dict]: Token payload或None
        
    Raises:
        HTTPException: Token无效或过期时抛出401错误
    """
    try:
        # 解码JWT，验证签名和过期时间
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        # JWTError包括签名错误、过期错误等
        return None


def verify_token_type(payload: Dict[str, Any], expected_type: str) -> bool:
    """验证Token类型
    
    确保Token用于正确的用途(Access/Refresh)
    
    Args:
        payload: Token payload
        expected_type: 期望的Token类型(access/refresh)
        
    Returns:
        bool: 类型是否匹配
    """
    token_type = payload.get("type")
    return token_type == expected_type
