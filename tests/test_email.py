import unittest
from types import SimpleNamespace
from unittest.mock import patch

from pydantic import SecretStr

from app.services.email import EmailService


class EmailServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_instance = EmailService._instance
        EmailService._instance = None
        self.settings_patcher = patch(
            "app.services.email.get_settings",
            return_value=SimpleNamespace(
                RESEND_API_KEY=SecretStr("re_test_key"),
                EMAIL_FROM="Secret Santa <sender@example.test>",
            ),
        )
        self.settings_patcher.start()

    def tearDown(self) -> None:
        self.settings_patcher.stop()
        EmailService._instance = self.previous_instance

    def test_send_email_calls_resend_with_html_message(self) -> None:
        with patch("app.services.email.resend.Emails.send") as send:
            EmailService().send_email(
                to="recipient@example.test",
                subject="Your verification code",
                html="<p>123456</p>",
            )

        send.assert_called_once_with({
            "from": "Secret Santa <sender@example.test>",
            "to": ["recipient@example.test"],
            "subject": "Your verification code",
            "html": "<p>123456</p>",
        })
