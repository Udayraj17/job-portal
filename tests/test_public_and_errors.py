"""Tests for public pages, contact form persistence, and error handling."""

from db import get_db


def test_public_pages_load(client):
    assert client.get("/").status_code == 200
    assert client.get("/about").status_code == 200
    assert client.get("/contact").status_code == 200
    assert client.get("/jobs").status_code == 200


def test_contact_form_submission_and_validation(client, app):
    # Invalid contact submission
    bad_resp = client.post(
        "/contact",
        data={"name": "A", "email": "bad", "subject": "Hi", "message": "Short"},
        follow_redirects=True,
    )
    assert bad_resp.status_code == 200
    assert b"Invalid email address." in bad_resp.data

    # Valid contact submission persisted in SQLite
    ok_resp = client.post(
        "/contact",
        data={
            "name": "Rahul Verma",
            "email": "rahul@example.com",
            "subject": "Employer Verification",
            "message": "Hello, I would like to verify our corporate account on CareerConnect.",
        },
        follow_redirects=True,
    )
    assert ok_resp.status_code == 200
    assert b"Thank you for reaching out!" in ok_resp.data

    with app.app_context():
        msg = get_db().execute(
            "SELECT * FROM contact_messages WHERE email = ?", ("rahul@example.com",)
        ).fetchone()
        assert msg is not None
        assert msg["subject"] == "Employer Verification"


def test_404_on_missing_job(client):
    resp = client.get("/jobs/999999")
    assert resp.status_code == 404
    assert b"Page Not Found" in resp.data
