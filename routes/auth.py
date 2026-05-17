from fastapi import APIRouter, Depends
from sqlmodel import Session

from db.session import get_session
from schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from services.auth_service import register_user, login_user
from core.dependencies import get_current_user_jwt
from models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(req: RegisterRequest, session: Session = Depends(get_session)):
    user = register_user(req, session)
    return user


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, session: Session = Depends(get_session)):
    token = login_user(req, session)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user_jwt)):
    return current_user
