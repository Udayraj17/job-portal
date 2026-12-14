"""Flask application factory and entry point for Simple Job Portal."""

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from auth import load_logged_in_user
from config import Config
from db import close_db, init_db
from routes import register_blueprints

csrf = CSRFProtect()


def create_app(config_class=Config, seed_db=True):
    """Create and configure the Flask application instance."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    csrf.init_app(app)
    app.teardown_appcontext(close_db)
    app.before_request(load_logged_in_user)

    register_blueprints(app)
    register_error_handlers(app)
    register_template_helpers(app)

    with app.app_context():
        init_db(seed=seed_db)

    return app


def register_error_handlers(app):
    """Register clean custom error pages for 403, 404, and 500 responses."""

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("errors/500.html"), 500


def register_template_helpers(app):
    """Expose utility filters and helpers to Jinja2 templates."""

    @app.template_filter("split_skills")
    def split_skills(value):
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    @app.template_filter("status_badge")
    def status_badge(status):
        mapping = {
            "Pending": "bg-warning text-dark",
            "Reviewed": "bg-info text-dark",
            "Shortlisted": "bg-primary",
            "Accepted": "bg-success",
            "Rejected": "bg-danger",
            "Active": "bg-success",
            "Closed": "bg-secondary",
        }
        return mapping.get(status, "bg-secondary")


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
