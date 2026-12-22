
import logging
import smtplib

from threading import Lock
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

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

            if not settings.SMTP_EMAIL or not settings.SMTP_PASSWORD:
                raise RuntimeError(
                    "SMTP_EMAIL and SMTP_PASSWORD must be configured."
                )

            self.smtp_email = settings.SMTP_EMAIL
            self.smtp_password = settings.SMTP_PASSWORD
            self.smtp_server = settings.SMTP_SERVER or "smtp.gmail.com"
            self.smtp_port = settings.SMTP_PORT or 587

            self._initialized = True

    def send_email(self, to: str, subject: str, html: str) -> None:

        message = MIMEMultipart("alternative")

        message["Subject"] = subject
        message["From"] = self.smtp_email
        message["To"] = to

        message.attach(MIMEText(html, "html", "utf-8"))

        stage = "connecting"
        try:
            with smtplib.SMTP(
                self.smtp_server,
                self.smtp_port,
                timeout=15
            ) as server:

                stage = "SMTP greeting"
                server.ehlo()
                stage = "starting TLS"
                server.starttls()
                server.ehlo()

                stage = "authenticating"
                server.login(
                    self.smtp_email,
                    self.smtp_password
                )

                stage = "sending message"
                server.send_message(message)

        except (OSError, smtplib.SMTPException) as e:
            logging.exception("SMTP email delivery failed during %s", stage)
            raise RuntimeError(
                f"Email delivery failed during {stage}: {e}"
            ) from e
