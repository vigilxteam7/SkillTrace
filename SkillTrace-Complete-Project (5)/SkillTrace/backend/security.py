"""Security helpers: CSRF protection, role guards, login throttling, headers."""
from __future__ import annotations

import hmac
import secrets
import time
from collections import defaultdict
from functools import wraps

from flask import abort, redirect, request, session, url_for
from flask_login import current_user

# --- Login throttling (in-memory, per process) ----------------------------
_FAILED: dict[str, list[float]] = defaultdict(list)
MAX_ATTEMPTS = 6
WINDOW_SECONDS = 300  # 5 minutes


def _key(email: str) -> str:
    return f"{request.remote_addr}:{(email or '').lower()}"


def register_failed_attempt(email: str) -> None:
    _FAILED[_key(email)].append(time.time())


def clear_attempts(email: str) -> None:
    _FAILED.pop(_key(email), None)


def is_throttled(email: str) -> int:
    """Return seconds remaining if the caller must wait, else 0."""
    now = time.time()
    attempts = [t for t in _FAILED.get(_key(email), []) if now - t < WINDOW_SECONDS]
    _FAILED[_key(email)] = attempts
    if len(attempts) >= MAX_ATTEMPTS:
        return int(WINDOW_SECONDS - (now - attempts[0]))
    return 0


# --- CSRF ----------------------------------------------------------------
def csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf() -> bool:
    expected = session.get("_csrf_token")
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    if not expected or not sent:
        return False
    return hmac.compare_digest(str(expected), str(sent))


# --- Role guards ---------------------------------------------------------
def role_required(*roles: str):
    """Restrict a view to authenticated users with one of the given roles."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login", next=request.path))
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


student_required = role_required("student")
mentor_required = role_required("mentor")


# --- Response hardening --------------------------------------------------
def apply_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    # NOTE: X-Frame-Options is intentionally omitted so the app can be embedded
    # in the review/preview pane; frame-ancestors is left open for the same reason.
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; font-src 'self' data:; frame-ancestors *; "
        "base-uri 'self'; form-action 'self'",
    )
    return response
