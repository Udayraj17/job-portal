"""Tests for job CRUD operations, searching, filtering, and persistence."""

from app import create_app
from config import TestConfig
from db import get_db
from tests.conftest import login_as


def test_employer_create_edit_toggle_delete_job(client, app):
    login_as(client, "hr@technova.in", "Employer@123")

    # Create job
    create_resp = client.post(
        "/employer/jobs/new",
        data={
            "title": "Senior Flask Architect",
            "company_name": "TechNova Solutions",
            "location": "Bengaluru, India",
            "job_type": "Full-time",
            "category": "Software Development",
            "salary_range": "18 LPA - 24 LPA",
            "experience_level": "3-5 Years",
            "skills_required": "Python, Flask, SQL, Architecture",
            "deadline": "2027-06-30",
            "status": "Active",
            "description": "Lead the architecture and implementation of scalable Flask microservices.",
            "requirements": "3+ years of Python backend development and database design.",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert b"Senior Flask Architect" in create_resp.data

    with app.app_context():
        job = get_db().execute(
            "SELECT * FROM jobs WHERE title = ?", ("Senior Flask Architect",)
        ).fetchone()
        assert job is not None
        job_id = job["id"]

    # Edit job
    edit_resp = client.post(
        f"/employer/jobs/{job_id}/edit",
        data={
            "title": "Principal Flask Architect",
            "company_name": "TechNova Solutions",
            "location": "Remote",
            "job_type": "Remote",
            "category": "Software Development",
            "salary_range": "22 LPA - 28 LPA",
            "experience_level": "5+ Years",
            "skills_required": "Python, Flask, SQLite, Docker",
            "deadline": "2027-07-15",
            "status": "Active",
            "description": "Updated description for leading cloud-native Python microservices.",
            "requirements": "5+ years in Python backend engineering and distributed systems.",
        },
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    assert b"Principal Flask Architect" in edit_resp.data

    # Toggle status Active -> Closed
    toggle_resp = client.post(f"/employer/jobs/{job_id}/toggle-status", follow_redirects=True)
    assert toggle_resp.status_code == 200
    assert b"status changed to Closed" in toggle_resp.data

    # Delete job
    del_resp = client.post(f"/employer/jobs/{job_id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    assert b"were deleted" in del_resp.data

    with app.app_context():
        deleted = get_db().execute("SELECT id FROM jobs WHERE id = ?", (job_id,)).fetchone()
        assert deleted is None


def test_job_search_and_filters(client):
    # Search by keyword
    resp_q = client.get("/jobs?q=Flask")
    assert resp_q.status_code == 200
    assert b"Junior Python &amp; Flask Developer" in resp_q.data

    # Filter by job_type
    resp_type = client.get("/jobs?job_type=Internship")
    assert resp_type.status_code == 200
    assert b"Software Engineering Intern" in resp_type.data
    assert b"Data Analyst - Fintech Risk" not in resp_type.data

    # Filter by location
    resp_loc = client.get("/jobs?location=Mumbai")
    assert resp_loc.status_code == 200
    assert b"Data Analyst - Fintech Risk" in resp_loc.data

    # Empty search result
    resp_empty = client.get("/jobs?q=NonExistentQuantumJobXYZ")
    assert resp_empty.status_code == 200
    assert b"No Matching Jobs Found" in resp_empty.data


def test_invalid_job_form_rejected(client):
    login_as(client, "hr@technova.in", "Employer@123")
    resp = client.post(
        "/employer/jobs/new",
        data={
            "title": "AB",
            "company_name": "",
            "location": "",
            "job_type": "Full-time",
            "category": "Software Development",
            "salary_range": "",
            "experience_level": "0-2 Years",
            "skills_required": "",
            "status": "Active",
            "description": "Too short",
            "requirements": "Short",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Field must be between 3 and 120 characters long." in resp.data
    assert b"Field must be between 20 and 4000 characters long." in resp.data
    assert b"This field is required." in resp.data


def test_database_persistence_across_app_restart(db_path):
    """Verify data written in one app lifecycle persists in a fresh app instance."""

    class RestartTestConfig(TestConfig):
        DATABASE_PATH = db_path

    app1 = create_app(config_class=RestartTestConfig, seed_db=True)
    client1 = app1.test_client()
    login_as(client1, "hr@technova.in", "Employer@123")
    client1.post(
        "/employer/jobs/new",
        data={
            "title": "Persistent Systems Engineer",
            "company_name": "TechNova Solutions",
            "location": "Bengaluru",
            "job_type": "Full-time",
            "category": "Software Development",
            "salary_range": "10 LPA",
            "experience_level": "1-3 Years",
            "skills_required": "Python, SQLite",
            "status": "Active",
            "description": "Verify that records persist in SQLite across application restarts.",
            "requirements": "Experience with relational databases and Python web services.",
        },
        follow_redirects=True,
    )

    # Simulate application restart pointing to same SQLite file
    app2 = create_app(config_class=RestartTestConfig, seed_db=True)
    client2 = app2.test_client()
    resp = client2.get("/jobs?q=Persistent")
    assert resp.status_code == 200
    assert b"Persistent Systems Engineer" in resp.data
