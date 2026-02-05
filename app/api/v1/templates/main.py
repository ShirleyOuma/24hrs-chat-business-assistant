import traceback

from pydantic import BaseModel
from typing import Dict, Optional

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates

from app.core.auth.dependencies import get_current_user_from_cookie

router = APIRouter()

# Setup templates folder
templates = Jinja2Templates(directory="templates")

@router.get("/ws-test")
def websocket_test(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/assistant")
def chat_page(request: Request):
    return templates.TemplateResponse("test_client_chat.html", {"request": request})

@router.get("/login")
def chat_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/dashboard")
def chat_page(request: Request, user=Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@router.get("/dashboard/chat")
def chat_page(request: Request):
    return templates.TemplateResponse("dashboard_chat.html", {"request": request})

@router.get("/dashboard/users")
def chat_page(request: Request, user=Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("test_admin_chat.html", {"request": request})

@router.get("/dashboard/analytics")
def chat_page(request: Request, user=Depends(get_current_user_from_cookie)):
    return templates.TemplateResponse("test_admin_chat.html", {"request": request})