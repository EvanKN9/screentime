import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Table,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from screentime_api.base import Base

auth_users = Table(
    "users",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    schema="auth",
)

class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.id"),
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    memberships: Mapped[list["GroupMembership"]] = relationship(
        back_populates="account",
    )

class Group(Base):
    __tablename__ = "groups"

    __table_args__ = (
        CheckConstraint(
            "name = btrim(name) AND char_length(name) BETWEEN 1 AND 100",
            name="ck_groups_name_normalized",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    memberships: Mapped[list["GroupMembership"]] = relationship(
        back_populates="group"
    )

class GroupMembership(Base):
    __tablename__ = "group_memberships"


    __table_args__ = (
        CheckConstraint(
            "role IN ('member', 'admin', 'owner')",
            name="ck_group_memberships_role",
        ),


        Index(
            "uq_group_memberships_one_owner",
            "group_id",
            unique=True,
            postgresql_where=text("role = 'owner'"),
        ),
    )

    group_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("groups.id"),
        primary_key=True,
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("accounts.id"), 
        primary_key=True
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    account: Mapped[Account] = relationship(
        back_populates="memberships"
    )

    group: Mapped[Group] = relationship(
        back_populates="memberships"
    )