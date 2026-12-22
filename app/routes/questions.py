from fastapi import APIRouter, Depends
import logging
from sqlalchemy.orm import Session
from app.db.db_handler import get_db
from app.models.question import Question
from app.viewmodels.questions import QuestionListResponse, QuestionResponse
from app.services.questions import get_questions as get_questions_service

router = APIRouter(
    prefix="/api/v1/questions",
    tags=["questions"]
)


@router.get("/", response_model=QuestionListResponse)
def get_questions(db: Session = Depends(get_db)) -> QuestionListResponse:
    return get_questions_service(db)

