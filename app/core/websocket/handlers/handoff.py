import traceback

from sessions.redis_store import save_session
from api.websocket.managers.tickets import TicketStatusUpdate as ticket_status, conn_manager_tickets

from services.tickets.main import create_ticket, assign_agent, update_ticket_status
from services.analytics.main import AnalyticsManager  


# Initialize AnalyticsManager instance
analytics = AnalyticsManager()

async def handle_human_handoff(
    session_state,
    client_id,
    websocket_manager,
    confidence,
):
    """
    Create Ticket -> Confirm Message -> Assign Agent

    Args:
        session_state (SessionState): _description_
        client_id (UUID): _description_
        websocket_manager (class): _description_
        confidence (float): _description_

    Raises:
        e: Exception
    """
    try:
        # ---------------------------------
        # 1️⃣ Create Ticket
        # ---------------------------------
        ticket = await create_ticket(
            client_id=client_id,
            intent="human_handoff",
            slots=session_state.collected_slots,
            language=session_state.language,
            confidence=confidence
        )

        # Log Analytics 
        # - Ticket Creation
        analytics.log_ticket_creation(ticket.id, client_id, "human_handoff", {}, session_state.language) 

        # # "Confirm Message"
        # await conn_manager_tickets.send_update(client_id, ticket_status(
        #     ticket_id=ticket.id,
        #     status="created",
        #     message="🎫 Your support ticket has been created."
        # ))

        # ---------------------------------
        # 1️⃣ Assign Agent
        # ---------------------------------
        # agent = assign_agent(ticket) 
        
        # If Agent UPdate Ticket Status 
        # if agent:
        #     update_ticket_status(ticket, "assigned", agent.name)
        #     await conn_manager_tickets.send_update(client_id, ticket_status(
        #         ticket_id=ticket.id,
        #         status="assigned",
        #         agent_name=agent.name,
        #         message=f"👤 Assigned to agent {agent.name}."
        #     ))

        #     # Log Analytics ----
        #     # - Agent Response
        #     analytics.log_agent_response(agent.name, ticket.id, response_time_seconds=0)
        
        # # Else Send Client No Agents Available              
        # else:
        #     await conn_manager_tickets.send_update(client_id, ticket_status(
        #         ticket_id=ticket.id,
        #         status="queued",
        #         message="⚠️ No agents available. Your ticket is in the queue."
        #     ))


        # session_state.reset()
        # save_session(client_id, session_state.to_dict())

        # todo: Update Session 
        #       - Save Save Ticket to Session

        # Log Analytics --- 
        # - Human Handoff
        analytics.log_handoff_trigger(client_id, reason="human_handoff_no_slots")

        return ticket
    
    except Exception as e:
        
        traceback.print_exc()
        raise e