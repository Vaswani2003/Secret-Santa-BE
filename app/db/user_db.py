import logging
import secrets
from datetime import datetime, timezone
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.db.database import SessionLocal
from app.db.db_handler import create_record
from app.models.user import User
from app.models.otp import OTP


def check_existing_user(username: str, email: str, db: Session) -> User | None:
    logging.info("Checking existing user: %s", username)

    existing_user = db.scalar(
        select(User).where(
            or_(
                User.username == username,
                User.email == email,
            )
        )
    )

    logging.info("Existing user found: %s", existing_user)
    return existing_user


def get_user_by_email(email: str, db: Session) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create_user_record(user: User, db: Session) -> User:
    logging.info("Creating user record: %s", user.username)

    try:
        new_user = create_record(db, User, {"username": user.username, "email": user.email})
        logging.info("User record created successfully: %s", new_user)
        return new_user
    except Exception as e:
        logging.error("Error creating user record: %s", str(e))
        raise

def assert_inactive_otp(otp: int, db: Session) -> bool:
    logging.info("Asserting not an active otp")
    active_otp_id = db.scalar(
        select(OTP.id)
        .where(
            OTP.otp == otp,
            OTP.active.is_(True),
            OTP.expires_at > datetime.now(timezone.utc),
        )
        .limit(1)
    )
    return active_otp_id is None


def deactivate_expired_otps(db: Session) -> None:
    db.execute(
        update(OTP)
        .where(
            OTP.active.is_(True),
            OTP.expires_at <= datetime.now(timezone.utc)
        )
        .values(active=False)
    )
    db.commit()


def cleanup_expired_otps() -> None:
    with SessionLocal() as db:
        deactivate_expired_otps(db)


def generate_otp_for_email(email: str, db: Session) -> str:
    logging.info("Generating OTP for email: %s", email)

    try:
        otp = secrets.randbelow(900000) + 100000
        user_id = db.scalar(select(User.id).where(User.email == email))
        if user_id is None:
            raise ValueError(f"No user found for email: {email}")

        while not assert_inactive_otp(otp, db):
            otp = secrets.randbelow(900000) + 100000

        db.execute(
            update(OTP)
            .where(OTP.user_id == user_id, OTP.active.is_(True))
            .values(active=False)
        )
        create_record(
            db,
            OTP,
            {
                "otp": otp,
                "user_id": user_id,
            },
        )

        logging.info("OTP generated successfully for email: %s", email)
        return str(otp)
    except Exception as e:
        logging.error("Error generating OTP for email: %s", str(e))
        raise


def verify_email_otp(otp: str, email: str, db: Session) -> bool:
    otp_record = db.scalar(
            select(OTP)
            .join(User, User.id == OTP.user_id)
            .where(
                User.email == email,
                OTP.otp == int(otp),
                OTP.active.is_(True),
                OTP.expires_at > datetime.now(timezone.utc),
            )
            .order_by(OTP.id.desc())
            .limit(1)
            .with_for_update()
        )
    if otp_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification code.",
        )
    
    user = db.get(User, otp_record.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification code.",
        )
    
    yield True, user

    db.execute(
        update(OTP)
        .where(OTP.user_id == user.id, OTP.active.is_(True))
        .values(active=False)
    )
    db.commit()