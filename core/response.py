"""
统一响应格式模块
提供标准化的API响应格式
企业级项目中，统一的响应格式有助于前端统一处理
"""
from typing import Any, Dict, Optional, Generic, TypeVar
from pydantic import BaseModel
from fastapi import status
from fastapi.responses import JSONResponse

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """统一响应模型
    
    所有API接口都返回此标准格式，包含：
    - code: 业务状态码(不是HTTP状态码)
    - msg: 提示信息
    - data: 响应数据(泛型，根据接口不同变化)
    
    设计思路：
    1. 统一的响应格式便于前端封装统一处理逻辑
    2. code区分业务成功失败(200表示成功，其他表示各类错误)
    3. 泛型支持让不同类型数据都能被正确序列化
    
    Example:
        成功响应: {"code": 200, "msg": "操作成功", "data": {...}}
        失败响应: {"code": 400, "msg": "参数错误", "data": null}
    """
    
    code: int = 200
    msg: str = "操作成功"
    data: Optional[T] = None


class ErrorResponse(BaseModel):
    """错误响应模型
    
    用于标准化错误响应格式
    """
    code: int
    msg: str
    data: Optional[Any] = None


def success_response(
    data: Any = None,
    message: str = "操作成功",
    code: int = 200
) -> Dict[str, Any]:
    """成功响应
    
    标准成功响应格式：
    {
        "code": 200,
        "msg": "操作成功",
        "data": {...}
    }
    
    Args:
        data: 响应数据，可以是任何类型
        message: 提示消息
        code: 状态码，默认200
        
    Returns:
        Dict[str, Any]: 标准响应字典
    """
    return {
        "code": code,
        "msg": message,
        "data": data
    }


def error_response(
    message: str = "操作失败",
    code: int = 500,
    data: Any = None
) -> JSONResponse:
    """错误响应
    
    标准错误响应格式：
    {
        "code": 500,
        "msg": "错误信息",
        "data": null
    }
    
    Args:
        message: 错误消息
        code: 错误码，默认500
        data: 可选的错误详情数据
        
    Returns:
        JSONResponse: FastAPI JSON响应对象
    """
    return JSONResponse(
        status_code=get_http_status(code),
        content={
            "code": code,
            "msg": message,
            "data": data
        }
    )


def get_http_status(code: int) -> int:
    """获取HTTP状态码
    
    将业务状态码转换为标准HTTP状态码
    
    Args:
        code: 业务状态码
        
    Returns:
        int: HTTP状态码
    """
    # 业务状态码与HTTP状态码的映射
    status_mapping = {
        200: status.HTTP_200_OK,
        400: status.HTTP_400_BAD_REQUEST,
        401: status.HTTP_401_UNAUTHORIZED,
        403: status.HTTP_403_FORBIDDEN,
        404: status.HTTP_404_NOT_FOUND,
        409: status.HTTP_409_CONFLICT,
        422: status.HTTP_422_UNPROCESSABLE_ENTITY,
        500: status.HTTP_500_INTERNAL_SERVER_ERROR,
    }
    return status_mapping.get(code, status.HTTP_500_INTERNAL_SERVER_ERROR)
