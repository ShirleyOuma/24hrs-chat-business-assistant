from uuid import UUID
from pydantic import BaseModel
from typing import Optional, Dict, Literal, Any

class TicketCreate(BaseModel):
    client_id: str
    intent: str
    confidence: float
    language: str
    slots: Optional[Dict[str, Any]] = None
    last_message: Optional[str] = None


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


class TicketIdRequest(BaseModel):
    ticket_id: UUID


class UpdateTicketStatusRequest(BaseModel):
    ticket_id: UUID
    status: str
    message: str | None = None
    assigned_to: str | None = None
