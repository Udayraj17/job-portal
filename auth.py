"""Authentication helpers and role-based access control decorators."""

from functools import wraps
from flask import abort, flash, g, redirect, session, url_for
from db import get_db


def load_logged_in_user():
    """Load the authenticated user from session into flask.g for the current request."""
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        db = get_db()
        g.user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if g.user is None:
            session.clear()


def login_required(view):
    """Redirect unauthenticated visitors to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def role_required(required_role):
    """Ensure the authenticated user holds the specified role ('seeker' or 'employer')."""

    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if g.user is None:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for("auth.login"))
            if g.user["role"] != required_role:
                abort(403)
            return view(*args, **kwargs)

        return wrapped_view

    return decorator
