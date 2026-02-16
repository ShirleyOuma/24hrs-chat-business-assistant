# app/domains/audit/service.py
import logging


from datetime import datetime
from typing import Optional, Dict

from .models import AuditLog
from .repository import AuditRepository


class AuditService:
    def __init__(self, repo: AuditRepository):
        self.repo = repo

    async def log(
        self,
        *,
        action: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        resource: Optional[str] = None,
        resource_id: Optional[str] = None,
        method: Optional[str] = None,
        path: Optional[str] = None,
        status_code: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        required_permission: Optional[str] = None,
        permission_granted: Optional[bool] = None,
        metadata: Optional[Dict] = None,
    ):
        log = AuditLog(
            action=action,
            user_id=user_id,
            session_id=session_id,
            resource=resource,
            resource_id=resource_id,
            method=method,
            path=path,
            status_code=status_code,
            ip_address=ip_address,
            user_agent=user_agent,
            required_permission=required_permission,
            permission_granted=permission_granted,
            metadata=metadata or {},
            created_at=datetime.utcnow(),
        )

        await self.repo.create(log)


class AppLogger:
    
    def _info(name: str) -> logging.Logger:
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "[%(levelname)s] | %(asctime)s %(levelname)s | %(name)s | %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    def _error(name: str) -> logging.Logger:
        logger = logging.getLogger(name)
        logger.setLevel(logging.ERROR)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "[%(levelname)s] | %(asctime)s %(levelname)s | %(name)s | %(message)s | %(funcName)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger
