import os
from typing import Dict

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from app.core.auth.dependencies import get_current_user_from_cookie

router = APIRouter(prefix="/assistant", tags=["assistant"])

templates = Jinja2Templates(directory="templates")
if os.getenv("ENV") == "dev":
    templates.env.auto_reload = True

# ─── Public routes (no auth needed) ───

@router.get("/ws-test")
def websocket_test(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@router.get("/")
def chat_page(request: Request):
    return templates.TemplateResponse("assistant/index.html", {"request": request})

@router.get("/admin-login")
def dash_login_page(request: Request):
    return templates.TemplateResponse("dashboard/login.html", {"request": request})

@router.get("/admin/logout")
def dash_logout(request: Request):
    """Clear cookie and redirect to login"""
    response = RedirectResponse(
        url="/chatbot/api/v1/assistant/admin-login",
        status_code=303
    )
    response.delete_cookie("access_token")
    return response

# ─── Protected routes (auth required) ───

@router.get("/admin/dash")
def dash_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/index.html", {"request": request})

@router.get("/admin/dash/tickets")
def dash_tickets_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/tickets/chat.html", {"request": request})

@router.get("/admin/dash/profile")
def dash_user_profile_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/users/profile.html", {"request": request})

@router.get("/admin/dash/profile/update")
def dash_user_profile_update_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/users/profile_update.html", {"request": request})

@router.get("/admin/dash/analytics/tickets")
def dash_analytics_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/analytics/tickets.html", {"request": request})

@router.get("/admin/dash/account")
def dash_accounts_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/account/index.html", {"request": request})

@router.get("/admin/dash/accounts/update")
def dash_accounts_update_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/account/update.html", {"request": request})

@router.get("/admin/dash/users/list")
def dash_users_list_page(
    request: Request,
    user=Depends(get_current_user_from_cookie)
):
    return templates.TemplateResponse("dashboard/users/list.html", {"request": request})