# app/core/exceptions/api.py
from app.core.exceptions.base import ChatBotBaseException

class APIException(ChatBotBaseException):
    """ General API Exception """
    def __init__(self, message="API Error", code=400):
        super().__init__(message=message, code=code)

class AuthException(APIException):
    def __init__(self, message="Authentication Failed"):
        super().__init__(message=message, code=401)

class RestrictedAccessException(APIException):
    def __init__(self, message="Access Restricted"):
        super().__init__(message=message, code=403)

class ValidationException(APIException):
    """ Request validation or schema errors """
    def __init__(self, message="Validation Error"):
        super().__init__(message=message, code=422)

class WebSocketException(APIException):
    """ Websocket-specific errors """
    def __init__(self, message="WebSocket Error"):
        super().__init__(message=message, code=400)
