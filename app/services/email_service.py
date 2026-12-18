
import base64
import json
import logging

from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from app.core.config import settings
from app.services.token_encryption import token_encryption


logger = logging.getLogger(__name__)


def send_gmail_report(connection, recipient_email, report_data):

    try:
        access_token = token_encryption.decrypt(
            connection.encrypted_access_token
        )

        refresh_token = token_encryption.decrypt(
            connection.encrypted_refresh_token
        )

        credentials = Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.GOOGLE_CLIENT_ID,
            client_secret=settings.GOOGLE_CLIENT_SECRET,
            scopes=[
                "openid",
                "https://www.googleapis.com/auth/userinfo.email",
                "https://www.googleapis.com/auth/gmail.send"
            ]
        )

        # Always refresh access token before sending email
        credentials.refresh(Request())

        connection.encrypted_access_token = (
            token_encryption.encrypt(credentials.token)
        )

        gmail_service = build(
            "gmail",
            "v1",
            credentials=credentials,
            cache_discovery=False
        )

        report_text = json.dumps(
            report_data,
            indent=2,
            ensure_ascii=False,
            default=str
        )

        message = MIMEText(
            "Your Competitive Analysis Report\n\n" + report_text,
            "plain",
            "utf-8"
        )

        message["to"] = recipient_email
        message["from"] = connection.email_address
        message["subject"] = "Your Competitive Analysis Report"

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("utf-8")

        result = gmail_service.users().messages().send(
            userId="me",
            body={"raw": raw_message}
        ).execute()

        return {
            "success": True,
            "message_id": result.get("id")
        }

    except Exception:
        logger.exception("Gmail report delivery failed")
        raise
