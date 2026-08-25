import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(String, index=True)
    client_id = Column(String, index=True)
    from_role = Column(String) 
    filename = Column(String)
    filetype = Column(String)
    data = Column(Text)  
    caption = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)