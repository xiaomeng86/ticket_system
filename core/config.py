"""
核心配置模块
管理所有环境变量和项目配置
采用Pydantic Settings实现配置集中管理
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """应用配置类
    
    所有配置项从环境变量读取，遵循12-Factor App原则
    敏感信息绝不硬编码到代码中
    """
    
    # 应用基础配置
    APP_NAME: str = "Ticket System MVP"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # 数据库配置 - MySQL异步驱动
    # 格式: mysql+aiomysql://user:password@host:port/database
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/ticket_system"
    
    # Redis配置 - 用于Token黑名单
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # JWT配置
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    # Access Token有效期: 2小时(秒)
    ACCESS_TOKEN_EXPIRE_SECONDS: int = 7200
    # Refresh Token有效期: 7天(秒)
    REFRESH_TOKEN_EXPIRE_SECONDS: int = 604800
    
    # 密码加密配置
    BCRYPT_ROUNDS: int = 12
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        """Pydantic配置"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）
    
    使用lru_cache确保配置只被实例化一次，提升性能
    这是FastAPI依赖注入的常用模式
    
    Returns:
        Settings: 配置实例
    """
    return Settings()


# 导出配置实例供全局使用
settings = get_settings()
