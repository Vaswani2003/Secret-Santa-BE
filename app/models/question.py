from sqlalchemy import Boolean, JSON, String
from sqlalchemy.orm import mapped_column, Mapped

from app.db.database import Base

class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(100), primary_key=True, index=True)
    label : Mapped[str] = mapped_column(String(255), nullable=False)
    type : Mapped[str] = mapped_column(String(50), nullable=False)
    required : Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    placeholder : Mapped[str | None] = mapped_column(String(255), nullable=True)
    options: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    active : Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
