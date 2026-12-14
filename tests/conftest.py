"""Shared pytest fixtures for Simple Job Portal."""

import pytest
from app import create_app
from config import TestConfig


@pytest.fixture
def db_path(tmp_path):
    """Return a temporary SQLite file path isolated per test."""
    return str(tmp_path / "test_job_portal.db")


@pytest.fixture
def app(db_path):
    """Create a Flask test application backed by a fresh seeded SQLite database."""

    class LocalTestConfig(TestConfig):
        DATABASE_PATH = db_path

    application = create_app(config_class=LocalTestConfig, seed_db=True)
    yield application


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()


def login_as(client, email, password):
    """Helper to sign in via POST /login."""
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
