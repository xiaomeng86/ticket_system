"""
全局常量定义模块
集中管理项目中使用的所有常量
避免魔法字符串和数字分散在代码各处
"""
from enum import Enum


class TicketStatus(str, Enum):
    """工单状态枚举
    
    使用Enum定义状态常量，避免魔法字符串
    状态流转规则: pending -> processing -> resolved -> closed
    """
    PENDING = "pending"      # 待处理
    PROCESSING = "processing"  # 处理中
    RESOLVED = "resolved"    # 已解决
    CLOSED = "closed"        # 已关闭
    
    @classmethod
    def get_allowed_transitions(cls) -> dict:
        """获取允许的状态流转规则
        
        定义工单状态的有限状态机
        明确哪些状态可以流转到哪些状态
        
        Returns:
            dict: 状态流转映射表
        """
        return {
            cls.PENDING: [cls.PROCESSING],           # 待处理只能流转到处理中
            cls.PROCESSING: [cls.RESOLVED, cls.PENDING],  # 处理中可流转到已解决或退回待处理
            cls.RESOLVED: [cls.CLOSED, cls.PROCESSING],   # 已解决可流转到已关闭或重新处理
            cls.CLOSED: []                           # 已关闭为终态，不可再流转
        }
    
    @classmethod
    def can_transition(cls, from_status: str, to_status: str) -> bool:
        """检查状态流转是否合法
        
        Args:
            from_status: 当前状态
            to_status: 目标状态
            
        Returns:
            bool: 是否允许流转
        """
        transitions = cls.get_allowed_transitions()
        current_status = cls(from_status)
        target_status = cls(to_status)
        return target_status in transitions.get(current_status, [])


class TicketPriority(str, Enum):
    """工单优先级枚举"""
    LOW = "low"      # 低
    MEDIUM = "medium"  # 中
    HIGH = "high"    # 高
    URGENT = "urgent"  # 紧急


class UserStatus(int, Enum):
    """用户状态枚举"""
    DISABLED = 0  # 禁用
    ENABLED = 1   # 启用


class RoleCode(str, Enum):
    """角色标识枚举
    
    RBAC权限模型的角色定义
    """
    ADMIN = "admin"   # 超级管理员
    COMMON = "common"  # 普通用户


class PermissionCode(str, Enum):
    """权限标识枚举
    
    RBAC权限模型的权限定义
    权限粒度控制在接口级别
    """
    TICKET_CREATE = "ticket:create"  # 工单创建
    TICKET_MANAGE = "ticket:manage"  # 工单管理(查看所有、编辑他人工单)
    USER_MANAGE = "user:manage"      # 用户管理


# Token过期时间常量
ACCESS_TOKEN_EXPIRE_MINUTES = 120  # 2小时
REFRESH_TOKEN_EXPIRE_DAYS = 7  # 7天

# 分页默认参数
DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100

# 数据库表名常量
class TableName:
    """数据库表名常量"""
    USER = "sys_user"
    ROLE = "sys_role"
    USER_ROLE = "sys_user_role"
    PERMISSION = "sys_permission"
    ROLE_PERMISSION = "sys_role_permission"
    TICKET = "biz_ticket"
