import io
from fastapi import HTTPException, UploadFile, status
from sqlmodel import Session

from models.document import Document
from models.rag_pack import RagPack
from rag.embeddings.factory import get_embedder
from rag.retrievers.vector_store import store_chunks, delete_document_chunks


def extract_text(filename: str, content: bytes, content_type: str) -> str:
    fname = filename.lower()

    if fname.endswith(".txt") or "text/plain" in content_type:
        return content.decode("utf-8", errors="replace")

    elif fname.endswith(".pdf") or "pdf" in content_type:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    elif fname.endswith(".docx") or "wordprocessingml" in content_type:
        from docx import Document as DocxDocument
        doc = DocxDocument(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)

    elif fname.endswith(".md"):
        return content.decode("utf-8", errors="replace")

    else:
        return content.decode("utf-8", errors="replace")


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


async def ingest_document(
    user_id: str,
    pack: RagPack,
    filename: str,
    content: bytes,
    content_type: str,
    session: Session,
) -> Document:
    doc = Document(
        user_id=user_id,
        pack_id=pack.id,
        filename=filename,
        content_type=content_type or "application/octet-stream",
        status="processing",
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)

    try:
        text = extract_text(filename, content, content_type)
        if not text.strip():
            raise ValueError("No text could be extracted from the document")

        chunks = chunk_text(text)
        if not chunks:
            raise ValueError("No chunks produced")

        embedder = get_embedder(pack)
        embeddings = embedder.embed(chunks)

        store_chunks(
            user_id=user_id,
            pack_id=pack.id,
            doc_id=doc.id,
            chunks=chunks,
            embeddings=embeddings,
            source=filename,
        )

        doc.chunk_count = len(chunks)
        doc.status = "ready"

    except Exception as e:
        doc.status = "failed"
        doc.error = str(e)

    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc

def delete_document(doc_id: str, user_id: str, session: Session) -> None:
    doc = session.get(Document, doc_id)
    if not doc or doc.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    delete_document_chunks(user_id, doc.pack_id, doc.id)
    session.delete(doc)
    session.commit()
