import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import inspect, select, text

from app.db.database import Base, SessionLocal, engine
from app.models.question import Question
from app.models.response import FormResponse
from app.models.user import User
from app.models.otp import OTP


def init_questions_table() -> None:
    Base.metadata.create_all(bind=engine, tables=[Question.__table__])
    _ensure_created_at_columns(("questions",))
    _seed_questions_if_empty()


def _seed_questions_if_empty() -> None:
    with SessionLocal() as db:
        if db.scalar(select(Question.id).limit(1)) is not None:
            return

        questions_path = Path(__file__).resolve().parents[1] / "questions.json"
        questions = json.loads(questions_path.read_text(encoding="utf-8"))
        if not isinstance(questions, list) or not all(
            isinstance(question, dict) for question in questions
        ):
            raise ValueError(f"Expected a list of question objects in {questions_path}")

        now = datetime.now(timezone.utc)
        db.add_all(
            Question(**question, created_at=now)
            for question in questions
        )
        db.commit()


def init_db() -> None:
    Base.metadata.create_all(
        bind=engine,
        tables=[User.__table__, Question.__table__, FormResponse.__table__, OTP.__table__],
    )
    _ensure_created_at_columns(("users", "questions", "responses"))
    _seed_questions_if_empty()


def _ensure_created_at_columns(table_names: tuple[str, ...]) -> None:
    inspector = inspect(engine)
    missing_columns = [
        table_name
        for table_name in table_names
        if "created_at"
        not in {column["name"] for column in inspector.get_columns(table_name)}
    ]

    if not missing_columns:
        return

    with engine.begin() as connection:
        for table_name in missing_columns:
            connection.execute(text(f"ALTER TABLE {table_name} ADD COLUMN created_at TIMESTAMP"))
            connection.execute(
                text(
                    f"UPDATE {table_name} "
                    "SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"
                )
            )
            if engine.dialect.name == "postgresql":
                connection.execute(
                    text(
                        f"ALTER TABLE {table_name} "
                        "ALTER COLUMN created_at SET NOT NULL"
                    )
                )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db()
    logging.info("Database tables initialized.")