"""Blueprint registration package for Simple Job Portal."""

from routes.public import public_bp
from routes.auth_routes import auth_bp
from routes.seeker import seeker_bp
from routes.employer import employer_bp


def register_blueprints(app):
    """Register all route blueprints onto the Flask application."""
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(seeker_bp, url_prefix="/seeker")
    app.register_blueprint(employer_bp, url_prefix="/employer")
