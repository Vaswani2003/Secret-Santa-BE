import logging
from sqlalchemy.orm import Session
from app.db.db_handler import create_record
from app.models.response import FormResponse


def save_form_response(question_id: int, user_id: int, answer: str, db: Session) -> FormResponse:
    logging.info("Saving form response for question_id: %s, user_id: %s", question_id, user_id)

    try:
        new_response = create_record(
            db,
            FormResponse,
            {"question_id": question_id, "user_id": user_id, "answer": answer}
        )
        logging.info("Form response saved successfully: %s", new_response)
        return new_response
    
    except Exception as e:
        logging.error("Error saving form response: %s", str(e))
        raise


def modify_form_response(question_id: int, user_id: int, answer: str, db: Session) -> FormResponse:
    logging.info("Modifying form response for question_id: %s, user_id: %s", question_id, user_id)

    try:
        existing_response = db.query(FormResponse).filter_by(question_id=question_id, user_id=user_id).first()

        if existing_response:
            existing_response.answer = answer
            db.commit()
            logging.info("Form response modified successfully: %s", existing_response)
            return existing_response
        else:
            logging.warning("No existing response found for question_id: %s, user_id: %s", question_id, user_id)
            raise ValueError("No existing response found to modify.")

    except Exception as e:
        logging.error("Error modifying form response: %s", str(e))
        raise