import uuid
from sqlalchemy.dialects.postgresql import UUID

from datetime import datetime
from sqlalchemy.sql import func
from sqlalchemy import (Column, Text, Integer, String, Boolean, DateTime, JSON, Index, ForeignKey, UniqueConstraint)

from app.db.base import Base
from sqlalchemy.orm import relationship

class UsersTable(Base):
    __tablename__ = "users"

    __table_args__ = (
        Index("idx_users_email", "email", unique=True),
        Index("idx_users_role", "role_id"),
        {"schema": "public"},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), nullable=False, unique=True)
    user_name = Column(String(100), nullable=False)
    password_hash = Column(String, nullable=False)

    is_active = Column(Boolean, default=True)

    role_id = Column(UUID(as_uuid=True), ForeignKey("public.roles.id"))
    role = Column(String(50))

    last_login_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")

    refresh_tokens = relationship("RefreshToken", back_populates="user", passive_deletes=True)