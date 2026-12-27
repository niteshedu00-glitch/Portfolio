import hmac
import os
import secrets
import time
from threading import Lock
from urllib.parse import urlsplit

from fastapi import HTTPException, Request, status


_session_secret = os.getenv("ADMIN_SESSION_SECRET", "")
SESSION_SECRET = _session_secret or secrets.token_urlsafe(48)
SESSION_MAX_AGE = 60 * 60
_LOGIN_WINDOW = 5 * 60
_LOGIN_LIMIT = 5
_attempts: dict[str, list[float]] = {}
_attempts_lock = Lock()


def admin_credentials() -> tuple[str, str] | None:
    username = os.getenv("ADMIN_USERNAME", "")
    password = os.getenv("ADMIN_PASSWORD", "")
    secret = os.getenv("ADMIN_SESSION_SECRET", "")
    if not username or len(password) < 12 or len(secret) < 32:
        return None
    return username, password


def verify_credentials(username: str, password: str) -> bool:
    configured = admin_credentials()
    if configured is None:
        return False
    expected_username, expected_password = configured
    username_matches = hmac.compare_digest(username.encode(), expected_username.encode())
    password_matches = hmac.compare_digest(password.encode(), expected_password.encode())
    return username_matches and password_matches


def check_login_rate_limit(client_key: str) -> None:
    now = time.monotonic()
    with _attempts_lock:
        recent = [attempt for attempt in _attempts.get(client_key, []) if now - attempt < _LOGIN_WINDOW]
        if len(recent) >= _LOGIN_LIMIT:
            _attempts[client_key] = recent
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many sign-in attempts. Try again in five minutes.",
                headers={"Retry-After": str(_LOGIN_WINDOW)},
            )
        recent.append(now)
        _attempts[client_key] = recent


def require_same_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    host = request.headers.get("host")
    parsed = urlsplit(origin or "")
    if not host or parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != host.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid request origin")


def require_admin(request: Request) -> str:
    configured = admin_credentials()
    username = request.session.get("admin")
    if configured is None or not isinstance(username, str):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    if not hmac.compare_digest(username.encode(), configured[0].encode()):
        request.session.clear()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    return username
