# app/core/exceptions/handler.py
from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.core.exceptions.base import ChatBotBaseException, ChatBotFallbackException
from app.core.exceptions.db import DatabaseException
from app.core.exceptions.api import APIException
from app.core.exceptions.service import ServiceException

import traceback
import logging

logger = logging.getLogger("chatbot_exceptions")
logging.basicConfig(level=logging.INFO)

class ChatBotExceptionHandler:
    """
    Centralized exception handler for the chatbot
    """

    @staticmethod
    async def handle_exception(request: Request, exc: Exception):
        """
        Catch all exceptions and delegate to specific handlers
        """
        # -------------------------------
        # 1️⃣ If it's our base exception or child
        # -------------------------------
        if isinstance(exc, ChatBotBaseException):
            logger.error(f"[{exc.__class__.__name__}] {exc.message}")
            logger.debug(f"Traceback: {exc.trace}")
            return JSONResponse(
                status_code=exc.code,
                content=exc.to_json()
            )

        # -------------------------------
        # 2️⃣ SQLAlchemy / DB Errors
        # -------------------------------
        if isinstance(exc, SQLAlchemyError):
            logger.error(f"[SQLAlchemyError] {str(exc)}")
            logger.debug(traceback.format_exc())
            return JSONResponse(
                status_code=500,
                content={
                    "status": "error",
                    "message": "Database Error",
                    "code": 500
                }
            )

        # -------------------------------
        # 3️⃣ Service Layer Errors (KeyError, ValueError, etc)
        # -------------------------------
        if isinstance(exc, (KeyError, AttributeError, MemoryError,
                            NameError, NotImplementedError,
                            SyntaxError, TypeError, ValueError, ZeroDivisionError)):
            logger.error(f"[ServiceError] {str(exc)}")
            logger.debug(traceback.format_exc())
            return JSONResponse(
                status_code=500,
                content={
                    "status": "error",
                    "message": "Service Not Available",
                    "code": 500
                }
            )

        # -------------------------------
        # 4️⃣ Fallback for all other errors
        # -------------------------------
        fallback = ChatBotFallbackException(exc)
        logger.error(f"[Fallback] {str(exc)}")
        logger.debug(fallback.trace)
        return JSONResponse(
            status_code=500,
            content=fallback.to_json()
        )
