
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings


class TokenEncryption:

    def __init__(self):
        self.fernet = Fernet(
            settings.TOKEN_ENCRYPTION_KEY.encode()
        )

    def encrypt(self, token: str) -> str:
        if not token:
            raise ValueError("Token cannot be empty")

        encrypted_token = self.fernet.encrypt(
            token.encode("utf-8")
        )

        return encrypted_token.decode("utf-8")

    def decrypt(self, encrypted_token: str) -> str:
        if not encrypted_token:
            raise ValueError("Encrypted token cannot be empty")

        try:
            decrypted_token = self.fernet.decrypt(
                encrypted_token.encode("utf-8")
            )

            return decrypted_token.decode("utf-8")

        except InvalidToken:
            raise ValueError(
                "Unable to decrypt token. Check encryption key."
            )


token_encryption = TokenEncryption()
