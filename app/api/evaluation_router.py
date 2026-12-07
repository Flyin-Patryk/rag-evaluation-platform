from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from rag_project.app.database import get_db
from rag_project.app.schemas import EvaluationResponse
from rag_project.app.services import evaluate_answer

router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"]
)


@router.post("/{chat_id}", response_model=EvaluationResponse)
async def create_evaluation_endpoint(
    chat_id: int,
    db: Session = Depends(get_db)  # noqa: B008
):
    try:
        evaluation = await evaluate_answer(
            chat_id=chat_id,
            db=db
        )
        return evaluation

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )