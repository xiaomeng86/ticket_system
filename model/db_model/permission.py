from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from model.db_model.base import Base

if TYPE_CHECKING:
    from model.db_model.role import Role


class Permission(Base):
    __tablename__ = "sys_permission"
    __table_args__ = {"comment": "权限表"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键ID")
    permission_name: Mapped[str] = mapped_column(nullable=False, comment="权限名称")
    permission_code: Mapped[str] = mapped_column(
        unique=True, nullable=False, index=True, comment="权限代码"
    )
    description: Mapped[str | None] = mapped_column(Text, comment="权限描述")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间"
    )

    # 关系定义
    roles: Mapped[List["Role"]] = relationship(
        secondary="sys_role_permission", back_populates="permissions", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Permission(id={self.id}, permission_name={self.permission_name}, permission_code={self.permission_code})>"
