from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime
)

from sqlalchemy.orm import relationship

from src.database.base import Base
from src.database.mixins import TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id_user = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    password = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    api_keys = relationship(
        "APIKey",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class APIKey(Base, TimestampMixin):
    __tablename__ = "api_keys"

    id_api_key = Column(
        Integer,
        primary_key=True,
        index=True
    )

    id_user = Column(
        Integer,
        ForeignKey("users.id_user", ondelete="CASCADE"),
        nullable=False
    )

    secret_key = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    expires_at = Column(
        DateTime,
        nullable=True
    )

    last_used_at = Column(
        DateTime,
        nullable=True
    )

    is_revoked = Column(
        Boolean,
        default=False,
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="api_keys"
    )