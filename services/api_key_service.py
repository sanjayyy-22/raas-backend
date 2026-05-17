from fastapi import HTTPException, status
from sqlmodel import Session, select

from models.api_key import APIKey
from core.security import generate_api_key


def create_api_key(user_id: str, name: str, session: Session) -> APIKey:
    key = APIKey(
        key=generate_api_key(),
        user_id=user_id,
        name=name,
    )
    session.add(key)
    session.commit()
    session.refresh(key)
    return key


def list_api_keys(user_id: str, session: Session) -> list[APIKey]:
    return session.exec(
        select(APIKey).where(APIKey.user_id == user_id, APIKey.revoked == False)
    ).all()


def revoke_api_key(key_id: str, user_id: str, session: Session) -> None:
    key = session.get(APIKey, key_id)
    if not key or key.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    key.revoked = True
    session.add(key)
    session.commit()
