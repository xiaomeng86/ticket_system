"""
API v1 路由模块
简化版本，不做子路由导入
"""

from fastapi import APIRouter

# 创建v1版本的主路由器
api_router_v1 = APIRouter(prefix="/v1", tags=["API v1"])

__all__ = ["api_router_v1"]
