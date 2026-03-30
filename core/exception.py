"""
自定义业务异常模块
定义项目中使用的自定义异常类
这是企业级项目的标准做法，区分业务异常和系统异常
"""


class BusinessException(Exception):
    """业务异常基类
    
    所有业务相关的异常都继承此类
    业务异常返回给客户端的状态码通常是400，表示请求参数或业务逻辑错误
    
    设计思路：
    1. 区分业务异常(客户端错误)和系统异常(服务端错误)
    2. 业务异常返回明确的错误码和提示信息
    3. 系统异常统一返回500，不暴露内部细节
    """
    
    def __init__(self, code: int = 400, message: str = "业务操作失败"):
        self.code = code
        self.message = message
        super().__init__(self.message)


class AuthenticationException(BusinessException):
    """认证异常
    
    用户未登录、Token无效或过期时使用
    对应HTTP状态码401
    """
    
    def __init__(self, message: str = "认证失败，请重新登录"):
        super().__init__(code=401, message=message)


class AuthorizationException(BusinessException):
    """授权异常
    
    用户没有权限执行某项操作时使用
    对应HTTP状态码403
    """
    
    def __init__(self, message: str = "无权执行此操作"):
        super().__init__(code=403, message=message)


class NotFoundException(BusinessException):
    """资源不存在异常
    
    查询的资源不存在时使用
    对应HTTP状态码404
    """
    
    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message)


class ValidationException(BusinessException):
    """数据验证异常
    
    请求参数验证失败时使用
    对应HTTP状态码422
    """
    
    def __init__(self, message: str = "请求参数错误"):
        super().__init__(code=422, message=message)


class DuplicateException(BusinessException):
    """数据重复异常
    
    唯一性约束冲突时使用(如邮箱已存在)
    对应HTTP状态码409
    """
    
    def __init__(self, message: str = "数据已存在"):
        super().__init__(code=409, message=message)
