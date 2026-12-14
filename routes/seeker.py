"""Job Seeker routes: Dashboard, Profile, Job Application, and Application Tracking."""

import sqlite3
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from auth import role_required
from db import get_db
from forms import ApplicationForm, SeekerProfileForm

seeker_bp = Blueprint("seeker", __name__)


@seeker_bp.route("/dashboard")
@role_required("seeker")
def dashboard():
    """Render the Job Seeker dashboard with application stats and recommended jobs."""
    db = get_db()
    seeker_id = g.user["id"]

    status_rows = db.execute(
        """
        SELECT status, COUNT(*) AS cnt
        FROM applications
        WHERE seeker_id = ?
        GROUP BY status
        """,
        (seeker_id,),
    ).fetchall()
    counts = {row["status"]: row["cnt"] for row in status_rows}

    stats = {
        "total": sum(counts.values()),
        "pending": counts.get("Pending", 0),
        "reviewed": counts.get("Reviewed", 0),
        "shortlisted": counts.get("Shortlisted", 0),
        "accepted": counts.get("Accepted", 0),
        "rejected": counts.get("Rejected", 0),
    }

    recent_applications = db.execute(
        """
        SELECT a.*, j.title AS job_title, j.company_name, j.location AS job_location, j.job_type
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE a.seeker_id = ?
        ORDER BY a.applied_at DESC, a.id DESC
        LIMIT 5
        """,
        (seeker_id,),
    ).fetchall()

    recommended_jobs = db.execute(
        """
        SELECT j.*
        FROM jobs j
        WHERE j.status = 'Active'
          AND j.id NOT IN (SELECT job_id FROM applications WHERE seeker_id = ?)
        ORDER BY j.created_at DESC, j.id DESC
        LIMIT 4
        """,
        (seeker_id,),
    ).fetchall()

    return render_template(
        "seeker/dashboard.html",
        stats=stats,
        recent_applications=recent_applications,
        recommended_jobs=recommended_jobs,
    )


@seeker_bp.route("/profile", methods=["GET", "POST"])
@role_required("seeker")
def profile():
    """View and update the authenticated job seeker's profile."""
    form = SeekerProfileForm(obj=g.user)
    if form.validate_on_submit():
        db = get_db()
        db.execute(
            """
            UPDATE users
            SET full_name = ?, phone = ?, location = ?, education = ?,
                experience = ?, skills = ?, resume_url = ?, bio = ?
            WHERE id = ?
            """,
            (
                form.full_name.data.strip(),
                (form.phone.data or "").strip(),
                (form.location.data or "").strip(),
                (form.education.data or "").strip(),
                (form.experience.data or "").strip(),
                (form.skills.data or "").strip(),
                (form.resume_url.data or "").strip(),
                (form.bio.data or "").strip(),
                g.user["id"],
            ),
        )
        db.commit()
        flash("Your profile has been updated successfully.", "success")
        return redirect(url_for("seeker.profile"))

    return render_template("seeker/profile.html", form=form)


@seeker_bp.route("/applications")
@role_required("seeker")
def applications():
    """List all applications submitted by the current job seeker."""
    db = get_db()
    status_filter = request.args.get("status", "").strip()

    query = """
        SELECT a.*, j.title AS job_title, j.company_name, j.location AS job_location,
               j.job_type, j.salary_range, j.status AS job_status
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE a.seeker_id = ?
    """
    params = [g.user["id"]]
    if status_filter:
        query += " AND a.status = ?"
        params.append(status_filter)
    query += " ORDER BY a.applied_at DESC, a.id DESC"

    my_applications = db.execute(query, params).fetchall()
    return render_template(
        "seeker/applications.html",
        applications=my_applications,
        status_filter=status_filter,
    )


@seeker_bp.route("/jobs/<int:job_id>/apply", methods=["POST"])
@role_required("seeker")
def apply_job(job_id):
    """Submit a job application for a specific active job vacancy."""
    db = get_db()
    job = db.execute(
        """
        SELECT j.*, u.full_name AS employer_name, u.company_website, u.bio AS employer_bio, u.email AS employer_email
        FROM jobs j
        JOIN users u ON j.employer_id = u.id
        WHERE j.id = ?
        """,
        (job_id,),
    ).fetchone()

    if job is None:
        abort(404)

    if job["status"] != "Active":
        flash("This job vacancy is currently closed and no longer accepting applications.", "danger")
        return redirect(url_for("public.job_detail", job_id=job_id))

    existing = db.execute(
        "SELECT id FROM applications WHERE job_id = ? AND seeker_id = ?",
        (job_id, g.user["id"]),
    ).fetchone()
    if existing is not None:
        flash("You have already applied for this job.", "warning")
        return redirect(url_for("public.job_detail", job_id=job_id))

    form = ApplicationForm()
    if form.validate_on_submit():
        try:
            db.execute(
                """
                INSERT INTO applications (job_id, seeker_id, cover_letter, resume_link, expected_salary)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    g.user["id"],
                    form.cover_letter.data.strip(),
                    (form.resume_link.data or "").strip(),
                    (form.expected_salary.data or "").strip(),
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("You have already applied for this job.", "warning")
            return redirect(url_for("public.job_detail", job_id=job_id))

        flash(f"Application submitted successfully for '{job['title']}'!", "success")
        return redirect(url_for("seeker.applications"))

    related_jobs = db.execute(
        """
        SELECT * FROM jobs
        WHERE status = 'Active' AND category = ? AND id != ?
        ORDER BY created_at DESC
        LIMIT 3
        """,
        (job["category"], job_id),
    ).fetchall()

    flash("Please fix the validation errors in your application form.", "danger")
    return render_template(
        "public/job_detail.html",
        job=job,
        existing_application=None,
        form=form,
        related_jobs=related_jobs,
    )


@seeker_bp.route("/applications/<int:app_id>/withdraw", methods=["POST"])
@role_required("seeker")
def withdraw_application(app_id):
    """Allow a seeker to withdraw an application that has not been finalized."""
    db = get_db()
    application = db.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
    if application is None:
        abort(404)
    if application["seeker_id"] != g.user["id"]:
        abort(403)
    if application["status"] in ("Accepted", "Rejected"):
        flash("Finalized applications cannot be withdrawn.", "warning")
        return redirect(url_for("seeker.applications"))

    db.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    db.commit()
    flash("Application withdrawn successfully.", "info")
    return redirect(url_for("seeker.applications"))
