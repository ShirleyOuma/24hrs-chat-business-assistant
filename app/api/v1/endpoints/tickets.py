import traceback
from fastapi import APIRouter, Depends, Query, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.domains.tickets.schemas import TicketCreate, TicketUpdate, TicketAssign, TicketQueryParams, TicketQueryParams_agent, TicketIdRequest, UpdateTicketStatusRequest
from app.domains.tickets.services import TicketService
from app.db.sessions import get_db

from app.utils.helpers import api_response

router = APIRouter(prefix="/tickets", tags=["Tickets"])

@router.post("/new")
async def create_ticket(
    payload: TicketCreate,
    db: AsyncSession = Depends(get_db),
):
    try:
        service = TicketService(db)

        res = await service.create_ticket(payload)

        return api_response(
            data=res,
            message="ticket created successfully",
            status_code=201
            )

    except Exception as e:

        return api_response(
            error=e.with_traceback,
            message="ticket created successfully",
            status_code=201
            )




@router.patch("/update")
async def update_ticket(
    ticket_id: UUID,
    payload: TicketUpdate,
    db: AsyncSession = Depends(get_db),
):
    try:
        service = TicketService(db)
        res = await service.update_ticket(ticket_id=ticket_id, payload=payload)

        return api_response(
            data=res,
            message="ticket updated successfully",
            status_code=201
            )

    except Exception as e:

        return api_response(
            error=e.message,
            message="ticket created successfully",
            status_code=201
            )




# """
# Filter by intent + priority
# GET /tickets?intent=billing&priority=high

# Sort by confidence (ascending)
# GET /tickets?sort_by=confidence&sort_order=asc

# Assigned tickets, newest first
# GET /tickets?assigned_to=agent_12&sort_by=created_at&sort_order=desc
@router.get("/list")
async def list_tickets(
    request: Request,
    intent: str | None = Query(None),
    priority: str | None = Query(None),
    language: str | None = Query(None),
    assigned_to: str | None = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),

    db: AsyncSession = Depends(get_db)
):
    try:

        service = TicketService(db)

        params = TicketQueryParams(
            intent=intent,
            priority=priority,
            language=language,
            assigned_to=assigned_to,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        res =  await service.list_tickets(params)

        return api_response(
            data=res,
            message="Ticket List Retrieved successfully",
            # total=number(res),
            status_code=201
            )

    except Exception as e:

        return api_response(
                error="error",
                message=f"Error: {e}",
                status_code=404
            )


@router.get("/id")
async def get_tickets_by_id(
    request: Request,
    intent: str | None = Query(None),
    priority: str | None = Query(None),
    language: str | None = Query(None),
    assigned_to: str | None = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),

    db: AsyncSession = Depends(get_db)
):
    try:

        service = TicketService(db)

        params = TicketQueryParams(
            intent=intent,
            priority=priority,
            language=language,
            assigned_to=assigned_to,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        res =  await service.list_tickets(params)

        return api_response(
            data=res,
            message="Ticket List Retrieved successfully",
            # total=number(res),
            status_code=201
            )

    except Exception as e:

        return api_response(
                error="error",
                message=f"Error: {e}",
                status_code=404
            )



@router.get("/ids")
async def get_tickets_by_ids(
    params: TicketQueryParams_agent = Depends(),
    db: AsyncSession = Depends(get_db)
):
    try:

        service = TicketService(db)

        res =  await service.get_ticket_by_ids(params=params)

        return api_response(
            data=res,
            message="Ticket List Retrieved successfully",
            # total=number(res),
            status_code=201
            )

    except Exception as e:
        traceback.print_exc()

        return api_response(
                error="error",
                message=f"Error: {e}",
                status_code=404
            )



@router.post(
    "/auto-assign",
    summary="Auto assign ticket using queue rules",
    status_code=status.HTTP_200_OK,
)
async def auto_assign_ticket(
    request: Request,
    body: TicketIdRequest,
    db: AsyncSession = Depends(get_db),
):
    auth_header = request.headers.get("Authorization")
    print(f"[AUTH HEADER] {auth_header}")

    service = TicketService(db)

    ticket = await service.get_ticket_by_id(body.ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")

    await service.auto_assign(ticket)
    await db.commit()
    await db.refresh(ticket)

    return {
        "status": "success",
        "message": "Ticket auto-assigned",
        "data": ticket,
    }


@router.post(
    "/assign-agent",
    summary="Assign least-loaded available agent",
    status_code=status.HTTP_200_OK
)
async def assign_agent(
    params: TicketAssign = Depends(),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TicketService(db)

        agent = await service.assign_ticket(params)
        
        if not agent:
            return {
                "status": "warning",
                "message": "No available agent",
                "data": None,
            }

        return {
            "status": "success",
            "message": "Agent assigned",
            "data": {
                "ticket_id": ticket.id,
                "agent_id": agent.id,
            },
        }
    
    except ValueError as e:
        print(f"{e}")
        raise HTTPException(404, str(e))

@router.post(
    "/transfer_ticket",
    summary="Assign least-loaded available agent",
    status_code=status.HTTP_200_OK
)
async def assign_agent(
    params: TicketAssign = Depends(),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TicketService(db)

        agent = await service.transfer_ticket(params)
        
        if not agent:
            return {
                "status": "warning",
                "message": "No available agent",
                "data": None,
            }

        return {
            "status": "success",
            "message": "Agent assigned",
            "data": {
                "ticket_id": ticket.id,
                "agent_id": agent.id,
            },
        }
    
    except ValueError as e:
        print(f"{e}")
        raise HTTPException(404, str(e))

@router.patch(
    "/update-status",
    summary="Update ticket status and notify user",
    status_code=status.HTTP_200_OK,
)
async def update_ticket_status(
    body: UpdateTicketStatusRequest,
    db: AsyncSession = Depends(get_db),
):
    service = TicketService(db)

    try:
        ticket = await service.update_ticket_status(
            ticket_id=body.ticket_id,
            status=body.status,
            message=body.message,
            assigned_to=body.assigned_to,
        )

        return {
            "status": "success",
            "message": "Ticket updated",
            "data": ticket,
        }
    except ValueError as e:
        raise HTTPException(404, str(e))

@router.post(
    "/escalate",
    summary="Escalate overdue tickets based on SLA",
    status_code=status.HTTP_200_OK,
)
async def escalate_tickets(
    db: AsyncSession = Depends(get_db),
):
    try:

        service = TicketService(db)
        await service.escalate_overdue_tickets()

        return {
            "status": "success",
            "message": "Overdue tickets escalated",
        }
        # return api_response(
        #     data=data,
        #     message="User status updated successfully"
        # )
    
    except ValueError as e:
        raise HTTPException(404, str(e))
