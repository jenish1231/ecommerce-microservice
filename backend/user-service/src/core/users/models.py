import enum
import uuid

from sqlalchemy import (
    CHAR,
    Boolean,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import CITEXT, INET, JSONB, TIMESTAMP, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    __table_args__ = {"schema": "users"}


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class UserStatus(str, enum.Enum):
    active = "active"
    locked = "locked"
    suspended = "suspended"
    deleted = "deleted"


class AuthProvider(str, enum.Enum):
    local = "local"
    google = "google"
    apple = "apple"
    facebook = "facebook"


class AddressType(str, enum.Enum):
    shipping = "shipping"
    billing = "billing"
    both = "both"


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(CITEXT, nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String(20))
    password_hash: Mapped[str | None] = mapped_column(Text)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[UserStatus] = mapped_column(
        nullable=False, default=UserStatus.active
    )
    email_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    phone_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    auth_provider: Mapped[AuthProvider] = mapped_column(
        nullable=False, default=AuthProvider.local
    )
    provider_user_id: Mapped[str | None] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    locale: Mapped[str] = mapped_column(String(10), nullable=False, default="en-US")
    timezone: Mapped[str] = mapped_column(String(50), nullable=False, default="UTC")
    failed_login_count: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0
    )
    locked_until: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))
    last_login_at: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))
    created_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    deleted_at: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))

    addresses: Mapped[list["UserAddress"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    email_verifications: Mapped[list["EmailVerification"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    password_reset_tokens: Mapped[list["PasswordResetToken"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    notification_preferences: Mapped["NotificationPreference | None"] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )

    __table_args__ = (
        Index("idx_users_email", "email"),
        Index("idx_users_status", "status"),
        Index(
            "idx_users_phone",
            "phone",
        ),
        Index(
            "idx_users_deleted_at",
            "deleted_at",
        ),
        {"schema": "users"},
    )


class UserAddress(Base):
    __tablename__ = "user_addresses"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.users.id", ondelete="CASCADE"),
        nullable=False,
    )
    type: Mapped[AddressType] = mapped_column(
        nullable=False, default=AddressType.shipping
    )
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    label: Mapped[str | None] = mapped_column(String(50))
    recipient_name: Mapped[str] = mapped_column(String(200), nullable=False)
    line1: Mapped[str] = mapped_column(String(255), nullable=False)
    line2: Mapped[str | None] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str | None] = mapped_column(String(100))
    postal_code: Mapped[str] = mapped_column(String(20), nullable=False)
    country_code: Mapped[str] = mapped_column(CHAR(2), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user: Mapped["User"] = relationship(back_populates="addresses")

    __table_args__ = (
        Index("idx_user_addresses_user_id", "user_id"),
        Index(
            "idx_user_addresses_is_default",
            "user_id",
            "is_default",
        ),
        UniqueConstraint(
            "user_id",
            "type",
            name="uq_user_address_default",
        ),
        {"schema": "users"},
    )


class EmailVerification(Base):
    __tablename__ = "email_verifications"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.users.id", ondelete="CASCADE"),
        nullable=False,
    )
    token: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    new_email: Mapped[str] = mapped_column(CITEXT, nullable=False)
    expires_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False
    )
    used_at: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))
    created_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="email_verifications")

    __table_args__ = (
        Index("idx_email_verif_token", "token"),
        Index("idx_email_verif_user_id", "user_id"),
        {"schema": "users"},
    )


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.users.id", ondelete="CASCADE"),
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    expires_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False
    )
    used_at: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))
    ip_address: Mapped[INET | None] = mapped_column(INET)
    created_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="password_reset_tokens")

    __table_args__ = (
        Index("idx_pwd_reset_user_id", "user_id"),
        {"schema": "users"},
    )


class UserSession(Base):
    __tablename__ = "user_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.users.id", ondelete="CASCADE"),
        nullable=False,
    )
    refresh_token: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    device_info: Mapped[dict | None] = mapped_column(JSONB)
    ip_address: Mapped[INET | None] = mapped_column(INET)
    last_active_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False
    )
    revoked_at: Mapped[TIMESTAMP | None] = mapped_column(TIMESTAMP(timezone=True))
    created_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="sessions")

    __table_args__ = (
        Index("idx_user_sessions_user_id", "user_id"),
        Index("idx_user_sessions_expires_at", "expires_at"),
        {"schema": "users"},
    )


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    email_order: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    email_marketing: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    sms_order: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sms_marketing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    push_order: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    push_marketing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    updated_at: Mapped[TIMESTAMP] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user: Mapped["User"] = relationship(back_populates="notification_preferences")

    __table_args__ = {"schema": "users"}
