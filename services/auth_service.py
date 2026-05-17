from fastapi import HTTPException, status
from sqlmodel import Session, select

from models.user import User
from core.security import hash_password, verify_password, create_access_token
from schemas.auth import RegisterRequest, LoginRequest


def register_user(req: RegisterRequest, session: Session) -> User:
    existing = session.exec(select(User).where(User.email == req.email)).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def login_user(req: LoginRequest, session: Session) -> str:
    user = session.exec(select(User).where(User.email == req.email)).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    return create_access_token(subject=user.id)
