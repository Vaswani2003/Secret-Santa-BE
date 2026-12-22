from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.db.db_handler import get_db
from app.viewmodels.user import (
    RegisterUserRequest,
    RegisyterUserResponse,
    SendEmail2FARequest,
    SendEmail2FAResponse,
    VerifyEmail2FARequest,
    VerifyEmail2FAResponse,
)

from app.services.user import (
    register_user as register_user_service,
    send_email_2fa as send_email_2fa_service,
    verify_email_2fa as verify_email_2fa_service,
)

router = APIRouter(
    prefix="/api/v1/users",
    tags=["users"]
)

@router.post("/register", response_model=RegisyterUserResponse)
def register_user(
    request: RegisterUserRequest,
    db: Session = Depends(get_db),
) -> RegisyterUserResponse:
    return register_user_service(request, db)

@router.post("/email-2fa", response_model=SendEmail2FAResponse)
def send_email_2fa(
    request: SendEmail2FARequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> SendEmail2FAResponse:
    return send_email_2fa_service(request, db, background_tasks)

@router.post("/verify-email-2fa")
def verify_email_2fa(
    request: VerifyEmail2FARequest,
    db: Session = Depends(get_db),
) -> VerifyEmail2FAResponse:
    return verify_email_2fa_service(request, db)
