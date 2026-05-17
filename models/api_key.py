import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class APIKey(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    key: str = Field(unique=True, index=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    name: str
    revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
