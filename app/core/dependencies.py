from typing import Optional

from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import User, UserRole, RevokedToken

CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_token_from_request(request: Request) -> Optional[str]:
    """Accept the token either as 'Authorization: Bearer <token>' (API clients)
    or as an httponly 'access_token' cookie (the basic HTML frontend)."""
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        return auth_header.split(" ", 1)[1]
    return request.cookies.get("access_token")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = get_token_from_request(request)
    if not token:
        raise CREDENTIALS_EXCEPTION

    if db.query(RevokedToken).filter(RevokedToken.token == token).first():
        raise CREDENTIALS_EXCEPTION

    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise CREDENTIALS_EXCEPTION

    user = db.query(User).filter(User.email == payload["sub"]).first()
    if not user:
        raise CREDENTIALS_EXCEPTION
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user
