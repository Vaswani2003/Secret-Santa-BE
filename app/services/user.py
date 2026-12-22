import logging
from datetime import datetime, timezone

from fastapi import BackgroundTasks, HTTPException, status
from app.models.user import User
from app.models.otp import OTP
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from app.viewmodels.user import (
    RegisterUserRequest,
    RegisyterUserResponse,
    SendEmail2FARequest,
    SendEmail2FAResponse,
    VerifyEmail2FARequest,
    VerifyEmail2FAResponse,
)
from app.viewmodels.status import ResponseStatus
from app.templates.auth_email_template import AUTH_EMAIL_TEMPLATE
from app.db.user_db import (
    check_existing_user,
    create_user_record,
    generate_otp_for_email,
    get_user_by_email,
    verify_email_otp,
)
from app.services.email import EmailService
from app.core.security import create_access_token

logging.basicConfig(level=logging.INFO)

def assert_name_and_email_match(username: str, email: str, existing_user: User | None) -> bool:
    if existing_user is None:
        logging.info("No existing user found for username: %s and email: %s", username, email)
        return True

    match = existing_user.username == username and existing_user.email == email
    
    if not match:
        logging.warning(
            "Username and email do not match existing user. Existing: (%s, %s), Provided: (%s, %s)",
            existing_user.username,
            existing_user.email,
            username,
            email,
        )
    else:
        logging.info("Username and email match existing user: %s", existing_user)

    return match

def register_user(
    request: RegisterUserRequest,
    db: Session,
) -> RegisyterUserResponse:
    logging.info("Registering user: %s", request.username)

    try:

        existing_user = check_existing_user(request.username, request.email, db)

        if not assert_name_and_email_match(request.username, request.email, existing_user):
            logging.warning(
                "Username and email do not match existing user: %s, %s",
                request.username,
                request.email,
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username and email do not match existing user.",
            )

        if existing_user is not None:
            logging.info("User already exists: %s", existing_user)
            return RegisyterUserResponse(
                status_code=ResponseStatus.SUCCESS,
                message="User already exists.",
                user_id=existing_user.id,
                username=existing_user.username,
                email=existing_user.email
            )

        logging.info("Creating new user record for: %s", request.username)

        new_user = User(
            username=request.username,
            email=request.email,
        )

        new_user_record = create_user_record(new_user, db)
        logging.info("New user created successfully: %s", new_user)

        return RegisyterUserResponse(
            status_code=ResponseStatus.SUCCESS,
            message="User registered successfully.",
            user_id=new_user_record.id,
            username=new_user.username,
            email=new_user.email
        )


    except Exception as e:
        logging.error("Error registering user: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while registering the user.",
        )

def send_email_2fa(
    request: SendEmail2FARequest,
    db: Session,
    background_tasks: BackgroundTasks,
) -> SendEmail2FAResponse:

    def render_email_template(username: str, otp: str) -> str:
        return AUTH_EMAIL_TEMPLATE.replace("{{ name }}", username).replace("{{ otp }}", otp)
    
    logging.info(f"Sending 2FA email to: {request.email}")
    user = get_user_by_email(request.email, db)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    try:

        otp = generate_otp_for_email(request.email, db)

        email_html_content = render_email_template(user.username, otp)
        background_tasks.add_task(
            EmailService().send_email,
            to=request.email,
            subject="Your Secret Santa Verification Code",
            html=email_html_content,
        )

        return SendEmail2FAResponse(
            status_code=ResponseStatus.SUCCESS,
            message=f"OTP email has been queued for {request.email}"
        )
    
    except Exception as e:
        logging.error(f"Error sending 2FA email to {request.email}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while sending the 2FA email.",
        )
    
def verify_email_2fa(
    request: VerifyEmail2FARequest,
    db: Session,
) -> VerifyEmail2FAResponse:
    try:
        logging.info(f"Verifying 2FA code for email: {request.email}")
        access_token = None
        
        for result, user in verify_email_otp(
            otp=request.code,
            email=request.email,
            db=db
            ):
            if result is True:
                access_token = create_access_token(user.id)
                db.execute(
                    update(OTP)
                    .where(OTP.user_id == user.id, OTP.active.is_(True))
                    .values(active=False)
                )
                db.commit()

        return VerifyEmail2FAResponse(
            status_code=ResponseStatus.SUCCESS,
            message="Email verification successful.",
            access_token=access_token,
        )

    except Exception as e:
        logging.error(f"2FA verification failed with error: {str(e)}")
        return VerifyEmail2FAResponse(
            status_code=ResponseStatus.SERVER_ERROR,
            message=str(e)
        )