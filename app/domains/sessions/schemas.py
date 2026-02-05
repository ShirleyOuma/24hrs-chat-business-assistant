from uuid import UUID
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class SessionContext:
    session_id: UUID
    user_id: UUID
    device_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    started_at: datetime
