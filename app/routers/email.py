
import os
import logging
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from app.core.config import settings
from app.database.connection import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.email_connection import EmailConnection

from app.services.oauth_state import (
    generate_oauth_state,
    verify_oauth_state
)
from app.services.token_encryption import token_encryption


logger = logging.getLogger(__name__)

# Local development only. Production must use HTTPS.
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"


router = APIRouter(
    prefix="/email",
    tags=["Email Integration"]
)


GOOGLE_SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/gmail.send"
]


def create_google_flow(state=None, code_verifier=None):

    client_config = {
        "web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.GOOGLE_REDIRECT_URI]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=GOOGLE_SCOPES,
        state=state,
        code_verifier=code_verifier
    )

    flow.redirect_uri = settings.GOOGLE_REDIRECT_URI

    return flow


@router.get("/google/connect")
def connect_google(
    current_user: User = Depends(get_current_user)
):
    try:
        code_verifier = secrets.token_urlsafe(64)

        state = generate_oauth_state(
            current_user.id,
            code_verifier
        )

        flow = create_google_flow(
            code_verifier=code_verifier
        )

        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=state,
            code_challenge_method="S256"
        )

        return {
            "status": "success",
            "authorization_url": authorization_url
        }

    except Exception:
        logger.exception("Unable to start Google OAuth")
        raise HTTPException(
            status_code=500,
            detail="Unable to start Google OAuth"
        )


@router.get("/google/callback")
def google_callback(
    request: Request,
    state: str,
    code: str,
    db: Session = Depends(get_db)
):
    try:
        state_data = verify_oauth_state(state)

        user_id = state_data["user_id"]
        code_verifier = state_data["code_verifier"]

        user = db.query(User).filter(
            User.id == user_id,
            User.is_active == True
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        flow = create_google_flow(
            state=state,
            code_verifier=code_verifier
        )

        flow.fetch_token(
            authorization_response=str(request.url),
            code_verifier=code_verifier
        )

        credentials = flow.credentials

        if not credentials.refresh_token:
            raise HTTPException(
                status_code=400,
                detail="Google did not provide a refresh token. Revoke previous app access and reconnect."
            )

        userinfo_service = build(
            "oauth2",
            "v2",
            credentials=credentials,
            cache_discovery=False
        )

        profile = userinfo_service.userinfo().get().execute()

        email_address = profile.get("email")

        if not email_address:
            raise HTTPException(
                status_code=400,
                detail="Unable to identify Google account"
            )

        existing_connection = db.query(EmailConnection).filter(
            EmailConnection.user_id == user_id,
            EmailConnection.email_address == email_address
        ).first()

        encrypted_access = token_encryption.encrypt(
            credentials.token
        )

        encrypted_refresh = token_encryption.encrypt(
            credentials.refresh_token
        )

        if existing_connection:

            existing_connection.encrypted_access_token = encrypted_access
            existing_connection.encrypted_refresh_token = encrypted_refresh
            existing_connection.is_active = True

        else:

            connection = EmailConnection(
                user_id=user_id,
                provider="google",
                email_address=email_address,
                encrypted_access_token=encrypted_access,
                encrypted_refresh_token=encrypted_refresh,
                is_active=True
            )

            db.add(connection)

        db.commit()

        return {
            "status": "success",
            "message": "Google Gmail account connected successfully",
            "email_address": email_address
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Google OAuth callback failed")

        raise HTTPException(
            status_code=400,
            detail="Google OAuth connection failed. Check FastAPI terminal logs."
        )
