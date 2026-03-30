"""API模块导出

导出所有API路由和依赖。
"""

from fastapi import APIRouter

# 创建主API路由器
api_router = APIRouter()

# 导入并注册子路由
# 直接从api.v1导入api_router_v1
try:
    from api.v1 import api_router_v1
    api_router.include_router(api_router_v1)
    print("✓ API v1路由已注册")
except ImportError as e:
    print(f"✗ API v1路由导入失败: {e}")

# 导出依赖（简化版本）
__all__ = ["api_router"]
