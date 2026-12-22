from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import Integer, DateTime, Boolean
from app.db.database import Base

class OTP(Base):
    __tablename__ = "otp"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    otp: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)

    expires_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc) + timedelta(minutes=5),
        nullable=False
        )

    active: Mapped[Boolean] = mapped_column(Boolean, default=lambda: True, nullable=False)