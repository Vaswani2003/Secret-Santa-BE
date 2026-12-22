from sqlalchemy import DateTime, URL, create_engine, func
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Mapped, mapped_column
from app.core.config import get_db_settings


class Base(DeclarativeBase):
    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        nullable=False,
        default=func.now(),
    )

DATABASE_URL = get_db_settings().DATABASE_URL
# DATABASE_URL = URL.create(
#     drivername=get_db_settings().DRIVER,
#     username=get_db_settings().DATABASE_USERNAME,
#     password=get_db_settings().DATABASE_PASSWORD,
#     host=get_db_settings().DATABASE_HOST,
#     port=get_db_settings().DATABASE_PORT,
#     database=get_db_settings().DATABASE_NAME,
# )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
