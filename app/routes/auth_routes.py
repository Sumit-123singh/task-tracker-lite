from fastapi import APIRouter, Depends, Response, Request
from sqlalchemy.orm import Session

from app.controllers import auth_controller
from app.core.dependencies import get_current_user, get_token_from_request
from app.database import get_db
from app.schemas.token import Token
from app.schemas.user import UserRegister, UserLogin, UserOut

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

COOKIE_MAX_AGE = 60 * 60 * 2  # 2 hours, mirrors ACCESS_TOKEN_EXPIRE_MINUTES default


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """Public endpoint. Always creates a normal user.
    Admin accounts are provisioned via scripts/create_admin.py (see README)."""
    return auth_controller.register_user(db, data)


@router.post("/login", response_model=Token)
def login(data: UserLogin, response: Response, db: Session = Depends(get_db)):
    token = auth_controller.authenticate_user(db, data)
    # Set an httponly cookie so the basic HTML frontend can stay logged in too.
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=COOKIE_MAX_AGE,
    )
    return Token(access_token=token)


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db), _=Depends(get_current_user)):
    token = get_token_from_request(request)
    if token:
        auth_controller.revoke_token(db, token)
    response.delete_cookie("access_token")
    return {"detail": "Logged out successfully"}


@router.get("/me", response_model=UserOut)
def me(current_user=Depends(get_current_user)):
    return current_user
