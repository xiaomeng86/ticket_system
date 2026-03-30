from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import Column, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.db_model.base import Base

if TYPE_CHECKING:
    from model.db_model.permission import Permission
    from model.db_model.user import User


# 角色权限关联表
role_permission = Table(
    "sys_role_permission",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("sys_role.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("sys_permission.id"), primary_key=True),
)


class Role(Base):
    __tablename__ = "sys_role"
    __table_args__ = {"comment": "角色表"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键ID")
    role_name: Mapped[str] = mapped_column(
        unique=True, nullable=False, index=True, comment="角色名称"
    )
    role_code: Mapped[str] = mapped_column(
        unique=True, nullable=False, index=True, comment="角色代码"
    )
    description: Mapped[str | None] = mapped_column(Text, comment="角色描述")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间"
    )

    # 关系定义
    users: Mapped[List["User"]] = relationship(
        secondary="sys_user_role", back_populates="roles", lazy="selectin"
    )
    permissions: Mapped[List["Permission"]] = relationship(
        secondary=role_permission, back_populates="roles", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Role(id={self.id}, role_name={self.role_name}, role_code={self.role_code})>"
