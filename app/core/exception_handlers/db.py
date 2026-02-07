from sqlalchemy.exc import SQLAlchemyError
from app.core.exception_handlers.base import BaseChatbotException

class DatabaseExceptionHandler(BaseChatbotException):
    def __init__(self, error: Exception):
        self.original_error = error

        if isinstance(error, SQLAlchemyError):
            self.status_code = 500
            self.message = "Database operation failed"
        else:
            self.status_code = 500
            self.message = "Unknown database error"

        super().__init__(error)
