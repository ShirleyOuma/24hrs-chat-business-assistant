import os
from typing import Dict

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates

from app.core.auth.dependencies import get_current_user_from_cookie

router = APIRouter(prefix="/assistant", tags=["assistant"])

# Setup templates folder
templates = Jinja2Templates(directory="templates")
if os.getenv("ENV") == "dev":
    templates.env.auto_reload = True

@router.get("/ws-test")
def websocket_test(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ----------------------------------------------------------
# ASSISTANT ENDPOINTS :
#   + ASSISTANT:
#     -  assistant (assistant)

@router.get("/")
def chat_page(request: Request):
    return templates.TemplateResponse("assistant/index.html", {"request": request})


# ----------------------------------------------------------
# DASHBOARD ENDPOINTS :
#   + AUTH:
#       -  login (dash/login)
# 
#   + Dashboard:
#       -  index (dash)
#       -  Accounts (dash/Accounts)
#       -  tickets (dash/tickets/chat)
#       -  tickets (dash/users)
#       -  tickets (dash/analytics)
#       -  tickets (dash/health)
#       -  tickets (dash/settings)
#       -  tickets (dash/not-found)
# 
# ----------------------------------------------------------
@router.get("/admin-login")
def dash_login_page(request: Request):
    return templates.TemplateResponse("dashboard/login.html", {"request": request})

@router.get("/admin/dash")
def dash_page(
        request: Request, 
        #user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/index.html", {"request": request})

@router.get("/admin/dash/tickets")
def dash_tickets_page(request: Request):
    return templates.TemplateResponse("dashboard/tickets/chat.html", {"request": request})

@router.get("/admin/dash/profile")
def dash_user_profile_page(
        request: Request, 
        # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/users/profile.html", {"request": request})

@router.get("/admin/dash/profile/update")
def dash_user_profile_update_page(
        request: Request, 
        # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/users/profile_update.html", {"request": request})

@router.get("/admin/dash/analytics/tickets")
def dash_analytics_page(
    request: Request, 
    # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/analytics/tickets.html", {"request": request})

@router.get("/admin/dash/account") # admin
def dash_accounts_page(
        request: Request, 
        # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/account/index.html", {"request": request})

@router.get("/admin/dash/accounts/update") # admin
def dash_accounts_update_page(
    request: Request, 
    # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/account/update.html", {"request": request})

@router.get("/admin/dash/users/list")
def chat_page(
        request: Request, 
        # user=Depends(get_current_user_from_cookie)
    ):
    return templates.TemplateResponse("dashboard/users/list.html", {"request": request})

