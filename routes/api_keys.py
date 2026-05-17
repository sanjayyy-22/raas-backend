from fastapi import APIRouter, Depends
from sqlmodel import Session
from pydantic import BaseModel
from datetime import datetime

from db.session import get_session
from core.dependencies import get_current_user_jwt
from models.user import User
from services.api_key_service import create_api_key, list_api_keys, revoke_api_key

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


class CreateAPIKeyRequest(BaseModel):
    name: str


class APIKeyResponse(BaseModel):
    id: str
    name: str
    key: str
    created_at: datetime


class APIKeyListItem(BaseModel):
    id: str
    name: str
    created_at: datetime


@router.post("", response_model=APIKeyResponse, status_code=201)
def create_key(
    req: CreateAPIKeyRequest,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    key = create_api_key(current_user.id, req.name, session)
    return key


@router.get("", response_model=list[APIKeyListItem])
def list_keys(
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    """Returns all active keys. The raw key value is only shown at creation time."""
    keys = list_api_keys(current_user.id, session)
    return keys


@router.delete("/{key_id}", status_code=204)
def revoke_key(
    key_id: str,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    revoke_api_key(key_id, current_user.id, session)
