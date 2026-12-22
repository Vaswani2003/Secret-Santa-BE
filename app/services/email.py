
import logging
from threading import Lock

import resend
from resend.exceptions import ResendError

from app.core.config import get_settings


class EmailService:
    _instance: "EmailService | None" = None
    _instance_lock = Lock()

    def __new__(cls) -> "EmailService":
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance

    def __init__(self) -> None:
        with self._instance_lock:
            if getattr(self, "_initialized", False):
                return

            settings = get_settings()

            api_key = settings.RESEND_API_KEY.get_secret_value()
            if not api_key:
                raise RuntimeError(
                    "RESEND_API_KEY must be configured."
                )
            if not settings.EMAIL_FROM:
                raise RuntimeError("EMAIL_FROM must be configured.")

            resend.api_key = api_key
            self.email_from = settings.EMAIL_FROM

            self._initialized = True

    def send_email(self, to: str, subject: str, html: str) -> None:
        params: resend.Emails.SendParams = {
            "from": self.email_from,
            "to": [to],
            "subject": subject,
            "html": html,
        }
        try:
            resend.Emails.send(params)
        except ResendError as e:
            logging.exception("Resend email delivery failed")
            raise RuntimeError(
                f"Email delivery failed: {e}"
            ) from e
