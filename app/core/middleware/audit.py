# app/middleware/audit.py

import time
from fastapi import Request
from app.domains.logger.service import AuditService
from app.domains.logger.repository import AuditRepository
from app.db.sessions import get_async_db


async def audit_middleware(request: Request, call_next):
    """
    Register it:
    app.middleware("http")(audit_middleware)

    Args:
        request (Request): _description_
        call_next (_type_): _description_

    Returns:
        _type_: _description_
    """
    start_time = time.time()

    response = await call_next(request)

    try:
        user = getattr(request.state, "user", None)
        session = getattr(request.state, "session", None)

        async for db in get_async_db():
            audit_service = AuditService(AuditRepository(db))

            await audit_service.log(
                action="HTTP_REQUEST",
                user_id=user.get("id") if user else None,
                session_id=session.session_id if session else None,
                method=request.method,
                path=str(request.url.path),
                status_code=response.status_code,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                metadata={
                    "query_params": dict(request.query_params),
                    "duration_ms": int((time.time() - start_time) * 1000),
                },
            )
    except Exception:
        # NEVER break request flow due to audit failure
        pass

    return response
