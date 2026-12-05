from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.config import settings

_password_hash = PasswordHash.recommended()

TOKEN_TTL_DAYS = 730


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _password_hash.verify(password, password_hash)
    except Exception:  # noqa: BLE001 - an invalid hash should just fail login
        return False


def create_access_token(user_id: str, expire_days: int = TOKEN_TTL_DAYS) -> str:
    expire = datetime.now(UTC) + timedelta(days=expire_days)
    return jwt.encode(
        {"sub": user_id, "exp": expire},
        settings.SECRET,
        algorithm="HS256",
    )


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


def token_expire_date(payload: dict) -> datetime | None:
    expire = payload.get("exp")
    if expire is None:
        return None
    return datetime.fromtimestamp(expire, tz=UTC)
