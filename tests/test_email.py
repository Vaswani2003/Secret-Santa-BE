import base64
import unittest
from email import policy
from email.parser import BytesParser
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from pydantic import SecretStr

from app.services.email import EmailService


class EmailServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_instance = EmailService._instance
        EmailService._instance = None
        self.settings_patcher = patch(
            "app.services.email.get_settings",
            return_value=SimpleNamespace(
                GMAIL_CLIENT_ID=SecretStr("client-id"),
                GMAIL_CLIENT_SECRET=SecretStr("client-secret"),
                GMAIL_REFRESH_TOKEN=SecretStr("refresh-token"),
                EMAIL_FROM="Secret Santa <sender@example.test>",
            ),
        )
        self.settings_patcher.start()
        self.gmail = MagicMock()

    def tearDown(self) -> None:
        self.settings_patcher.stop()
        EmailService._instance = self.previous_instance

    def test_send_email_sends_mime_message_through_gmail_api(self) -> None:
        with patch("app.services.email.build", return_value=self.gmail):
            EmailService().send_email(
                to="recipient@example.test",
                subject="Your verification code",
                html="<p>123456</p>",
            )

        send = self.gmail.users.return_value.messages.return_value.send
        send.assert_called_once()
        send.return_value.execute.assert_called_once_with()
        send_call = send.call_args
        self.assertEqual(send_call.kwargs["userId"], "me")
        raw = send_call.kwargs["body"]["raw"]
        message = BytesParser(policy=policy.default).parsebytes(
            base64.urlsafe_b64decode(raw)
        )
        self.assertEqual(message["From"], "Secret Santa <sender@example.test>")
        self.assertEqual(message["To"], "recipient@example.test")
        self.assertEqual(message["Subject"], "Your verification code")
        self.assertEqual(message.get_content(), "<p>123456</p>\n")
