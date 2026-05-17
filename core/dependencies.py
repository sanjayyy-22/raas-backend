from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from core.security import decode_token
from db.session import get_session
from models.user import User
from models.api_key import APIKey

bearer_scheme = HTTPBearer()


def get_current_user_jwt(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    token = credentials.credentials
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired JWT token",
        )
    user = session.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def get_current_user_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    """Validates an API key and returns the associated user."""
    raw_key = credentials.credentials
    statement = select(APIKey).where(APIKey.key == raw_key, APIKey.revoked == False)
    api_key = session.exec(statement).first()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked API key",
        )
    user = session.get(User, api_key.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def get_current_user_flexible(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    """Accepts either JWT or API key."""
    token = credentials.credentials

    # Try JWT first
    user_id = decode_token(token)
    if user_id:
        user = session.get(User, user_id)
        if user and user.is_active:
            return user

    # Try API key
    statement = select(APIKey).where(APIKey.key == token, APIKey.revoked == False)
    api_key = session.exec(statement).first()
    if api_key:
        user = session.get(User, api_key.user_id)
        if user and user.is_active:
            return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
    )
