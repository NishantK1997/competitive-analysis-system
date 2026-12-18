
from itsdangerous import (
    URLSafeTimedSerializer,
    BadSignature,
    SignatureExpired
)

from app.core.config import settings
from app.services.token_encryption import token_encryption


serializer = URLSafeTimedSerializer(
    secret_key=settings.SECRET_KEY,
    salt="google-oauth-state"
)


def generate_oauth_state(user_id: int, code_verifier: str) -> str:
    encrypted_verifier = token_encryption.encrypt(code_verifier)

    return serializer.dumps({
        "user_id": user_id,
        "code_verifier": encrypted_verifier
    })


def verify_oauth_state(state: str) -> dict:
    try:
        data = serializer.loads(state, max_age=600)

        user_id = data.get("user_id")
        encrypted_verifier = data.get("code_verifier")

        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("Invalid OAuth state user")

        if not isinstance(encrypted_verifier, str):
            raise ValueError("Missing OAuth code verifier")

        code_verifier = token_encryption.decrypt(encrypted_verifier)

        return {
            "user_id": user_id,
            "code_verifier": code_verifier
        }

    except SignatureExpired:
        raise ValueError("OAuth state has expired")

    except BadSignature:
        raise ValueError("Invalid OAuth state")
