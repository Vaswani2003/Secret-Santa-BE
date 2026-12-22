from collections.abc import Generator
from typing import Any, TypeVar

from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from app.db.database import Base, SessionLocal

ModelType = TypeVar("ModelType", bound=Base)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_record(
    db: Session,
    model: type[ModelType],
    data: dict[str, Any],
) -> ModelType:
    record = model(**data)
    db.add(record)
    try:
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise
    return record


def get_record(
    db: Session,
    model: type[ModelType],
    record_id: Any,
) -> ModelType | None:
    return db.get(model, record_id)


def get_records(
    db: Session,
    model: type[ModelType],
    skip: int = 0,
    limit: int = 100,
) -> list[ModelType]:
    if skip < 0:
        raise ValueError("skip must be greater than or equal to zero")
    if limit <= 0:
        raise ValueError("limit must be greater than zero")

    return list(db.scalars(select(model).offset(skip).limit(limit)).all())


def update_record(
    db: Session,
    record: ModelType,
    data: dict[str, Any],
) -> ModelType:
    mapped_attributes = set(inspect(record).mapper.attrs.keys())
    unknown_attributes = data.keys() - mapped_attributes
    if unknown_attributes:
        names = ", ".join(sorted(unknown_attributes))
        raise ValueError(f"Unknown mapped attribute(s): {names}")

    for attribute, value in data.items():
        setattr(record, attribute, value)

    try:
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise
    return record


def delete_record(db: Session, record: ModelType) -> None:
    db.delete(record)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise