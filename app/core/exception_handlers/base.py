import logging

logger = logging.getLogger("chatbot")

class BaseChatbotException(Exception):
    status_code = 500
    message = "Internal server error"

    def __init__(self, error: Exception | None = None):
        self.original_error = error
        super().__init__(str(error) if error else self.message)

    def log(self):
        logger.error(
            self.message,
            exc_info=self.original_error or True
        )

    def response(self):
        return {
            "status": "error",
            "message": self.message,
            "data": None
        }
