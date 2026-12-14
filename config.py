"""Application configuration classes for Simple Job Portal."""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Default configuration for development and local execution."""

    SECRET_KEY = os.environ.get("SECRET_KEY") or "simple-job-portal-dev-secret-key-change-in-prod"
    DATABASE_PATH = os.path.join(BASE_DIR, "instance", "job_portal.db")
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    JOBS_PER_PAGE = 9


class TestConfig(Config):
    """Isolated configuration used by the automated pytest suite."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    DATABASE_PATH = ""  # Overridden per test fixture with a temporary SQLite path
