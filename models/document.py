import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Document(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    pack_id: str = Field(foreign_key="ragpack.id", index=True)
    filename: str
    content_type: str
    chunk_count: int = Field(default=0)
    status: str = Field(default="processing")  # processing | ready | failed
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
