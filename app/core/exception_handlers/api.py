from fastapi import HTTPException
from typing import Optional
from datetime import date
from uuid import uuid4

from app.domains.logger.service import AuditService
from app.core.exception_handlers.base import BaseChatbotException
from app.core.logger import get_error_logger
from app.utils.helpers import api_response

class APIExceptionHandler(BaseChatbotException):
    def __init__(self, error: Exception, logger: Optional[get_error_logger]  = None):
        self.original_error = error
        self.error_logger = get_error_logger("api.errors")

        if isinstance(error, HTTPException):
            self.status_code = error.status_code
            self.message = error.detail
            
            trace_id = str(uuid4())

            self.error_logger.error(
                f"[{trace_id}] HTTPException {error.status_code} "
                f"detail={error.__traceback__()}",
                exc_info=True
            )

            return api_response(
                message="sorry Http Error",
                error="HTTPException",
                status_code=error.status_code,

            )


        elif isinstance(error, PermissionError):
            self.status_code = 403
            self.message = "Permission denied"
            
            trace_id = str(uuid4())

            self.error_logger.error(
                f"[{trace_id}] HTTPException {error.status_code} "
                f"detail={error.detail}",
                exc_info=True
            )

            return api_response(
                message="sorry unauthorized permission required",
                error="HTTPException",
                status_code=error.status_code,
            )
            
        elif isinstance(error, ValueError):
            self.status_code = 400
            self.message = "Invalid request data"
            
            trace_id = str(uuid4())

            self.error_logger.error(
                f"[{trace_id}] HTTPException {error.status_code} "
                f"detail={error.detail}",
                exc_info=True
            )

            return api_response(
                message="ValueError Error",
                error="Invalid request data",
                status_code=self.status_code,

            )
        else:
            self.status_code = 500
            self.message = "API error occurred"
            
            trace_id = str(uuid4())

            self.error_logger.error(
                f"[{trace_id}] Exception {500} "
                f"detail={error.__traceback__}",
                exc_info=True
            )

            return api_response(
                message="sorry system encountered Error",
                error="Exception",
                status_code = self.status_code,
            )

        super().__init__(error)
