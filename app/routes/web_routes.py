from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.dependencies import get_token_from_request
from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import User, UserRole

router = APIRouter(tags=["Web UI"])
templates = Jinja2Templates(directory="app/templates")


def _current_user_or_none(request: Request, db: Session):
    token = get_token_from_request(request)
    if not token:
        return None
    payload = decode_access_token(token)
    if not payload:
        return None
    return db.query(User).filter(User.email == payload.get("sub")).first()


@router.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    user = _current_user_or_none(request, db)
    if not user:
        return RedirectResponse(url="/login")
    if user.role == UserRole.ADMIN:
        return RedirectResponse(url="/admin")
    return RedirectResponse(url="/tasks")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.get("/tasks", response_class=HTMLResponse)
def tasks_page(request: Request, db: Session = Depends(get_db)):
    user = _current_user_or_none(request, db)
    if not user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("tasks.html", {"request": request, "user": user})


@router.get("/categories", response_class=HTMLResponse)
def categories_page(request: Request, db: Session = Depends(get_db)):
    user = _current_user_or_none(request, db)
    if not user:
        return RedirectResponse(url="/login")
    if user.role != UserRole.ADMIN:
        return RedirectResponse(url="/tasks")
    return templates.TemplateResponse("categories.html", {"request": request, "user": user})


@router.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    user = _current_user_or_none(request, db)
    if not user:
        return RedirectResponse(url="/login")
    if user.role != UserRole.ADMIN:
        return RedirectResponse(url="/tasks")
    return templates.TemplateResponse("admin_dashboard.html", {"request": request, "user": user})
