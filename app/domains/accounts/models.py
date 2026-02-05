import uuid
from sqlalchemy import Column, String, Boolean, DateTime, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base

class Accounts(Base):
    __tablename__ = "accounts"
    __table_args__ = (
        Index("idx_account_business", "business_type", "industry"),
        {"schema": "public"}
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(150), nullable=False, index=True)
    website = Column(String(150), nullable=False, index=True)
    phone_no = Column(String(150), nullable=False, index=True)
    
    company_name = Column(String(255), nullable=False)
    business_type = Column(String(50))
    industry = Column(String(100))
    country = Column(String(100))
    account_metadata = Column(JSON)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, nullable=True)
