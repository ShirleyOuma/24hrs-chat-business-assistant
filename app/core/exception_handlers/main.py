import logging

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.utils.helpers import api_response
from app.core.exception_handlers.api import APIExceptionHandler
from app.core.exception_handlers.services import ServiceExceptionHandler
from app.core.exception_handlers.db import DatabaseExceptionHandler

logger = logging.getLogger("chatbot_exceptions")
logging.basicConfig(level=logging.INFO)

def handle_api_exception(e: Exception, endpoint:str):
    # if isinstance(e, SQLAlchemyError):
    #     handler = DatabaseExceptionHandler(e)
    # elif isinstance(e, HTTPException):
    #     handler = APIExceptionHandler(e)
    # else:
    #     handler = ServiceExceptionHandler(e)

    # handler.log()

    return api_response(
        error=str(e),
        message=handler.message,
        status_code=handler.status_code
    )

def handle_exception(e: Exception, target:str):
    # if isinstance(e, SQLAlchemyError):
    #     handler = DatabaseExceptionHandler(e)
    # elif isinstance(e, HTTPException):
    #     handler = APIExceptionHandler(e)
    # else:
    #     handler = ServiceExceptionHandler(e)

    # handler.log()

    return api_response(
        error=str(e),
        message=handler.message,
        status_code=handler.status_code
    )

def handle_Service_exception(e: Exception, service:str):
    if isinstance(e, SQLAlchemyError):
    #     handler = DatabaseExceptionHandler(e)
    #     handler.log()
    # elif isinstance(e, HTTPException):
    #     handler = APIExceptionHandler(e)
    #     handler.log()
    # elif isinstance(e, RuntimeError):
    #     handler = APIExceptionHandler(e)
    #     handler.log()

        # return Exception("System Repo Experiencing Difficulties ")

        return api_response(
            error=str(e),
            message=handler.message,
            status_code=handler.status_code
        )

    else:
        handler = ServiceExceptionHandler(e)

        handler.log()

    # return Exception("System Repo Experiencing Difficulties ")

    return api_response(
        error=str(e),
        message=handler.message,
        status_code=handler.status_code
    )

def handle_repo_exception(e: Exception, repo: str):
    if isinstance(e, SQLAlchemyError):
        handler = DatabaseExceptionHandler(e)
    elif isinstance(e, HTTPException):
        handler = APIExceptionHandler(e)
    else:
        handler = ServiceExceptionHandler(e)

    handler.log()

    # return Exception("System Repo Experiencing Difficulties ")

    return api_response(
        error=str(e),
        message=handler.message,
        status_code=handler.status_code
    )

def handle_db_exception(e: Exception):
    if isinstance(e, SQLAlchemyError):
        handler = DatabaseExceptionHandler(e)
    elif isinstance(e, HTTPException):
        handler = APIExceptionHandler(e)
    else:
        handler = ServiceExceptionHandler(e)

    handler.log()

    raise handler
