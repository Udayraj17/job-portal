"""Tests for role-based authorization and cross-owner resource isolation."""

from db import get_db
from tests.conftest import login_as


def test_unauthenticated_redirects_to_login(client):
    for path in ["/seeker/dashboard", "/seeker/profile", "/employer/dashboard", "/employer/jobs/new"]:
        resp = client.get(path, follow_redirects=False)
        assert resp.status_code == 302
        assert "/login" in resp.headers["Location"]


def test_seeker_blocked_from_employer_routes(client):
    login_as(client, "aarav.patel@student.edu", "Seeker@123")
    for path in ["/employer/dashboard", "/employer/jobs/new", "/employer/applications"]:
        resp = client.get(path)
        assert resp.status_code == 403


def test_employer_blocked_from_seeker_routes(client, app):
    login_as(client, "hr@technova.in", "Employer@123")
    for path in ["/seeker/dashboard", "/seeker/profile", "/seeker/applications"]:
        resp = client.get(path)
        assert resp.status_code == 403

    with app.app_context():
        job_id = get_db().execute("SELECT id FROM jobs LIMIT 1").fetchone()["id"]
    apply_resp = client.post(
        f"/seeker/jobs/{job_id}/apply",
        data={"cover_letter": "Employer trying to apply to a job should receive 403."},
    )
    assert apply_resp.status_code == 403


def test_employer_cannot_modify_another_employers_job_or_application(client, app):
    with app.app_context():
        db = get_db()
        # FinEdge employer owns Data Analyst - Fintech Risk
        finedge_job = db.execute(
            "SELECT id FROM jobs WHERE company_name = 'FinEdge Analytics' LIMIT 1"
        ).fetchone()
        finedge_app = db.execute(
            """
            SELECT a.id FROM applications a
            JOIN jobs j ON a.job_id = j.id
            WHERE j.company_name = 'FinEdge Analytics'
            LIMIT 1
            """
        ).fetchone()
        assert finedge_job is not None
        assert finedge_app is not None
        other_job_id = finedge_job["id"]
        other_app_id = finedge_app["id"]

    # Log in as TechNova employer
    login_as(client, "hr@technova.in", "Employer@123")

    assert client.get(f"/employer/jobs/{other_job_id}/edit").status_code == 403
    assert client.post(f"/employer/jobs/{other_job_id}/delete").status_code == 403
    assert client.get(f"/employer/jobs/{other_job_id}/applications").status_code == 403
    assert client.get(f"/employer/applications/{other_app_id}").status_code == 403


def test_csrf_protection_enforced_in_default_config(db_path):
    from app import create_app
    from config import Config

    class CsrfTestConfig(Config):
        TESTING = True
        DATABASE_PATH = db_path

    csrf_app = create_app(config_class=CsrfTestConfig, seed_db=True)
    csrf_client = csrf_app.test_client()
    # POST without CSRF token must return 400 Bad Request
    resp = csrf_client.post(
        "/login",
        data={"email": "aarav.patel@student.edu", "password": "Seeker@123"},
    )
    assert resp.status_code == 400
