from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import Column, ForeignKey, Integer, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.db_model.base import Base

if TYPE_CHECKING:
    from model.db_model.role import Role
    from model.db_model.ticket import Ticket


# 用户角色关联表
user_role = Table(
    "sys_user_role",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("sys_user.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("sys_role.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "sys_user"
    __table_args__ = {"comment": "用户表"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键ID")
    username: Mapped[str] = mapped_column(nullable=False, index=True, comment="用户名")
    email: Mapped[str] = mapped_column(unique=True, nullable=False, index=True, comment="邮箱")
    password_hash: Mapped[str] = mapped_column(nullable=False, comment="密码哈希")
    status: Mapped[int] = mapped_column(default=1, nullable=False, comment="状态(0-禁用,1-启用)")
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False, comment="是否删除")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间"
    )

    # 关系定义
    roles: Mapped[List["Role"]] = relationship(
        secondary=user_role, back_populates="users", lazy="selectin"
    )
    created_tickets: Mapped[List["Ticket"]] = relationship(
        back_populates="creator", foreign_keys="Ticket.creator_id", lazy="selectin"
    )
    handled_tickets: Mapped[List["Ticket"]] = relationship(
        back_populates="handler", foreign_keys="Ticket.handler_id", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"
