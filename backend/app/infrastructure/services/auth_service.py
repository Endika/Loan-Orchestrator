import logging
import warnings
from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.logging import get_logger

ALGORITHM = "HS256"

logger = get_logger(__name__)

logging.getLogger("passlib").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", category=UserWarning, module="passlib")

_pwd_context: CryptContext | None = None


def _get_pwd_context() -> CryptContext:
    """Get or create the password context (lazy initialization)."""
    global _pwd_context
    if _pwd_context is None:
        import contextlib
        import os
        from io import StringIO

        os.environ["PASSLIB_SUPPRESS_WARNINGS"] = "1"

        with contextlib.redirect_stderr(StringIO()), contextlib.redirect_stdout(StringIO()):
            try:
                _pwd_context = CryptContext(
                    schemes=["bcrypt"],
                    deprecated="auto",
                    bcrypt__ident="2b",  # Use bcrypt 2b identifier (most secure)
                )
                with contextlib.suppress(ValueError):
                    _pwd_context.hash("test")
            except (ValueError, AttributeError, Exception):
                _pwd_context = CryptContext(
                    schemes=["bcrypt"],
                    deprecated="auto",
                    bcrypt__ident="2b",
                )
    return _pwd_context


class AuthService:
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return _get_pwd_context().verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        return _get_pwd_context().hash(password)

    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(UTC) + expires_delta
        else:
            expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> dict | None:
        try:
            payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
            logger.debug(
                "Token verified successfully", extra={"extra_data": {"user": payload.get("sub")}}
            )
            return payload
        except JWTError as e:
            logger.warning("Token verification failed", extra={"extra_data": {"error": str(e)}})
            return None
