from uuid import UUID
from pydantic import BaseModel
from typing import Optional, Dict, Literal, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class TicketResponse(BaseModel):
        id: UUID

        client_id: UUID

        intent: str
        confidence: float
        priority: str
        language: str

        slots: dict
        status: str
        assigned_to: str
        last_message: str
        
        # agent_id: UUID
        # locked: bool
        # locked_at: datetime.utcnow)

        # created_at: datetime.utcnow
        # updated_at: datetime.utcnow


class TicketRequest(BaseModel):
        locked_at: Optional[datetime] = None
        status: Optional[str] = None
        priority: Optional[str] = None

        client_id: UUID

        intent: str
        confidence: float
        priority: str
        language: str

        slots: dict
        status: str
        assigned_to: str
        last_message: str
        
        # agent_id: UUID
        # locked: bool
        # locked_at: datetime.utcnow)

        # created_at: datetime.utcnow
        # updated_at: datetime.utcnow

# Todo Change Ids TO uuid4 
class TicketAssign(BaseModel):
    ticket_id: str = Field(..., min_length=1)
    agent_id: str = Field(..., min_length=1)
    locked_at: Optional[datetime] = None
    status: Optional[str] = None
    priority: Optional[str] = None

    @field_validator("ticket_id", "agent_id")
    @classmethod
    def not_empty(cls, v: str):
        if not v.strip():
            raise ValueError("Field cannot be empty")
        return v

class TicketCreate(BaseModel):
    client_id: str
    intent: str
    confidence: float
    language: str
    slots: Optional[Dict[str, Any]] = None
    last_message: Optional[str] = None

    @field_validator("client_id", "intent", "language")
    @classmethod
    def not_empty(cls, v: str):
        if not v.strip():
            raise ValueError("Field cannot be empty")
        return v

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    priority: Optional[str] = None
    last_message: Optional[str] = None

class TicketOut(BaseModel):
    id: UUID
    client_id: str
    intent: str
    confidence: float
    priority: str
    status: str
    assigned_to: Optional[str]

    class Config:
        from_attributes = True

class TicketQueryParams(BaseModel):
    intent: Optional[str] = None
    priority: Optional[str] = None
    language: Optional[str] = None
    assigned_to: Optional[str] = None

    sort_by: Optional[
        Literal["created_at", "updated_at", "priority", "confidence"]
    ] = "created_at"

    sort_order: Optional[Literal["asc", "desc"]] = "desc"

class TicketQueryParams_agent(BaseModel):
    client_id: Optional[str] = None
    agent_id: Optional[str] = None
    ticket_id: Optional[UUID] = None
    status: Optional[str] = None

    sort_by: Literal[
        "created_at", "updated_at", "priority", "confidence"
    ] = "created_at"

    sort_order: Literal["asc", "desc"] = "desc"

class TicketIdRequest(BaseModel):
    ticket_id: Optional[UUID]
    client_id: Optional[UUID]
    agent_id: Optional[UUID]

class UpdateTicketStatusRequest(BaseModel):
    ticket_id: UUID
    status: str
    message: str | None = None
    assigned_to: str | None = None
