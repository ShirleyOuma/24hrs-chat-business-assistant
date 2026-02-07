from app.core.exception_handlers.base import BaseChatbotException

class ServiceExceptionHandler(BaseChatbotException):
    def __init__(self, error: Exception):
        self.original_error = error

        if isinstance(error, (ValueError, KeyError, AttributeError)):
            self.status_code = 400
            self.message = "Service validation error"

        elif isinstance(error, PermissionError):
            self.status_code = 403
            self.message = "Service access denied"

        elif isinstance(error, NotImplementedError):
            self.status_code = 501
            self.message = "Service feature not implemented"

        else:
            self.status_code = 503
            self.message = "Service temporarily unavailable"

        super().__init__(error)
