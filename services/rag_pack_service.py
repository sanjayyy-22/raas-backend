from datetime import datetime
from fastapi import HTTPException, status
from sqlmodel import Session, select

from models.rag_pack import RagPack
from schemas.rag_pack import RagPackCreate, RagPackUpdate


def create_pack(user_id: str, req: RagPackCreate, session: Session) -> RagPack:
    # Enforce unique name per user
    existing = session.exec(
        select(RagPack).where(RagPack.user_id == user_id, RagPack.name == req.name)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Pack '{req.name}' already exists",
        )
    pack = RagPack(
        user_id=user_id,
        **req.model_dump(),
    )
    session.add(pack)
    session.commit()
    session.refresh(pack)
    return pack


def list_packs(user_id: str, session: Session) -> list[RagPack]:
    return session.exec(select(RagPack).where(RagPack.user_id == user_id)).all()


def get_pack_by_name(user_id: str, pack_name: str, session: Session) -> RagPack:
    pack = session.exec(
        select(RagPack).where(RagPack.user_id == user_id, RagPack.name == pack_name)
    ).first()
    if not pack:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pack '{pack_name}' not found",
        )
    return pack


def get_pack_by_id(pack_id: str, user_id: str, session: Session) -> RagPack:
    pack = session.get(RagPack, pack_id)
    if not pack or pack.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pack not found")
    return pack


def update_pack(pack_id: str, user_id: str, req: RagPackUpdate, session: Session) -> RagPack:
    pack = get_pack_by_id(pack_id, user_id, session)
    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(pack, field, value)
    pack.updated_at = datetime.utcnow()
    session.add(pack)
    session.commit()
    session.refresh(pack)
    return pack


def delete_pack(pack_id: str, user_id: str, session: Session) -> None:
    pack = get_pack_by_id(pack_id, user_id, session)
    session.delete(pack)
    session.commit()
