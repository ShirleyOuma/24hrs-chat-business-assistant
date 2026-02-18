from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Dashboard-Public"])
templates = Jinja2Templates(directory="templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    return templates.TemplateResponse("dashboard/index.html", {"request": request})

@router.get("/dashboard/login", response_class=HTMLResponse)
async def dashboard_login(request: Request):
    return templates.TemplateResponse("dashboard/login.html", {"request": request})