# app/routes/auth.py
from fastapi import APIRouter, Request, HTTPException, status, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.auth import (
    create_access_token, create_refresh_token, verify_password,
    refresh_access_token, UserDB, get_current_active_user
)
from app.models import (
    UserCreate, UserLogin, TokenResponse, UserResponse, RefreshTokenRequest
)
from pathlib import Path

router = APIRouter(prefix="/auth", tags=["auth"])

# Setup templates
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# ============ HTML Pages (for HTMX) ============
@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Serve the login page"""
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/login-form", response_class=HTMLResponse)
async def login_form(request: Request):
    """Serve just the login form partial (for HTMX)"""
    return templates.TemplateResponse("partials/login_form.html", {"request": request})

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Serve the registration page"""
    return templates.TemplateResponse("register.html", {"request": request})

# ============ API Endpoints ============
@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate, request: Request):
    """Register a new user"""
    db = request.app.state.db
    user_db = UserDB(db)
    
    # Check if user exists
    existing = await user_db.get_user_by_email(user_data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    user = await user_db.create_user(user_data.dict())
    
    # Create tokens
    access_token = create_access_token(data={"sub": user["email"]})
    refresh_token = create_refresh_token(data={"sub": user["email"]})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=30
    )

@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin, request: Request):
    """Login and receive JWT tokens"""
    db = request.app.state.db
    user_db = UserDB(db)
    
    # Get user
    user = await user_db.get_user_by_email(login_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    if not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if active
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account disabled"
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": user["email"]})
    refresh_token = create_refresh_token(data={"sub": user["email"]})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=30
    )

@router.post("/refresh")
async def refresh_token(refresh_data: RefreshTokenRequest):
    """Refresh access token"""
    new_access_token = refresh_access_token(refresh_data.refresh_token)
    if not new_access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    return {"access_token": new_access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_active_user)):
    """Get current user information"""
    return UserResponse(
        email=current_user["email"],
        full_name=current_user["full_name"],
        is_active=current_user.get("is_active", True),
        is_admin=current_user.get("is_admin", False),
        created_at=current_user["created_at"]
    )

@router.post("/logout")
async def logout():
    """Logout - client should discard tokens"""
    return {"message": "Successfully logged out"}

# ============ HTMX Form Handlers ============
@router.post("/htmx/login")
async def htmx_login(email: str, password: str, request: Request):
    """Handle login form submission via HTMX"""
    db = request.app.state.db
    user_db = UserDB(db)
    
    user = await user_db.get_user_by_email(email)
    
    if not user or not verify_password(password, user["hashed_password"]):
        return templates.TemplateResponse(
            "partials/login_error.html",
            {"request": request, "error_message": "Invalid email or password"}
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": user["email"]})
    
    # Redirect with cookie
    response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=1800,
        samesite="lax"
    )
    return response