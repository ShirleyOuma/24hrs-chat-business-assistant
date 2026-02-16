from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.tickets.schemas import TicketCreate
from app.domains.tickets.services import TicketService
from app.domains.analytics.services import AnalyticsManager
from app.core.session_state_manager.session import SessionState


class HandoffLogic:
    """
    Handles escalation of conversations to a human agent.

    Responsibilities:
    -----------------
    1. Detect critical or fallback intents.
    2. Create a support ticket for human intervention.
    3. Notify the user via WebSocket.
    4. Track analytics for SLA and reporting.
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize HandoffLogic with database session, analytics, and ticket services.

        Args:
            db (AsyncSession): Async SQLAlchemy session
        """
        self.db: AsyncSession = db
        self.analytics: AnalyticsManager = AnalyticsManager(db)
        self.ticket_services: TicketService = TicketService(db)

    
    # --------------------------
    # Public Method: Check Handoff
    # --------------------------
    async def check_handoff(self, session_state: SessionState, critical_intent: Optional[str] = None) -> bool:
        if critical_intent and session_state.last_intent == critical_intent:
            session_state.handoff_required = True
            return True
        if session_state.last_intent == "fallback" or session_state.last_confidence < 0.6:
            session_state.handoff_required = True
            return True

        session_state.handoff_required = False
        return False

    # --------------------------
    # Public Method: Human Handoff
    # --------------------------
    async def agent_human_handoff(
        self,
        session_state: SessionState,
        client_id: str,
        websocket: Any,
        confidence: float,
    ):
        """
        Escalate conversation to human agent.

        Steps:
        1. Create a support ticket with collected slots and conversation metadata.
        2. Notify the client that a ticket has been created.
        3. Optionally log analytics events (ticket creation, handoff).

        Args:
            session_state (SessionState): Current session state
            client_id (str): Unique client identifier
            websocket (Any): WebSocket connection to send real-time messages
            confidence (float): Confidence score of last intent detection

        Returns:
            ticket: Created Ticket object

        Raises:
            Exception: Any error during ticket creation or WebSocket notification
        """
        try:
            # ---------------------------------
            # 1️⃣ Prepare Ticket Payload
            # ---------------------------------
            ticket_payload = TicketCreate(
                client_id=client_id,
                intent="human_handoff",
                slots=session_state.collected_slots,
                language=session_state.language,
                confidence=confidence,
            )

            # ---------------------------------
            # 2️⃣ Create Ticket
            # ---------------------------------
            ticket = await self.ticket_services.create_ticket(payload=ticket_payload)

            # ---------------------------------
            # 3️⃣ Notify Client via WebSocket
            # ---------------------------------
            if ticket.id:
                await websocket.send(
                    client_id,
                    message=f"🎫 Your support ticket (ID: {ticket.id}) has been created. An agent will assist you shortly."
                )

            # ---------------------------------
            # 4️⃣ Track Analytics
            # ---------------------------------
            await self.analytics.track_event(
                "human_handoff",
                {
                    "ticket_id": ticket.id,
                    "client_id": client_id,
                    "collected_slots": session_state.collected_slots,
                    "confidence": confidence,
                }
            )

            return ticket

        except Exception as e:
            # Could also add logging here for SLA monitoring
            raise e
