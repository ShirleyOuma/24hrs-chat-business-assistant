# app/domains/audit/models.py

import uuid
from sqlalchemy import (
    Column, String, Integer, DateTime, JSON, Boolean, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Actor
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    session_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    # Action
    action = Column(String(100), nullable=False, index=True)
    resource = Column(String(100), nullable=True)
    resource_id = Column(UUID(as_uuid=True), nullable=True)

    # Request context
    method = Column(String(10), nullable=True)
    path = Column(String(255), nullable=True)
    status_code = Column(Integer, nullable=True)

    # Client info
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String, nullable=True)

    # Authorization context
    required_permission = Column(String(100), nullable=True)
    permission_granted = Column(Boolean, nullable=True)

    # Extra structured data
    _metadata = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("idx_audit_actor", "user_id", "session_id"),
        Index("idx_audit_action_resource", "action", "resource"),
    )
