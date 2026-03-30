from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.db_model.base import Base

if TYPE_CHECKING:
    from model.db_model.user import User


class Ticket(Base):
    __tablename__ = "biz_ticket"
    __table_args__ = {"comment": "工单表"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键ID")
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True, comment="工单标题")
    content: Mapped[str | None] = mapped_column(Text, comment="工单内容")
    status: Mapped[int] = mapped_column(default=0, nullable=False, index=True, comment="工单状态(0-待处理,1-处理中,2-已完成,3-已关闭)")
    priority: Mapped[int] = mapped_column(default=1, nullable=False, comment="优先级(0-低,1-普通,2-高,3-紧急)")
    creator_id: Mapped[int] = mapped_column(ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False, comment="创建人ID")
    handler_id: Mapped[int | None] = mapped_column(ForeignKey("sys_user.id", ondelete="SET NULL"), comment="处理人ID")
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False, comment="是否删除")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间"
    )

    # 关系定义
    creator: Mapped["User"] = relationship(
        back_populates="created_tickets", foreign_keys="Ticket.creator_id", lazy="selectin"
    )
    handler: Mapped["User | None"] = relationship(
        back_populates="handled_tickets", foreign_keys="Ticket.handler_id", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Ticket(id={self.id}, title={self.title}, status={self.status})>"
