"""Authentication routes: Register, Login, and Logout."""

import sqlite3
from flask import Blueprint, flash, g, redirect, render_template, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_db
from forms import LoginForm, RegisterForm

auth_bp = Blueprint("auth", __name__)


def _dashboard_for_role(role):
    """Return the dashboard endpoint path for a given user role."""
    if role == "employer":
        return url_for("employer.dashboard")
    return url_for("seeker.dashboard")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Register a new Job Seeker or Employer account."""
    if g.user is not None:
        return redirect(_dashboard_for_role(g.user["role"]))

    form = RegisterForm()
    if form.validate_on_submit():
        db = get_db()
        email = form.email.data.strip().lower()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing is not None:
            form.email.errors.append("An account with this email address already exists.")
        else:
            password_hash = generate_password_hash(form.password.data)
            company_name = form.company_name.data.strip() if form.role.data == "employer" else ""
            try:
                cursor = db.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash, role, company_name, location)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        form.full_name.data.strip(),
                        email,
                        password_hash,
                        form.role.data,
                        company_name,
                        (form.location.data or "").strip(),
                    ),
                )
                db.commit()
            except sqlite3.IntegrityError:
                form.email.errors.append("An account with this email address already exists.")
                return render_template("auth/register.html", form=form)

            session.clear()
            session["user_id"] = cursor.lastrowid
            session["role"] = form.role.data
            flash(f"Welcome, {form.full_name.data.strip()}! Your account has been created.", "success")
            return redirect(_dashboard_for_role(form.role.data))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate an existing user and create a session."""
    if g.user is not None:
        return redirect(_dashboard_for_role(g.user["role"]))

    form = LoginForm()
    if form.validate_on_submit():
        db = get_db()
        email = form.email.data.strip().lower()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], form.password.data):
            flash("Invalid email address or password. Please try again.", "danger")
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(_dashboard_for_role(user["role"]))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    """Log out the current user and clear session data."""
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("public.home"))
