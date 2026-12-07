from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from rag_project.app.database import get_db
from rag_project.app.schemas import ChatRequest, ChatResponse
from rag_project.app.services import chat_with_document

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def create_chat(
    request: ChatRequest,
    db: Session = Depends(get_db)  # noqa: B008
):
    try:
        chat = chat_with_document(
            document_id=request.document_id,
            question=request.question,
            db=db
        )

        return ChatResponse(
            chat_id=chat.id,
            document_id=chat.document_id,
            question=chat.question,
            answer=chat.answer,
            status_retrieve=chat.status_retrieve,
            status_generate_answer=chat.status_generate_answer
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))