from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.auth import get_current_user
from pathlib import Path

router = APIRouter()
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user: str = Depends(get_current_user)):
    """Main dashboard page"""
    return templates.TemplateResponse(
        "dashboard.html", 
        {"request": request, "user": user}
    )

@router.get("/upload-form", response_class=HTMLResponse)
async def upload_form(request: Request):
    """Return just the upload form partial"""
    return templates.TemplateResponse(
        "partials/upload_form.html", 
        {"request": request}
    )