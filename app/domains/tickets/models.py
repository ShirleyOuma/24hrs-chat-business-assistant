import uuid
from pydantic import BaseModel
from datetime import datetime

from sqlalchemy import Column, String, Boolean, Integer, Float, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base

class Ticket(Base):
    """
    Ticket Model

    Args:
        Base (_type_): db
    """
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    client_id = Column(String, index=True)

    intent = Column(String)
    confidence = Column(Float)
    priority = Column(String, default="normal")
    language = Column(String)

    slots = Column(JSON)
    status = Column(String, default="open")
    assigned_to = Column(String, nullable=True)
    last_message = Column(String, nullable=True)

    
    # expires_in = Column(Float)
    # agent_id = Column(JSON)
    # locked = Column(JSON)
    # locked_at=Column(DateTime, default=datetime.utcnow)
    # session_token = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class TicketQueue(Base):
    __tablename__ = "ticket_queues"

    id = Column(String, primary_key=True)
    name = Column(String, unique=True)

    # Example: ["billing", "refund", "pricing"]
    intents = Column(JSON)

    priority = Column(Integer, default=3)  # 1 = highest
    sla_minutes = Column(Integer, default=60)

    auto_assign = Column(String, nullable=True)  # agent_id or team

class Agent(Base):
    """
    ensures tickets are distributed fairly among agents.

        - queues: Which ticket queues the agent can handle.

        - max_capacity: Prevent overloading an agent.

        - current_load: Number of tickets currently assigned.

        - online: Only assign tickets to online agents.

    Args:
        Base (_type_): db
    """
    __tablename__ = "agents"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    queues = Column(JSON)          # List of queue_ids they can handle
    max_capacity = Column(Integer) # Max concurrent tickets
    current_load = Column(Integer, default=0)
    online = Column(Boolean, default=True)
