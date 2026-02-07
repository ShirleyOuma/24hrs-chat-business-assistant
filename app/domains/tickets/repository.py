from uuid import UUID
from typing import Dict, List, Optional

from .models import Ticket, TicketQueue, Agent

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import update, select, asc, desc

class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: dict) -> Ticket:
        try:
            ticket = Ticket(**data)
            self.db.add(ticket)
            await self.db.commit()
            await self.db.refresh(ticket)
            return ticket
        except SQLAlchemyError as e:
            await self.db.rollback()
            raise RuntimeError(str(e))

    async def update(self, ticket_id: UUID, data: dict) -> Ticket:
        try:
            
            ticket = await self.get_by_id(ticket_id)
            if not ticket:
                return None

            for key, value in data.items():
                setattr(ticket, key, value)

            await self.db.commit()
            await self.db.refresh(ticket)
            return ticket

        except Exception as e:
            raise e

    async def update_agent(self, ticket_id: UUID, agent_id: UUID, status: str, priority: Optional[str] = None) -> Ticket:
        ticket = await self.get_by_id(ticket_id)
        if ticket is None:
            return None

        ticket.assigned_to = agent_id  #  Update ticket Agent

        if status:
            ticket.status = status  #  Update ticket Status

        if priority:
            ticket.priority = priority  # Update ticket Priority
        try:
            await self.db.commit()
            await self.db.refresh(ticket)

            return ticket
        except Exception:
            await self.db.rollback()
            raise

        return ticket

    async def list_filtered(
        self,
        filters: Dict,
        sort_by: str,
        sort_order: str,
    ) -> List[Ticket]:
        stmt = select(Ticket)

        try:
            # -------------------
            # Apply filters
            # -------------------
            if filters.get("intent"):
                stmt = stmt.where(Ticket.intent == filters["intent"])

            if filters.get("priority"):
                stmt = stmt.where(Ticket.priority == filters["priority"])

            if filters.get("language"):
                stmt = stmt.where(Ticket.language == filters["language"])

            if filters.get("assigned_to"):
                stmt = stmt.where(Ticket.assigned_to == filters["assigned_to"])

            # -------------------
            # Sorting
            # -------------------
            sort_column = getattr(Ticket, sort_by, Ticket.created_at)

            stmt = stmt.order_by(
                asc(sort_column) if sort_order == "asc" else desc(sort_column)
            )

            result = await self.db.execute(stmt)
            return result.scalars().all()

        except Exception as e:
            raise e

    async def get_by_id(self, ticket_id: UUID) -> Ticket:
        try:

            result = await self.db.execute(
                select(Ticket).where(Ticket.id == ticket_id)
            )
            return result.scalar_one_or_none()

        except Exception as e:
            raise e

    async def get_by_agent_id(self, agent_id: UUID) -> Ticket:
        try:

            result = await self.db.execute(
                select(Ticket).where(Ticket.assigned_to == agent_id)
            )
            return result.scalar_one_or_none()

        except Exception as e:
            raise e

    async def get_by_ids(
        self,
        ids: Dict,
        sort_by: str = "created_at",
        sort_order: str = "asc",
    ) -> List[Ticket]:
        """
        Get tickets filtered by client, agent, or ticket ID.

        Args:
            ids (Dict): {
                "client_id": str | None,
                "agent_id": str | None,
                "ticket_id": str | 
                "status": str | None
            }
            sort_by (str): status | updated_at | created_at
            sort_order (str): asc | desc
        """

        try:
            stmt = select(Ticket)

            # -------------------
            # Apply filters
            # -------------------
            if ids.get("client_id"):
                stmt = stmt.where(Ticket.client_id == ids["client_id"])

            if ids.get("agent_id"):
                stmt = stmt.where(Ticket.assigned_to == ids["agent_id"])

            if ids.get("ticket_id"):
                stmt = stmt.where(Ticket.id == ids["ticket_id"])

            if ids.get("status"):
                stmt = stmt.where(Ticket.status == ids["status"])


            # -------------------
            # Sorting (safe)
            # -------------------
            allowed_sort_fields = {
                "status": Ticket.status,
                "updated_at": Ticket.updated_at,
                "created_at": Ticket.created_at,
                "priority": Ticket.priority,
            }

            sort_column = allowed_sort_fields.get(sort_by, Ticket.created_at)

            stmt = stmt.order_by(
                asc(sort_column) if sort_order.lower() == "asc" else desc(sort_column)
            )

            # -------------------
            # Execute
            # -------------------
            result = await self.db.execute(stmt)
            return result.scalars().all()

        except Exception as e:
            raise e

    async def get_queue(self, queue_id):
        try:

            result = await self.db.execute(
                select(TicketQueue).where(TicketQueue.id == queue_id)
            )
            return result.scalar_one_or_none()

        except Exception as e:
            raise e

    async def get_open_tickets(self) -> List[Ticket]:
        try:

            result = await self.db.execute(
                select(Ticket).where(Ticket.status == "open")
            )
            return result.scalars().all()

        except Exception as e:
            raise e

    async def get_available_agents(self, queue_id) -> List[Ticket]:
        try:
            result = await self.db.execute(
                select(Agent)
                .where(
                    Agent.online == True,
                    Agent.current_load < Agent.max_capacity,
                    Agent.queues.contains([queue_id]),
                )
                .order_by(Agent.current_load.asc())
            )
            return result.scalars().all()

        except Exception as e:
            raise e

    async def get_next_ticket_for_agent(self) -> Ticket:
        try:

            result = await self.db.execute(
                select(Ticket)
                .where(Ticket.status.in_(["created", "queued"]))
                .order_by(Ticket.priority.desc(), Ticket.created_at.asc())
            )
            return result.scalar_one_or_none()

        except Exception as e:
            raise e


class QueueRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_queue_for_intent(self, intent: str):
        try:
            stmt = select(TicketQueue)
            result = await self.db.execute(stmt)
            queues = result.scalars().all()

            for q in queues:
                if intent in (q.intents or []):
                    return q
            return None

        except Exception as e:
            raise e


class AgentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_available_agents(self, queue_id: str) -> List[Agent]:
        try:
            stmt = select(Agent).where(
                Agent.online.is_(True),
                Agent.current_load < Agent.max_capacity,
            )
            result = await self.db.execute(stmt)
            agents = result.scalars().all()

            for agent in agents:
                if queue_id in (agent.queues or []):
                    return agent
            return None

        except Exception as e:
            raise e
