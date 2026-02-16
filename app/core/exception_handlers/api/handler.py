# app/core/exception_handlers.py

import traceback
import uuid
from fastapi import Request, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logger import get_logger
from app.core.responses import error_response
from app.domains.audit.service import AuditService

logger = get_logger("api.errors")


def register_exception_handlers(app: FastAPI, audit_service: AuditService):

    # -----------------------------
    # HTTP Exceptions (404, 403, etc.)
    # -----------------------------
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        trace_id = str(uuid.uuid4())

        logger.warning(
            f"[{trace_id}] HTTP {exc.status_code} - {exc.detail} | {request.url.path}"
        )

        await audit_service.log(
            action="http_exception",
            method=request.method,
            path=request.url.path,
            status_code=exc.status_code,
            metadata={
                "detail": exc.detail,
                "trace_id": trace_id,
            },
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(
                message=exc.detail,
                status_code=exc.status_code,
                error_type="HTTPException",
                path=request.url.path,
                trace_id=trace_id,
            ),
        )

    # -----------------------------
    # Validation Errors (422)
    # -----------------------------
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        trace_id = str(uuid.uuid4())

        logger.info(
            f"[{trace_id}] Validation error | {request.url.path} | {exc.errors()}"
        )

        await audit_service.log(
            action="validation_error",
            method=request.method,
            path=request.url.path,
            status_code=422,
            metadata={
                "errors": exc.errors(),
                "trace_id": trace_id,
            },
        )

        return JSONResponse(
            status_code=422,
            content=error_response(
                message="Validation failed",
                status_code=422,
                error_type="ValidationError",
                path=request.url.path,
                trace_id=trace_id,
                details=exc.errors(),
            ),
        )

    # -----------------------------
    # Database Errors
    # -----------------------------
    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        trace_id = str(uuid.uuid4())
        stack_trace = traceback.format_exc()

        logger.error(
            f"[{trace_id}] Database error at {request.url.path}\n{stack_trace}"
        )

        await audit_service.log(
            action="database_error",
            method=request.method,
            path=request.url.path,
            status_code=500,
            metadata={
                "error": str(exc),
                "trace_id": trace_id,
                "stack_trace": stack_trace,
            },
        )

        return JSONResponse(
            status_code=500,
            content=error_response(
                message="Database error occurred",
                status_code=500,
                error_type="DatabaseError",
                path=request.url.path,
                trace_id=trace_id,
            ),
        )

    # -----------------------------
    # Catch-All (500)
    # -----------------------------
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        trace_id = str(uuid.uuid4())
        stack_trace = traceback.format_exc()

        logger.critical(
            f"[{trace_id}] UNHANDLED ERROR at {request.url.path}\n{stack_trace}"
        )

        await audit_service.log(
            action="unhandled_exception",
            method=request.method,
            path=request.url.path,
            status_code=500,
            metadata={
                "error": str(exc),
                "trace_id": trace_id,
                "stack_trace": stack_trace,
            },
        )

        return JSONResponse(
            status_code=500,
            content=error_response(
                message="Internal server error",
                status_code=500,
                error_type="UnhandledException",
                path=request.url.path,
                trace_id=trace_id,
            ),
        )
