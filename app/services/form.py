import logging
from typing import List, Union
from sqlalchemy.orm import Session
from app.viewmodels.form import SecretSantaFormRequest, SecretSantaFormResponse
from app.viewmodels.status import ResponseStatus
from app.db.form import save_form_response, modify_form_response

def process_form_submission(
    request: SecretSantaFormRequest,
    db: Session,
    user_id: str,
    ) -> SecretSantaFormResponse:

    def normalize_answer(answer: Union[str, List[str]]) -> str:
        if isinstance(answer, list):
            return ', '.join(answer)
        return answer

    logging.info("Processing form submission for user_id: %s", user_id)

    try:

        logging.info("Iterating through responses for user_id: %s", user_id)

        for response in request.responses:
            logging.info(
                "Saving response for question_id: %s, user_id: %s",
                response.question_id,
                user_id
            )
            new_response = save_form_response(
                question_id=response.question_id,
                user_id=user_id,
                answer=normalize_answer(response.answer),
                db=db
            )

            if new_response:
                logging.info(
                    "Response saved successfully for question_id: %s, user_id: %s",
                    response.question_id,
                    user_id
                )

        logging.info("Form submission processed successfully for user_id: %s", user_id)
        return SecretSantaFormResponse(
            status_code=ResponseStatus.SUCCESS,
            message="Form submission processed successfully.",
            user_id=user_id
        )

    except Exception as e:
        logging.error("Error processing form submission: %s", str(e))
        return SecretSantaFormResponse(
            status_code=ResponseStatus.SERVER_ERROR,
            message="Error processing form submission.",
            user_id=user_id
        )


def process_form_modification(
    request: SecretSantaFormRequest,
    db: Session,
    user_id: str,
    ) -> SecretSantaFormResponse:

    logging.info("Processing form modification for user_id: %s", user_id)

    try:

        logging.info("Iterating through responses for modification for user_id: %s", user_id)

        for response in request.responses:
            logging.info(
                "Modifying response for question_id: %s, user_id: %s",
                response.question_id,
                user_id
            )
            modified_response = modify_form_response(
                question_id=response.question_id,
                user_id=user_id,
                answer=response.answer,
                db=db
            )

            if modified_response:
                logging.info(
                    "Response modified successfully for question_id: %s, user_id: %s",
                    response.question_id,
                    user_id
                )

        return SecretSantaFormResponse(
            status_code=ResponseStatus.SUCCESS,
            message="Form modification processed successfully.",
            user_id=user_id
        )

    except Exception as e:
        logging.error("Error processing form modification: %s", str(e))
        return SecretSantaFormResponse(
            status_code=ResponseStatus.SERVER_ERROR,
            message="Error processing form modification.",
            user_id=user_id
        )