"""
工单相关的Pydantic Schema模型
"""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict


class TicketPriority(str, Enum):
    """工单优先级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketStatus(str, Enum):
    """工单状态枚举"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketCreate(BaseModel):
    """创建工单入参"""
    title: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="工单标题",
        examples=["系统无法登录"]
    )
    content: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description="工单内容/描述",
        examples=["用户反馈在Chrome浏览器下无法登录系统，提示密码错误，但密码确认是正确的。"]
    )
    priority: TicketPriority = Field(
        default=TicketPriority.MEDIUM,
        description="工单优先级",
        examples=["high"]
    )
    category_id: int | None = Field(
        default=None,
        description="工单分类ID",
        examples=[1]
    )


class TicketUpdate(BaseModel):
    """更新工单入参"""
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
        description="工单标题",
        examples=["[更新] 系统登录问题"]
    )
    content: str | None = Field(
        default=None,
        min_length=10,
        max_length=10000,
        description="工单内容",
        examples=["补充信息：清除浏览器缓存后问题解决。"]
    )
    priority: TicketPriority | None = Field(
        default=None,
        description="工单优先级",
        examples=["low"]
    )
    category_id: int | None = Field(
        default=None,
        description="工单分类ID",
        examples=[2]
    )


class TicketStatusUpdate(BaseModel):
    """状态更新入参"""
    status: TicketStatus = Field(
        ...,
        description="新状态",
        examples=["in_progress"]
    )
    comment: str | None = Field(
        default=None,
        max_length=1000,
        description="状态变更备注",
        examples=["已开始处理，预计2小时内解决"]
    )


class TicketAssignRequest(BaseModel):
    """工单分配请求"""
    assignee_id: int = Field(
        ...,
        description="被分配人ID",
        examples=[5]
    )


class UserSimpleResponse(BaseModel):
    """用户信息简化版（嵌套使用）"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="用户ID", examples=[1])
    username: str = Field(..., description="用户名", examples=["john_doe"])
    email: str = Field(..., description="邮箱", examples=["john@example.com"])


class TicketResponse(BaseModel):
    """工单响应"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="工单ID", examples=[1001])
    title: str = Field(..., description="工单标题", examples=["系统无法登录"])
    content: str = Field(..., description="工单内容", examples=["用户反馈在Chrome浏览器下无法登录..."])
    status: TicketStatus = Field(..., description="工单状态", examples=["open"])
    priority: TicketPriority = Field(..., description="工单优先级", examples=["high"])
    category_id: int | None = Field(default=None, description="分类ID", examples=[1])
    
    creator_id: int = Field(..., description="创建人ID", examples=[10])
    creator: UserSimpleResponse | None = Field(
        default=None,
        description="创建人信息"
    )
    
    assignee_id: int | None = Field(
        default=None,
        description="处理人ID",
        examples=[5]
    )
    assignee: UserSimpleResponse | None = Field(
        default=None,
        description="处理人信息"
    )
    
    created_at: datetime = Field(..., description="创建时间", examples=["2024-01-15T10:30:00"])
    updated_at: datetime | None = Field(
        default=None,
        description="更新时间",
        examples=["2024-01-15T11:45:00"]
    )
    resolved_at: datetime | None = Field(
        default=None,
        description="解决时间",
        examples=["2024-01-15T16:20:00"]
    )


class TicketListRequest(BaseModel):
    """工单列表查询入参"""
    page: int = Field(
        default=1,
        ge=1,
        description="页码，从1开始",
        examples=[1]
    )
    page_size: int = Field(
        default=20,
        ge=1,
        le=100,
        description="每页数量，最大100",
        examples=[20]
    )
    
    # 筛选条件
    status: TicketStatus | None = Field(
        default=None,
        description="按状态筛选",
        examples=["open"]
    )
    priority: TicketPriority | None = Field(
        default=None,
        description="按优先级筛选",
        examples=["high"]
    )
    category_id: int | None = Field(
        default=None,
        description="按分类筛选",
        examples=[1]
    )
    creator_id: int | None = Field(
        default=None,
        description="按创建人筛选",
        examples=[10]
    )
    assignee_id: int | None = Field(
        default=None,
        description="按处理人筛选",
        examples=[5]
    )
    
    # 搜索
    keyword: str | None = Field(
        default=None,
        max_length=100,
        description="搜索关键词（标题）",
        examples=["登录"]
    )
    
    # 排序
    sort_by: str = Field(
        default="created_at",
        description="排序字段",
        examples=["created_at", "updated_at", "priority"]
    )
    sort_order: str = Field(
        default="desc",
        pattern="^(asc|desc)$",
        description="排序方向：asc升序，desc降序",
        examples=["desc", "asc"]
    )


class PaginationInfo(BaseModel):
    """分页信息"""
    page: int = Field(..., description="当前页码", examples=[1])
    page_size: int = Field(..., description="每页数量", examples=[20])
    total: int = Field(..., description="总记录数", examples=[156])
    total_pages: int = Field(..., description="总页数", examples=[8])
    has_next: bool = Field(..., description="是否有下一页", examples=[True])
    has_prev: bool = Field(..., description="是否有上一页", examples=[False])


class TicketListResponse(BaseModel):
    """工单列表响应"""
    items: list[TicketResponse] = Field(
        default_factory=list,
        description="工单列表"
    )
    pagination: PaginationInfo = Field(..., description="分页信息")


class TicketStatisticsResponse(BaseModel):
    """工单统计响应"""
    total: int = Field(..., description="工单总数", examples=[156])
    by_status: dict[str, int] = Field(
        default_factory=dict,
        description="各状态数量",
        examples=[{"open": 45, "in_progress": 30, "pending": 15, "resolved": 50, "closed": 16}]
    )
    by_priority: dict[str, int] = Field(
        default_factory=dict,
        description="各优先级数量",
        examples=[{"low": 30, "medium": 80, "high": 35, "urgent": 11}]
    )
