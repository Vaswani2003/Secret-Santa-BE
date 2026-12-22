import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.question import Question
from app.viewmodels.status import ResponseStatus
from app.viewmodels.questions import QuestionListResponse, QuestionResponse


def get_questions(db: Session) -> QuestionListResponse:
    try:
        master_questions = db.scalars(
            select(Question).where(Question.active.is_(True))
        ).all()

        question_responses = [
            QuestionResponse(
                id=question.id,
                label=question.label,
                type=question.type,
                required=question.required,
                placeholder=question.placeholder,
                options=question.options,
                active=question.active,
            )
            for question in master_questions
        ]

        logging.info("Retrieved %s questions from the database.", len(question_responses))

        return QuestionListResponse(
            status_code=ResponseStatus.SUCCESS,
            message="Questions retrieved successfully.",
            questions=question_responses,
        )

    except Exception as e:
        logging.error("Error retrieving questions: %s", str(e))
        return QuestionListResponse(
            status_code=ResponseStatus.SERVER_ERROR,
            message="An error occurred while retrieving questions.",
            questions=[],
        )
