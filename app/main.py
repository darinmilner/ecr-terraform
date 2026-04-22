# app/main.py
from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path

from app.config import config
from app.database import init_database, close_database
from app.routes import auth, resumes, dashboard
from app.auth import get_current_active_user

# Setup templates
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    print(f"Starting application in {config.ENVIRONMENT} mode")
    await init_database(app)
    yield
    # Shutdown
    await close_database(app)

# Create FastAPI app
app = FastAPI(
    title="Resume Matcher API",
    description="AI-powered resume matching for employers",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(auth.router)
app.include_router(dashboard.router)
# app.include_router(resumes.router)

# ============ HTMX Routes ============
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Redirect to login or dashboard"""
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Dashboard page (protected)"""
    # Check authentication via dependency
    try:
        user = await get_current_active_user(request, None)
        return templates.TemplateResponse(
            "dashboard.html",
            {"request": request, "user": user}
        )
    except:
        return RedirectResponse(url="/auth/login", status_code=303)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "environment": config.ENVIRONMENT}