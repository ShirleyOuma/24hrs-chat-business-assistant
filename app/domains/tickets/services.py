from uuid import UUID
from typing import Optional 
from datetime import timedelta, datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.analytics.services import AnalyticsManager
from app.core.exception_handlers.main import handle_Service_exception
from app.core.websocket.managers.agent import conn_manager as conn_manager_agent
from app.core.websocket.managers.client import conn_manager as conn_manager_client

from .models import Ticket, TicketQueue, Agent
from .repository import TicketRepository, QueueRepository, AgentRepository
from .schemas import TicketAssign, TicketAssign, TicketCreate, TicketUpdate, TicketQueryParams, TicketQueryParams_agent
from app.utils.helpers import api_response


class TicketService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ticket_repo = TicketRepository(db)
        self.queue_repo = QueueRepository(db)
        self.agent_repo = AgentRepository(db)
        self.analytics = AnalyticsManager(db)

    # ===========================================================================================
    # BASE
    # ===========================================================================================
    # -------------------------
    # Assign Ticket
    # -------------------------
    async def assign_ticket(self, params: TicketAssign ) -> api_response:

        try:
            
            # # CheckTicket Lock, Update Cache 
            # if not await acquire_ticket_lock(ticket_id, agent_id):
                # # raise Conflict("Ticket already locked")
                # raise AssertionError("Ticket already locked !")

            ticket = await self.ticket_repo.get_by_id(ticket_id=params.ticket_id)

            if ticket.assigned_to == params.agent_id:
                # raise Conflict("Ticket already assigned")
                raise AssertionError("Ticket already assigned !")

            ticket = await self.ticket_repo.update_agent(
                    ticket_id= params.ticket_id,
                    agent_id= params.agent_id,
                    status="open"
            )

            if conn_manager_client:
                # Notify new agent
                await conn_manager_client.send(
                    client_id=  params.agent_id,
                    message={"type": "system", "text": f"Ticket {ticket.id} assigned to agent successfully"}
                )

                return api_response(
                    data=ticket,
                    message="Ticket Assigned successfully",
                    status_code=201
                )
            else:
                RuntimeError("sorry unable to assign ticket")

        except Exception as e:
            handle_Service_exception(e, "ASSIGN TICKET")

    # -------------------------
    # Transferred Ticket
    # -------------------------
    async def transfer_ticket(self, params: TicketAssign):

        try:
            ticket = await self.ticket_repo.get_by_id(ticket_id=params.ticket_id)

            if not ticket:
                raise AssertionError("ticket does not exist")

            if ticket.assigned_to == params.agent_id:
                # raise Conflict("Ticket already assigned")
                raise AssertionError("Ticket already assigned !")

            ticket_updated = await self.ticket_repo.update_agent(
                    ticket_id= params.ticket_id,
                    agent_id= params.agent_id,
                    status="open",
                    priority="high"
            )

            if conn_manager_agent:
                # Notify old agent
                await conn_manager_agent.send(
                    agent_id=  ticket.assigned_to,
                    message={"type": "system", "text": "Ticket transferred"}
                )

                # Notify new agent
                await conn_manager_agent.send(
                    agent_id=  params.agent_id,
                    message={"type": "system", "text": f"New ticket {ticket.id} assigned"}
                )

            else:
                raise RuntimeError("Error Unable To Assign Ticket !")

        except Exception as e:
            handle_Service_exception(e, "TRANSFER TICKET")

    # -------------------------
    # Create Ticket
    # -------------------------
    async def create_ticket(self, payload: TicketCreate):
        try:
            # 1️⃣ Determine queue
            queue = await self.queue_repo.find_queue_for_intent(payload.intent)

            assigned_to = None
            priority = "normal"

            if queue:
                priority = str(queue.priority)

                # 2️⃣ Auto-assign agent
                agent = await self.agent_repo.find_available_agent(queue.id)
                if agent:
                    assigned_to = str(agent.id)
                    agent.current_load += 1

            ticket = await self.ticket_repo.create({
                **payload.model_dump(),
                "priority": priority,
                "assigned_to": assigned_to,
            })

            return api_response(
                data=ticket,
                message="Ticket created successfully",
                status_code=201
            )

        except Exception as e:
            handle_Service_exception(e, service="CREATE TICKET")

    # -------------------------
    # Update Ticket
    # -------------------------
    async def update_ticket(self, ticket_id: UUID, payload: TicketUpdate):
        try:
            ticket = await self.ticket_repo.update(
                ticket_id,
                payload.model_dump(exclude_unset=True),
            ) 

            return api_response(
                data=ticket,
                message="Ticket Updated Successfully",
                status_code=201
            )

        except Exception as e:
            handle_Service_exception(e, "UPDATE TICKET")

    # -------------------------
    # List Tickets
    # -------------------------
    async def list_tickets(self, params: TicketQueryParams):
        try:
            tickets = await self.ticket_repo.list_filtered(
                filters={
                    "intent": params.intent,
                    "priority": params.priority,
                    "language": params.language,
                    "assigned_to": params.assigned_to,
                },
                sort_by=params.sort_by,
                sort_order=params.sort_order,
            )

            return api_response(
                data=tickets,
                message="Ticket List Retrieved successfully",
                # total=number(res),
                status_code=201
            )

        except Exception as e:
            handle_Service_exception(e, "LIST TICKETS")

    # -------------------------
    # List Tickets
    # -------------------------
    async def get_ticket_by_id(self, tk_id: UUID) -> Ticket:
        try:
            ticket = await self.ticket_repo.get_by_id(ticket_id=tk_id)
            
            return api_response(
                data=tickets,
                message="Ticket List Retrieved successfully",
                status_code=201
            )

        except Exception as e:
            handle_Service_exception(e, "GET TICKET BY ID")

    async def get_ticket_by_ids(self, params: TicketQueryParams_agent) -> Ticket:
        try:

            tickets = await self.ticket_repo.get_by_ids(
                        ids={
                            "agent_id": params.agent_id,
                            "client_id": params.client_id,
                            "ticket_id": params.ticket_id,
                            "status": params.status
                        },
                        sort_by=params.sort_by,
                        sort_order=params.sort_order,
                    )
                    
            return api_response(
                data=tickets,
                message="Ticket List Retrieved Successfully",
                # total=number(res),
                status_code=201
            )

        except Exception as e:
            handle_Service_exception(e, "GET TICKETS BY IDS")


    # ===========================================================================================
    # QUEUE
    # ===========================================================================================
    # -------------------------
    # Auto assign by queue
    # -------------------------
    async def auto_assign(self, ticket):
        queue = await self.repo.get_queue(ticket.queue_id)
        if queue and queue.auto_assign:
            ticket.assigned_to = queue.auto_assign
            ticket.status = "assigned"

            return ServiceResponse(
                    data = tickets,
                    message="ticket Assigned to Queue Successfully",
                    status_code=201
                ) 

    # -------------------------
    # Assign least-loaded agent
    # -------------------------
    async def assign_agent(self, ticket) -> api_response:
        agents = await self.agent_repo.get_available_agents(ticket.queue_id)

        if agents:
            agent = agents[0]
            ticket.assigned_to = agent.id
            agent.current_load += 1
            ticket.status = "assigned"
            await self.db.commit()
            return agent
                     
            return api_response(
                message="Agent Assigned to Ticket Successfully",
                status_code=201
            )

        return None

    # -------------------------
    # Update ticket status + WS
    # -------------------------
    async def update_ticket_status(
        self,
        ticket_id: UUID,
        status: str,
        message: str | None = None,
        assigned_to: str | None = None,
    ):
        try:
            ticket = await self.repo.get_by_id(ticket_id)
            if not ticket:
                raise ValueError("Ticket not found")

            ticket.status = status
            ticket.last_message = message

            if assigned_to:
                ticket.assigned_to = assigned_to

            await self.db.commit()
            await self.db.refresh(ticket)

            if websocket_client:
                # 🔔 Push WebSocket update
                await websocket_client.send(
                    ticket.client_id,
                    format_ticket_update(ticket),
            )

            else:
                raise RuntimeError("No websocket client !")

        except Exception as e:
            handle_Service_exception(e, "TRANSFER TICKET")

    # ===========================================================================================
    # BACKGROUND SERVICES 
    # ===========================================================================================
    # -------------------------
    # Recover Abandoned Tickets (cron)
    # Background service
    # -------------------------
    async def recover_abandoned_tickets():
        try:
            threshold = datetime.utcnow()() - timedelta(minutes=5)

            tickets = await repo.find(
                status="assigned",
                last_activity_at__lt=threshold
            )

            for t in tickets:
                t.status = "open"
                t.assigned_to = None
                t.locked_at = None

                await redis.delete(f"ticket:lock:{t.id}")
                await repo.save(t)
              
                return api_response(
                    data=tickets,
                    message="Agent Assigned to Ticket Successfully",
                    status_code=201
                )
            

        except Exception as e:
            handle_Service_exception(e, "TRANSFER TICKET")
        

    # -------------------------
    # SLA escalation (cron)
    # Background service
    # -------------------------
    async def escalate_overdue_tickets(self):
        """
            SLA escalation (cron)
            Background service
        
            Example:
        
            🕒 SLA escalation background task:
                @app.on_event("startup")
                @repeat_every(seconds=60)
                async def run_sla_escalation():
                    async with async_session() as db:
                        service = TicketService(db)
                        await service.escalate_overdue_tickets()
        """
        try:
            now = datetime.utcnow()

            tickets = await self.repo.get_open_tickets()

            for ticket in tickets:
                queue = await self.repo.get_queue(ticket.queue_id)
                if not queue:
                    continue

                if (now - ticket.created_at).total_seconds() > queue.sla_minutes * 60:
                    ticket.priority = 1

            await self.db.commit()

            return api_response(
                data=tickets,
                message="ticket Status Escalated Successfully",
                status_code=201
                )

        except Exception as e:
            handle_Service_exception(e, "ESCALATE OVERDUE TICKETS")
