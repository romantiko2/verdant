import secrets

from fastapi import HTTPException, status
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.security import hash_password
from ..models import User


def verify_token(token: str) -> dict:
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured",
        )
    try:
        claims = id_token.verify_oauth2_token(token, Request(), settings.google_client_id)
    except (ValueError, GoogleAuthError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Google token")

    if not claims.get("email_verified"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Google email is not verified")

    email = str(claims.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Google account has no email")

    return claims


def get_or_create_user(db: Session, claims: dict) -> User:
    email = str(claims["email"]).strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user

    name = str(claims.get("name") or email.split("@")[0]).strip()[:120] or email.split("@")[0]
    user = User(
        email=email,
        full_name=name,
        password_hash=hash_password(secrets.token_urlsafe(32)),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
