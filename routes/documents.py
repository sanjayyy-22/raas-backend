import io
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends, File, UploadFile
from pydantic import BaseModel
from sqlmodel import Session, select

from models.document import Document
from models.rag_pack import RagPack
from rag.embeddings.factory import get_embedder
from rag.retrievers.vector_store import store_chunks, delete_document_chunks

from db.session import get_session
from core.dependencies import get_current_user_jwt, get_current_user_flexible
from models.user import User
from models.document import Document
from services.document_service import ingest_document, delete_document
from services.rag_pack_service import get_pack_by_name, get_pack_by_id

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_TYPES = {
    "text/plain", "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/markdown",
}

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB


class DocumentResponse(BaseModel):
    id: str
    filename: str
    content_type: str
    chunk_count: int
    status: str
    error: Optional[str]
    pack_id: str
    created_at: datetime


@router.post("", response_model=DocumentResponse, status_code=201)
@router.post("", response_model=DocumentResponse, status_code=201)
async def upload_document(
    pack: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user_flexible),
    session: Session = Depends(get_session),
):
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large (max 20MB)",
        )

    rag_pack = get_pack_by_name(current_user.id, pack, session)

    # Pass content directly instead of rewinding
    doc = await ingest_document(current_user.id, rag_pack, file.filename, content, file.content_type or "", session)
    return doc

@router.get("", response_model=list[DocumentResponse])
def list_documents(
    pack_id: Optional[str] = None,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    stmt = select(Document).where(Document.user_id == current_user.id)
    if pack_id:
        stmt = stmt.where(Document.pack_id == pack_id)
    return session.exec(stmt).all()


@router.delete("/{doc_id}", status_code=204)
def remove_document(
    doc_id: str,
    current_user: User = Depends(get_current_user_jwt),
    session: Session = Depends(get_session),
):
    delete_document(doc_id, current_user.id, session)
