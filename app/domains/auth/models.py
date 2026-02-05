import uuid
from sqlalchemy.dialects.postgresql import UUID

from datetime import datetime
from app.db.base import Base

from sqlalchemy import String, Boolean, DateTime, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

# ============================
# models/role_permissions
# ============================
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "role_id",
        UUID(as_uuid=True),
        ForeignKey("public.roles.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "permission_id",
        UUID(as_uuid=True),
        ForeignKey("public.permissions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema="public",  # ⚡ Important! Must match Role/Permission schema
)

# ============================
# models/Roles
# ============================
class Role(Base):
    __tablename__ = "roles"
    __table_args__ = {"schema": "public"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, unique=True)
    description: Mapped[str]

    permissions = relationship(
        "Permission",
        secondary="public.role_permissions",
        back_populates="roles",
        lazy="joined", 
        passive_deletes=True,
    )



# ============================
# models/permissions
# ============================
class Permission(Base):
    __tablename__ = "permissions"
    __table_args__ = {"schema": "public"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, unique=True, index=True)
    description: Mapped[str]

    roles = relationship(
        "Role",
        secondary="public.role_permissions",  # ⚡ include schema
        back_populates="permissions",
        lazy="joined",
        passive_deletes=True,
    )


# ============================
# models/refresh_token
# ============================
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"


    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = mapped_column(
        ForeignKey("public.users.id", ondelete="CASCADE"),
        nullable=False
    )

    token_hash: Mapped[str]
    expires_at: Mapped[datetime]
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    user = relationship("UsersTable", back_populates="refresh_tokens")