"""
FastAPI全局异常处理器模块
集中处理应用中所有类型的异常
企业级项目必备：统一错误处理、标准化错误响应、隐藏敏感信息
"""
import logging
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError

from core.exception import BusinessException, ValidationException, NotFoundException
from core.response import error_response

# 获取日志记录器
logger = logging.getLogger("ticket_system")


async def business_exception_handler(
    request: Request, 
    exc: BusinessException
) -> Any:
    """处理业务异常
    
    处理所有继承自BusinessException的自定义业务异常
    包括：AuthenticationException、AuthorizationException、
          NotFoundException、ValidationException、DuplicateException
    
    特点：
    1. 根据异常code返回对应的HTTP状态码
    2. 返回标准化的错误响应格式
    3. 记录警告日志（业务异常属于客户端错误）
    
    Args:
        request: FastAPI请求对象
        exc: 业务异常实例
        
    Returns:
        JSONResponse: 标准错误响应
    """
    logger.warning(
        f"业务异常 - Path: {request.url.path} - "
        f"Code: {exc.code} - Message: {exc.message}"
    )
    
    return error_response(
        message=exc.message,
        code=exc.code
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> Any:
    """处理请求参数验证异常
    
    处理FastAPI的请求参数验证失败（RequestValidationError）
    通常发生在：路径参数、查询参数、请求体校验失败时
    
    特点：
    1. 提取第一个错误信息作为提示
    2. 返回422状态码和详细错误信息
    3. 记录警告日志
    
    Args:
        request: FastAPI请求对象
        exc: 验证异常实例
        
    Returns:
        JSONResponse: 标准错误响应，包含详细验证错误
    """
    # 提取验证错误详情
    errors = exc.errors()
    error_details = []
    
    for error in errors:
        field = ".".join(str(loc) for loc in error.get("loc", []))
        msg = error.get("msg", "")
        error_details.append(f"{field}: {msg}")
    
    # 简化错误信息，取第一个作为主要提示
    first_error = error_details[0] if error_details else "请求参数错误"
    
    logger.warning(
        f"参数验证失败 - Path: {request.url.path} - "
        f"Errors: {error_details}"
    )
    
    return error_response(
        message=f"参数校验失败: {first_error}",
        code=422,
        data=error_details if len(error_details) > 1 else None
    )


async def integrity_error_handler(
    request: Request,
    exc: IntegrityError
) -> Any:
    """处理数据库完整性错误
    
    处理SQLAlchemy的IntegrityError，主要包括：
    - 唯一性约束冲突（Duplicate entry）
    - 外键约束失败
    - 非空约束违反
    
    特点：
    1. 解析错误信息，判断是否为唯一性冲突
    2. 返回409状态码（资源冲突）
    3. 记录错误日志
    4. 不向客户端暴露数据库细节
    
    Args:
        request: FastAPI请求对象
        exc: 数据库完整性错误实例
        
    Returns:
        JSONResponse: 标准错误响应
    """
    error_msg = str(exc.orig) if exc.orig else str(exc)
    
    # 判断是否为唯一性约束冲突
    if "Duplicate entry" in error_msg or "unique" in error_msg.lower():
        message = "数据已存在，请勿重复提交"
        code = 409
    elif "foreign key" in error_msg.lower():
        message = "关联数据不存在"
        code = 400
    else:
        message = "数据操作失败，请检查数据完整性"
        code = 400
    
    logger.error(
        f"数据库完整性错误 - Path: {request.url.path} - "
        f"Error: {error_msg}"
    )
    
    return error_response(
        message=message,
        code=code
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
) -> Any:
    """处理通用未捕获异常
    
    作为最后的异常捕获处理器，处理所有未被前面处理器捕获的异常
    包括：
    - 代码bug导致的异常
    - 第三方服务异常
    - 系统级异常
    
    安全原则：
    1. 不向客户端暴露内部异常细节（如堆栈信息）
    2. 统一返回"服务器内部错误"
    3. 详细记录错误日志用于排查
    
    Args:
        request: FastAPI请求对象
        exc: 通用异常实例
        
    Returns:
        JSONResponse: 标准错误响应（不暴露内部错误）
    """
    # 记录详细错误信息（用于排查）
    logger.exception(
        f"未捕获异常 - Path: {request.url.path} - "
        f"Method: {request.method} - Exception: {exc}"
    )
    
    # 返回通用错误，不暴露内部细节
    return error_response(
        message="服务器内部错误，请稍后重试",
        code=500
    )


# 用于注册到FastAPI应用的异常处理器字典
exception_handlers = {
    # 业务异常（包括其子类）
    BusinessException: business_exception_handler,
    NotFoundException: business_exception_handler,
    ValidationException: business_exception_handler,
    
    # FastAPI验证异常
    RequestValidationError: validation_exception_handler,
    
    # 数据库异常
    IntegrityError: integrity_error_handler,
    
    # 通用异常（必须放在最后）
    Exception: general_exception_handler,
}
