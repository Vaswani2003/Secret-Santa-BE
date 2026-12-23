from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base

class FormResponse(Base):
    __tablename__ = "responses"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id : Mapped[str] = mapped_column(String(50), nullable=False)
    question_id : Mapped[str] = mapped_column(String(50), nullable=False)
    answer : Mapped[str] = mapped_column(String(4000), nullable=False)