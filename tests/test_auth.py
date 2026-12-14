"""Tests for user registration, login, logout, and validation."""

from tests.conftest import login_as


def test_register_seeker_success(client):
    resp = client.post(
        "/register",
        data={
            "full_name": "Kiran Rao",
            "email": "kiran.rao@example.com",
            "role": "seeker",
            "company_name": "",
            "location": "Mysuru",
            "password": "Password123",
            "confirm_password": "Password123",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Welcome, Kiran Rao!" in resp.data
    assert b"Browse Jobs" in resp.data


def test_register_employer_requires_company_name(client):
    resp = client.post(
        "/register",
        data={
            "full_name": "Meera Iyer",
            "email": "meera@company.com",
            "role": "employer",
            "company_name": "",
            "location": "Chennai",
            "password": "Password123",
            "confirm_password": "Password123",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Company name is required for employer accounts." in resp.data


def test_register_duplicate_email_rejected(client):
    resp = client.post(
        "/register",
        data={
            "full_name": "Duplicate User",
            "email": "aarav.patel@student.edu",
            "role": "seeker",
            "company_name": "",
            "location": "Bengaluru",
            "password": "Password123",
            "confirm_password": "Password123",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"An account with this email address already exists." in resp.data


def test_register_invalid_form_submissions(client):
    resp = client.post(
        "/register",
        data={
            "full_name": "A",
            "email": "not-an-email",
            "role": "seeker",
            "password": "123",
            "confirm_password": "456",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Passwords must match." in resp.data
    assert b"Invalid email address." in resp.data


def test_login_logout_flow(client):
    # Invalid password
    bad_resp = login_as(client, "aarav.patel@student.edu", "WrongPass")
    assert bad_resp.status_code == 200
    assert b"Invalid email address or password" in bad_resp.data

    # Valid seeker login
    ok_resp = login_as(client, "aarav.patel@student.edu", "Seeker@123")
    assert ok_resp.status_code == 200
    assert b"Welcome back, Aarav Patel!" in ok_resp.data

    # Logout
    logout_resp = client.post("/logout", follow_redirects=True)
    assert logout_resp.status_code == 200
    assert b"You have been logged out successfully." in logout_resp.data
