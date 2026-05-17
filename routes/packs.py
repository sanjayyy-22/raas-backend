from fastapi import APIRouter, Depends
from sqlmodel import Session

from db.session import get_session
from core.dependencies import get_current_user_jwt
from models.user import User
from schemas.rag_pack import RagPackCreate, RagPackUpdate, RagPackResponse
from services.rag_pack_service import (
    create_pack,
    list_packs,
    get_pack_by_id,
    update_pack,
    delete_pack,
)

router = APIRouter(prefix="/packs", tags=["rag-packs"])


@router.post("", response_model=RagPackResponse, status_code=201)
def create(
    req: RagPackCreate,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    return create_pack(current_user.id, req, session)


@router.get("", response_model=list[RagPackResponse])
def list_all(
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    return list_packs(current_user.id, session)


@router.get("/{pack_id}", response_model=RagPackResponse)
def get_one(
    pack_id: str,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    return get_pack_by_id(pack_id, current_user.id, session)


@router.patch("/{pack_id}", response_model=RagPackResponse)
def update(
    pack_id: str,
    req: RagPackUpdate,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    return update_pack(pack_id, current_user.id, req, session)


@router.delete("/{pack_id}", status_code=204)
def delete(
    pack_id: str,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    delete_pack(pack_id, current_user.id, session)
