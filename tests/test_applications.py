"""Tests for job applications, duplicate prevention, seeker profile, and status updates."""

from db import get_db
from tests.conftest import login_as


def test_seeker_apply_duplicate_prevention_and_status_update(client, app):
    with app.app_context():
        job = get_db().execute(
            "SELECT id FROM jobs WHERE title = ?", ("Junior Python & Flask Developer",)
        ).fetchone()
        job_id = job["id"]

    # Seeker logs in and applies
    login_as(client, "aarav.patel@student.edu", "Seeker@123")
    apply_resp = client.post(
        f"/seeker/jobs/{job_id}/apply",
        data={
            "cover_letter": "I have built multiple Python Flask and SQLite applications with automated tests.",
            "resume_link": "https://github.com/aaravpatel-dev",
            "expected_salary": "7 LPA",
        },
        follow_redirects=True,
    )
    assert apply_resp.status_code == 200
    assert b"Application submitted successfully" in apply_resp.data

    # Duplicate application attempt must be blocked
    dup_resp = client.post(
        f"/seeker/jobs/{job_id}/apply",
        data={
            "cover_letter": "Trying to apply a second time for the exact same role.",
            "resume_link": "https://github.com/aaravpatel-dev",
            "expected_salary": "7 LPA",
        },
        follow_redirects=True,
    )
    assert dup_resp.status_code == 200
    assert b"You have already applied for this job." in dup_resp.data

    with app.app_context():
        app_row = get_db().execute(
            "SELECT id FROM applications WHERE job_id = ? AND seeker_id = (SELECT id FROM users WHERE email = ?)",
            (job_id, "aarav.patel@student.edu"),
        ).fetchone()
        assert app_row is not None
        app_id = app_row["id"]

    # Employer logs in and updates application status
    client.post("/logout", follow_redirects=True)
    login_as(client, "hr@technova.in", "Employer@123")

    status_resp = client.post(
        f"/employer/applications/{app_id}",
        data={
            "status": "Accepted",
            "employer_notes": "Offer letter sent via HR portal.",
        },
        follow_redirects=True,
    )
    assert status_resp.status_code == 200
    assert b"Application status updated to &#39;Accepted&#39;." in status_resp.data

    # Seeker logs back in and sees updated status + notes
    client.post("/logout", follow_redirects=True)
    login_as(client, "aarav.patel@student.edu", "Seeker@123")
    my_apps_resp = client.get("/seeker/applications")
    assert my_apps_resp.status_code == 200
    assert b"Accepted" in my_apps_resp.data
    assert b"Offer letter sent via HR portal." in my_apps_resp.data


def test_seeker_cannot_apply_to_closed_job(client, app):
    with app.app_context():
        db = get_db()
        job = db.execute(
            "SELECT id FROM jobs WHERE title = ?", ("Frontend UI/UX Engineer",)
        ).fetchone()
        job_id = job["id"]
        db.execute("UPDATE jobs SET status = 'Closed' WHERE id = ?", (job_id,))
        db.commit()

    login_as(client, "aarav.patel@student.edu", "Seeker@123")
    resp = client.post(
        f"/seeker/jobs/{job_id}/apply",
        data={
            "cover_letter": "Attempting to apply to a closed position should be rejected.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"no longer accepting applications" in resp.data


def test_seeker_profile_update_and_invalid_url(client):
    login_as(client, "aarav.patel@student.edu", "Seeker@123")

    # Invalid URL rejected
    bad_resp = client.post(
        "/seeker/profile",
        data={
            "full_name": "Aarav Patel",
            "resume_url": "not-a-valid-url",
        },
        follow_redirects=True,
    )
    assert bad_resp.status_code == 200
    assert b"Please enter a valid URL" in bad_resp.data

    # Valid update succeeds
    ok_resp = client.post(
        "/seeker/profile",
        data={
            "full_name": "Aarav K. Patel",
            "phone": "+91-9900112233",
            "location": "Bengaluru, India",
            "education": "B.E. CSE",
            "experience": "1.5 Years",
            "skills": "Python, Flask, Pytest, SQLite",
            "resume_url": "https://github.com/aaravpatel-dev",
            "bio": "Updated professional bio.",
        },
        follow_redirects=True,
    )
    assert ok_resp.status_code == 200
    assert b"Your profile has been updated successfully." in ok_resp.data


def test_seeker_withdraw_pending_application(client, app):
    with app.app_context():
        job = get_db().execute(
            "SELECT id FROM jobs WHERE title = ?", ("Backend Cloud & DevOps Engineer",)
        ).fetchone()
        job_id = job["id"]

    login_as(client, "aarav.patel@student.edu", "Seeker@123")
    client.post(
        f"/seeker/jobs/{job_id}/apply",
        data={"cover_letter": "Applying to cloud role to test withdrawal workflow cleanly."},
        follow_redirects=True,
    )

    with app.app_context():
        app_row = get_db().execute(
            "SELECT id FROM applications WHERE job_id = ?", (job_id,)
        ).fetchone()
        app_id = app_row["id"]

    withdraw_resp = client.post(f"/seeker/applications/{app_id}/withdraw", follow_redirects=True)
    assert withdraw_resp.status_code == 200
    assert b"Application withdrawn successfully." in withdraw_resp.data
