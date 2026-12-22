import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

import jwt
from fastapi import BackgroundTasks, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import SecretStr, ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import Settings
from app.core.security import (
    ACCESS_TOKEN_LIFETIME,
    JWT_ALGORITHM,
    get_current_user,
)
from app.db.database import Base
from app.db.user_db import deactivate_expired_otps, generate_otp_for_email
from app.models.otp import OTP
from app.models.response import FormResponse
from app.models.user import User
from app.routes.form import router as form_router
from app.services.user import send_email_2fa, verify_email_2fa
from app.viewmodels.form import SecretSantaFormRequest
from app.viewmodels.user import SendEmail2FARequest, VerifyEmail2FARequest

JWT_SECRET = "test-only-secret-key-that-is-at-least-32-bytes"


class AuthenticationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(
            self.engine,
            tables=[User.__table__, OTP.__table__, FormResponse.__table__],
        )
        self.db = Session(self.engine)
        self.user = User(username="test-user", email="test@example.test")
        self.db.add(self.user)
        self.db.commit()

    def tearDown(self) -> None:
        self.db.close()
        self.engine.dispose()

    def jwt_settings(self):
        return patch(
            "app.core.security.get_settings",
            return_value=SimpleNamespace(JWT_SECRET_KEY=SecretStr(JWT_SECRET)),
        )

    def test_valid_otp_returns_single_use_access_token(self) -> None:
        otp = OTP(
            otp=123456,
            user_id=self.user.id,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        self.db.add(otp)
        self.db.commit()

        request = VerifyEmail2FARequest(email=self.user.email, code="123456")
        with self.jwt_settings():
            result = verify_email_2fa(request, self.db)
            claims = jwt.decode(
                result.access_token,
                JWT_SECRET,
                algorithms=[JWT_ALGORITHM],
            )
            authenticated_user = get_current_user(
                HTTPAuthorizationCredentials(
                    scheme="Bearer",
                    credentials=result.access_token,
                ),
                self.db,
            )

        self.assertEqual(claims["sub"], str(self.user.id))
        self.assertEqual(
            claims["exp"] - claims["iat"],
            int(ACCESS_TOKEN_LIFETIME.total_seconds()),
        )
        self.assertEqual(authenticated_user.id, self.user.id)
        self.assertFalse(self.db.get(OTP, otp.id).active)
        with self.assertRaises(HTTPException) as error:
            verify_email_2fa(request, self.db)
        self.assertEqual(error.exception.status_code, 401)

    def test_expired_otp_and_expired_token_are_rejected(self) -> None:
        self.db.add(
            OTP(
                otp=123456,
                user_id=self.user.id,
                expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
            )
        )
        self.db.commit()
        with self.assertRaises(HTTPException) as otp_error:
            verify_email_2fa(
                VerifyEmail2FARequest(email=self.user.email, code="123456"),
                self.db,
            )
        self.assertEqual(otp_error.exception.status_code, 401)

        now = datetime.now(timezone.utc)
        expired_token = jwt.encode(
            {
                "sub": str(self.user.id),
                "iat": int((now - timedelta(hours=1)).timestamp()),
                "exp": int((now - timedelta(minutes=1)).timestamp()),
            },
            JWT_SECRET,
            algorithm=JWT_ALGORITHM,
        )
        with self.jwt_settings():
            with self.assertRaises(HTTPException) as token_error:
                get_current_user(
                    HTTPAuthorizationCredentials(
                        scheme="Bearer",
                        credentials=expired_token,
                    ),
                    self.db,
                )
        self.assertEqual(token_error.exception.status_code, 401)

    def test_expired_otps_are_deactivated_without_changing_valid_otps(self) -> None:
        expired_otp = OTP(
            otp=123456,
            user_id=self.user.id,
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        )
        valid_otp = OTP(
            otp=234567,
            user_id=self.user.id,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        self.db.add_all([expired_otp, valid_otp])
        self.db.commit()

        deactivate_expired_otps(self.db)

        self.assertFalse(self.db.get(OTP, expired_otp.id).active)
        self.assertTrue(self.db.get(OTP, valid_otp.id).active)

    def test_missing_bearer_token_is_rejected(self) -> None:
        with self.assertRaises(HTTPException) as error:
            get_current_user(None, self.db)
        self.assertEqual(error.exception.status_code, 401)

    def test_jwt_secret_must_be_at_least_32_bytes(self) -> None:
        with self.assertRaises(ValidationError):
            Settings(
                GMAIL_CLIENT_ID="client-id",
                GMAIL_CLIENT_SECRET="client-secret",
                GMAIL_REFRESH_TOKEN="refresh-token",
                EMAIL_FROM="Secret Santa <sender@example.test>",
                JWT_SECRET_KEY="short",
            )

    def test_new_otp_invalidates_previous_active_codes(self) -> None:
        previous_otp = OTP(
            otp=111111,
            user_id=self.user.id,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        self.db.add(previous_otp)
        self.db.commit()

        with patch("app.db.user_db.secrets.randbelow", return_value=23456):
            generated_code = generate_otp_for_email(self.user.email, self.db)

        self.assertEqual(generated_code, "123456")
        self.assertFalse(self.db.get(OTP, previous_otp.id).active)
        current_otp = self.db.scalar(
            select(OTP).where(OTP.user_id == self.user.id, OTP.active.is_(True))
        )
        self.assertIsNotNone(current_otp)
        self.assertEqual(current_otp.otp, 123456)

    def test_2fa_email_is_scheduled_after_response(self) -> None:
        background_tasks = BackgroundTasks()
        request = SendEmail2FARequest(email=self.user.email)
        with (
            patch("app.services.user.EmailService") as email_service,
            patch("app.services.user.generate_otp_for_email", return_value="123456"),
        ):
            result = send_email_2fa(request, self.db, background_tasks)

            self.assertIn("queued", result.message)
            email_service.return_value.send_email.assert_not_called()

            asyncio.run(background_tasks())

            email_service.return_value.send_email.assert_called_once()
            self.assertIn(
                "123456",
                email_service.return_value.send_email.call_args.kwargs["html"],
            )

    def test_form_submission_uses_authenticated_user_not_body_user_id(self) -> None:
        for path in ("/api/v1/form/submit", "/api/v1/form/modify"):
            route = next(route for route in form_router.routes if route.path == path)
            dependencies = [
                dependency.call for dependency in route.dependant.dependencies
            ]
            self.assertIn(get_current_user, dependencies)

        route = next(
            route for route in form_router.routes
            if route.path == "/api/v1/form/submit"
        )

        request = SecretSantaFormRequest.model_validate(
            {
                "user_id": "99999",
                "responses": [
                    {"question_id": "gift_ideas", "answer": "Books"},
                ],
            }
        )
        result = route.endpoint(request, self.db, self.user)

        saved_response = self.db.scalar(select(FormResponse))
        self.assertEqual(result.user_id, str(self.user.id))
        self.assertIsNotNone(saved_response)
        self.assertEqual(saved_response.user_id, str(self.user.id))


if __name__ == "__main__":
    unittest.main()
