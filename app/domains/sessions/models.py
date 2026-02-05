# models/session.py

import uuid
from datetime import datetime, timedelta
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Boolean,
    ForeignKey,
    Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base


# ============================
# models/Session
# ============================
class Session(Base):
    __tablename__ = "sessions"
    __table_args__ = (
        Index("idx_sessions_user_id", "user_id"),
        Index("idx_sessions_refresh_token_hash", "refresh_token_hash"),
        {"schema": "public"}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("public.users.id"), nullable=False)

    refresh_token_hash = Column(String, nullable=False, unique=True)

    device_id = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    # updated_at = Column(DateTime, default=datetime.utcnow)
    last_seen_at = Column(DateTime, default=datetime.utcnow)

    expires_at = Column(
        DateTime,
        default=lambda: datetime.utcnow() + timedelta(days=30)
    )

    revoked_at = Column(DateTime, nullable=True)

    is_active = Column(Boolean, default=True)

    user = relationship("UsersTable", back_populates="sessions")


    def revoke(self):
        self.revoked_at = datetime.utcnow()
        self.is_active = False
