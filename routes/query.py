from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from db.session import get_session
from core.dependencies import get_current_user_flexible
from models.user import User
from schemas.rag_pack import QueryRequest, QueryResponse
from services.rag_pack_service import get_pack_by_name
from rag.pipeline import run_query

router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=QueryResponse)
def query(
    req: QueryRequest,
    current_user: User = Depends(get_current_user_flexible),
    session: Session = Depends(get_session),
):
    """
    Execute a RAG query against a named pack.
    Accepts both JWT (dashboard) and API key (SDK) authentication.
    """
    pack = get_pack_by_name(current_user.id, req.pack, session)

    try:
        result = run_query(
            user_id=current_user.id,
            pack=pack,
            query=req.query,
            top_k=req.top_k,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM error: {str(e)}",
        )

    return result
