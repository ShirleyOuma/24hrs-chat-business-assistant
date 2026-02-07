from fastapi import HTTPException
from app.core.exception_handlers.base import BaseChatbotException

class APIExceptionHandler(BaseChatbotException):
    def __init__(self, error: Exception):
        self.original_error = error

        if isinstance(error, HTTPException):
            self.status_code = error.status_code
            self.message = error.detail
        elif isinstance(error, PermissionError):
            self.status_code = 403
            self.message = "Permission denied"
        elif isinstance(error, ValueError):
            self.status_code = 400
            self.message = "Invalid request data"
        else:
            self.status_code = 500
            self.message = "API error occurred"

        super().__init__(error)
