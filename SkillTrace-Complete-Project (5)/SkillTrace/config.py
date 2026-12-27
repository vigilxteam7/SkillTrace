"""Configuration objects for SkillTrace.

Every value that depends on the environment is read **when the app is created**
(not when this module is imported), so a host that injects environment variables
just before start-up — Render, Railway, PythonAnywhere — is always respected.

Nothing secret is ever written into this file: secrets come from the environment
(see .env.example).
"""
import os
from pathlib import Path

from sqlalchemy.pool import StaticPool

BASE_DIR = Path(__file__).resolve().parent
DEV_SECRET_PLACEHOLDER = "dev-only-insecure-key-change-me"

# Values that ship in documentation/templates and must never be accepted in
# production. The second entry is the exact placeholder in .env.example.
PLACEHOLDER_SECRETS = frozenset(
    {
        DEV_SECRET_PLACEHOLDER,
        "replace-me-with-a-long-random-string",
        "changeme",
        "change-me",
        "please-change-me",
        "secret",
        "secret-key",
        "your-secret-key",
        "your-secret-key-here",
        "insert-secret-here",
        "todo",
        "test",
        "testing",
    }
)

# Substrings that betray a hand-typed placeholder regardless of length.
PLACEHOLDER_SECRET_MARKERS = (
    "replace-me",
    "replace_me",
    "change-me",
    "change_me",
    "changeme",
    "not-a-secret",
    "not_a_secret",
    "placeholder",
    "your-secret",
    "your_secret",
    "insecure",
    "dev-only",
    "sample-secret",
    "insert-secret",
)

MIN_SECRET_LENGTH = 16


def is_placeholder_secret(value: str | None) -> bool:
    """True when ``value`` is missing, too short, or a known placeholder.

    Used by the production guard: a deployment must not start with a value that
    anybody can read in the repository (for example the .env.example string) or
    guess in one attempt. A random key generated with ``secrets.token_hex(32)``
    never matches any of these rules.
    """
    if not value:
        return True
    candidate = value.strip()
    if len(candidate) < MIN_SECRET_LENGTH:
        return True
    lowered = candidate.lower()
    if lowered in PLACEHOLDER_SECRETS:
        return True
    return any(marker in lowered for marker in PLACEHOLDER_SECRET_MARKERS)


def _bool_env(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _normalise_db_url(url: str) -> str:
    """Normalise a database URL from any host and pin the PostgreSQL driver.

    Managed providers hand out URLs in several shapes:

    * ``postgres://...``            (legacy Heroku/Render prefix)
    * ``postgresql://...``          (driver not named)
    * ``postgresql+psycopg2://...`` (driver already named — left alone)

    We pin ``psycopg2`` explicitly because that is the driver requirements.txt
    installs. Without the pin, which driver SQLAlchemy picks depends on its own
    version (2.1 defaults to psycopg 3, which this project does not ship) and the
    app would die with ModuleNotFoundError on the host.
    """
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


def _engine_options(url: str) -> dict:
    """Pool settings that suit both SQLite (a local file) and PostgreSQL (network).

    A managed PostgreSQL instance may close idle connections; pre-ping and
    recycling keep long-running gunicorn workers healthy. SQLite needs neither.
    """
    if url.startswith("sqlite"):
        return {}
    return {
        "pool_pre_ping": True,   # check a pooled connection before using it
        "pool_recycle": 280,     # drop connections older than ~4.5 minutes
        "pool_size": 5,
        "max_overflow": 5,
    }


def _database_uri() -> str:
    return _normalise_db_url(
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{BASE_DIR / 'instance' / 'skilltrace.db'}"
    )


class BaseConfig:
    """Defaults shared by every environment."""

    # --- Core -------------------------------------------------------------
    SECRET_KEY = DEV_SECRET_PLACEHOLDER
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False

    # --- Database ---------------------------------------------------------
    # SQLite file inside instance/ unless DATABASE_URL says otherwise.
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'instance' / 'skilltrace.db'}"
    SQLALCHEMY_ENGINE_OPTIONS = {}

    # --- Uploads ----------------------------------------------------------
    UPLOAD_FOLDER = str(BASE_DIR / "instance" / "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB per request
    ALLOWED_UPLOAD_EXTENSIONS = {
        "pdf", "png", "jpg", "jpeg", "gif", "webp", "txt", "md",
        "csv", "json", "zip", "py", "js", "html", "css", "ipynb",
    }

    # --- Session / cookies ------------------------------------------------
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    REMEMBER_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 days

    # --- App behaviour ----------------------------------------------------
    # Controls the demo STUDENT/MENTOR accounts only. The question, challenge
    # and opportunity catalogue is app content and is always seeded.
    SEED_DEMO_DATA = True
    ASSESSMENT_MAX_QUESTIONS = 9
    ASSESSMENT_MIN_QUESTIONS = 5

    # --- Hooks that subclasses switch off ---------------------------------
    READ_DATABASE_FROM_ENV = True
    READ_SECRET_FROM_ENV = True
    READ_SEED_FLAG_FROM_ENV = True

    def __init__(self) -> None:
        # Resolve environment values now, so hosts and tests can change them
        # after this module is imported.
        if self.READ_SECRET_FROM_ENV:
            self.SECRET_KEY = os.environ.get("SECRET_KEY") or self.SECRET_KEY
        if self.READ_DATABASE_FROM_ENV:
            self.SQLALCHEMY_DATABASE_URI = _database_uri()
            self.SQLALCHEMY_ENGINE_OPTIONS = _engine_options(self.SQLALCHEMY_DATABASE_URI)
        self.UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER") or self.UPLOAD_FOLDER
        self.SESSION_COOKIE_SECURE = _bool_env("SESSION_COOKIE_SECURE", self.SESSION_COOKIE_SECURE)
        if self.READ_SEED_FLAG_FROM_ENV:
            self.SEED_DEMO_DATA = _bool_env("SEED_DEMO_DATA", self.SEED_DEMO_DATA)


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    PREFERRED_URL_SCHEME = "https"
    # Cookies are only sent over HTTPS. Set SESSION_COOKIE_SECURE=0 to override
    # (e.g. while testing behind plain HTTP).
    SESSION_COOKIE_SECURE = True


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False
    SECRET_KEY = "testing-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    # A shared connection keeps the in-memory database visible to every request
    # context inside one test.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": StaticPool,
        "connect_args": {"check_same_thread": False},
    }
    SEED_DEMO_DATA = False
    SESSION_COOKIE_SECURE = False
    READ_DATABASE_FROM_ENV = False
    READ_SECRET_FROM_ENV = False
    READ_SEED_FLAG_FROM_ENV = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(name: str | None = None):
    """Return a *configured instance* (env values already resolved)."""
    name = name or os.environ.get("FLASK_ENV", "development")
    return CONFIG_MAP.get(name, DevelopmentConfig)()
