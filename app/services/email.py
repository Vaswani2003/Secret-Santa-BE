
import base64
import logging
from email.message import EmailMessage
from threading import Lock

from google.auth.exceptions import GoogleAuthError
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import get_settings


GMAIL_SEND_SCOPE = "https://www.googleapis.com/auth/gmail.send"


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

            client_id = settings.GMAIL_CLIENT_ID.get_secret_value()
            client_secret = settings.GMAIL_CLIENT_SECRET.get_secret_value()
            refresh_token = settings.GMAIL_REFRESH_TOKEN.get_secret_value()
            if not client_id or not client_secret or not refresh_token:
                raise RuntimeError(
                    "GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, and "
                    "GMAIL_REFRESH_TOKEN must be configured."
                )
            if not settings.EMAIL_FROM:
                raise RuntimeError("EMAIL_FROM must be configured.")

            credentials = Credentials(
                token=None,
                refresh_token=refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=client_id,
                client_secret=client_secret,
                scopes=[GMAIL_SEND_SCOPE],
            )
            self.gmail = build(
                "gmail",
                "v1",
                credentials=credentials,
                cache_discovery=False,
            )
            self.email_from = settings.EMAIL_FROM
            self._send_lock = Lock()

            self._initialized = True

    def send_email(self, to: str, subject: str, html: str) -> None:
        message = EmailMessage()
        message["From"] = self.email_from
        message["To"] = to
        message["Subject"] = subject
        message.set_content(html, subtype="html")

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("ascii")
        try:
            with self._send_lock:
                self.gmail.users().messages().send(
                    userId="me",
                    body={"raw": raw_message},
                ).execute()
        except (GoogleAuthError, HttpError, OSError) as error:
            logging.exception("Gmail API email delivery failed")
            raise RuntimeError(
                f"Gmail API email delivery failed: {error}"
            ) from error
