from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI

from app.core.config import get_settings
from app.db.user_db import cleanup_expired_otps
from app.db.init_db import init_db
from app.routes.user import router as user_router
from app.routes.questions import router as questions_router
from app.routes.form import router as form_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        cleanup_expired_otps, CronTrigger(minute="*"),
        id="cleanup_expired_otps", replace_existing=True,
    )
    scheduler.start()
    try:
        yield
    finally:
        scheduler.shutdown()

app = FastAPI(
    title="Secret Santa by Vinam",
    description="A simple API to manage Secret Santa events.",
    version="1.0.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    lifespan=lifespan,
)
app.include_router(user_router)
app.include_router(questions_router)
app.include_router(form_router)

settings = get_settings()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
    )

