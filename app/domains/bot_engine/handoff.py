import traceback
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.tickets.services import TicketService
from app.domains.analytics.services import AnalyticsManager
from app.domains.tickets.schemas import TicketCreate

class HandoffLogic:
    def __init__(
        self, 
        db: AsyncSession, 
        analytics = AnalyticsManager, 
        ticket_services=TicketService
        ):
        self.db = db
        self.analytics = analytics
        self.ticket_services = ticket_services(db, analytics=AnalyticsManager)

    # Initialize AnalyticsManager instance
    async def agent_human_handoff(
        self,
        session_state,
        client_id,
        websocket,
        confidence,
    ):
        """
            - Create Ticket
            - Confirm Message 

            Logs: 
                - Create Ticket
                - Agent Handoff

            Args:
                session_state (SessionState): _description_
                client_id (UUID): _description_
                websocket (class): _description_
                confidence (float): _description_

            Raises:
                e: Exception

        """
        try:
            # ---------------------------------
            # Create Ticket
            # ---------------------------------
            ticketPayload = TicketCreate(
                client_id=client_id,
                intent="human_handoff",
                slots=session_state.collected_slots,
                language=session_state.language,
                confidence=10
            )

            ticket = await self.ticket_services.create_ticket(payload=ticketPayload)

            if ticket.id:

                # ---------------------------------
                # "Confirm Message"
                # ---------------------------------
                # await conn_manager_client.send(client_id, ticket_status(
                #     ticket_id=ticket.id,
                #     status="created",
                #     message="🎫 Your support ticket has been created."
                # ))
                await websocket.send(client_id, message="🎫 Your support ticket has been created.")
            

            # ---------------------------------
            # Log Analytics --- 
            # ---------------------------------
            
            # - Ticket Creation
            # self.analytics.log_ticket_creation(ticket.id, client_id, "human_handoff", {}, session_state.language) 

            # # - Agent Handoff
            # self.analytics.log_handoff_trigger(client_id, reason="human_handoff_no_slots")

            return ticket
        
        except Exception as e:
            # traceback.print_exc()
            raise e