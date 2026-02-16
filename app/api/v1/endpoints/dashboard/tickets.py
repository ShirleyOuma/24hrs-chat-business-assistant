from fastapi import APIRouter, Depends, Query, status, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.sessions import get_db
from app.utils.helpers import api_response
from app.utils.helpers import api_response, paginate
from app.core.exception_handlers.main import handle_api_exception 

from app.domains.tickets.services import TicketService
from app.domains.tickets.schemas import TicketCreate, TicketUpdate, TicketAssign, TicketQueryParams, TicketQueryParams_agent, TicketIdRequest, UpdateTicketStatusRequest

router = APIRouter(prefix="/tickets", tags=["Tickets"])

@router.post("/new")
async def create_ticket(
    req: Request,
    payload: TicketCreate,
    db: AsyncSession = Depends(get_db),
):
    try:
        service = TicketService(db)

        res = await service.create_ticket(payload)

        return api_response(res)

    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.patch("/update")
async def update_ticket(
    req: Request,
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
        return handle_api_exception(e, endpoint=req.base_url)


@router.get("/list")
async def list_tickets(
    req: Request,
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

        return res

    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.get("/id")
async def get_tickets_by_id(
    req: Request,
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
        return handle_api_exception(e, endpoint=req.base_url)


@router.get("/ids")
async def get_tickets_by_ids(
    req: Request,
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
        return handle_api_exception(e, endpoint=req.base_url)


@router.post(
    "/auto-assign",
    summary="Auto assign ticket using queue rules",
    status_code=status.HTTP_200_OK,
)
async def auto_assign_ticket(
    req: Request,
    body: TicketIdRequest,
    db: AsyncSession = Depends(get_db),
):

    try:
        auth_header = req.headers.get("Authorization")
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
        
    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.post(
    "/assign",
    summary="Assign least-loaded available agent",
    status_code=status.HTTP_200_OK
)
async def assign_ticket(
    req: Request,
    params: TicketAssign = Depends(),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TicketService(db)

        ticket = await service.assign_ticket(params)

        return {
            "status": "success",
            "message": "Agent assigned",
            "data": ticket
        }
    
    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.post(
    "/transfer",
    summary="Assign least-loaded available agent",
    status_code=status.HTTP_200_OK
)
async def transfer_ticket(
    req: Request,
    params: TicketAssign = Depends(),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TicketService(db)

        res = await service.transfer_ticket(params)
        
        return res
        
    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.patch(
    "/update-status",
    summary="Update ticket status and notify user",
    status_code=status.HTTP_200_OK,
)
async def update_ticket_status(
    req: Request,
    body: UpdateTicketStatusRequest,
    db: AsyncSession = Depends(get_db),
):
    service = TicketService(db)

    try:
        res = await service.update_ticket_status(
            ticket_id=body.ticket_id,
            status=body.status,
            message=body.message,
            assigned_to=body.assigned_to,
        )

        return res
    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)


@router.post(
    "/escalate",
    summary="Escalate overdue tickets based on SLA",
    status_code=status.HTTP_200_OK,
)
async def escalate_tickets(
    req: Request,
    db: AsyncSession = Depends(get_db),
):
    try:

        res = TicketService(db)
        await service.escalate_overdue_tickets()

        return res
    
    except Exception as e:
        return handle_api_exception(e, endpoint=req.base_url)
