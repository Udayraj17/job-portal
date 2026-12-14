"""Employer routes: Dashboard, Job CRUD, Applicant Viewing, and Status Updates."""

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from auth import role_required
from db import get_db
from forms import ApplicationStatusForm, JobForm

employer_bp = Blueprint("employer", __name__)


@employer_bp.route("/dashboard")
@role_required("employer")
def dashboard():
    """Render the Employer dashboard with vacancy statistics, posted jobs, and recent applicants."""
    db = get_db()
    employer_id = g.user["id"]

    jobs = db.execute(
        """
        SELECT j.*, COUNT(a.id) AS applicant_count
        FROM jobs j
        LEFT JOIN applications a ON j.id = a.job_id
        WHERE j.employer_id = ?
        GROUP BY j.id
        ORDER BY j.created_at DESC, j.id DESC
        """,
        (employer_id,),
    ).fetchall()

    app_stats_rows = db.execute(
        """
        SELECT a.status, COUNT(*) AS cnt
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE j.employer_id = ?
        GROUP BY a.status
        """,
        (employer_id,),
    ).fetchall()
    app_counts = {row["status"]: row["cnt"] for row in app_stats_rows}

    stats = {
        "total_jobs": len(jobs),
        "active_jobs": sum(1 for j in jobs if j["status"] == "Active"),
        "closed_jobs": sum(1 for j in jobs if j["status"] == "Closed"),
        "total_applications": sum(app_counts.values()),
        "pending_applications": app_counts.get("Pending", 0),
        "shortlisted_applications": app_counts.get("Shortlisted", 0),
        "accepted_applications": app_counts.get("Accepted", 0),
    }

    recent_applications = db.execute(
        """
        SELECT a.*, j.title AS job_title, u.full_name AS applicant_name, u.email AS applicant_email
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        JOIN users u ON a.seeker_id = u.id
        WHERE j.employer_id = ?
        ORDER BY a.applied_at DESC, a.id DESC
        LIMIT 6
        """,
        (employer_id,),
    ).fetchall()

    return render_template(
        "employer/dashboard.html",
        stats=stats,
        jobs=jobs,
        recent_applications=recent_applications,
    )


@employer_bp.route("/jobs/new", methods=["GET", "POST"])
@role_required("employer")
def create_job():
    """Post a new job vacancy."""
    form = JobForm()
    if request.method == "GET":
        if g.user["company_name"]:
            form.company_name.data = g.user["company_name"]
        if g.user["location"]:
            form.location.data = g.user["location"]

    if form.validate_on_submit():
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO jobs (
                employer_id, title, company_name, location, job_type, category,
                salary_range, experience_level, skills_required, description,
                requirements, deadline, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                g.user["id"],
                form.title.data.strip(),
                form.company_name.data.strip(),
                form.location.data.strip(),
                form.job_type.data,
                form.category.data,
                form.salary_range.data.strip(),
                form.experience_level.data,
                form.skills_required.data.strip(),
                form.description.data.strip(),
                form.requirements.data.strip(),
                (form.deadline.data or "").strip(),
                form.status.data,
            ),
        )
        db.commit()
        flash(f"Job vacancy '{form.title.data.strip()}' posted successfully!", "success")
        return redirect(url_for("public.job_detail", job_id=cursor.lastrowid))

    return render_template("employer/job_form.html", form=form, mode="create", job=None)


@employer_bp.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@role_required("employer")
def edit_job(job_id):
    """Edit an existing job vacancy owned by the logged-in employer."""
    db = get_db()
    job = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if job is None:
        abort(404)
    if job["employer_id"] != g.user["id"]:
        abort(403)

    form = JobForm(obj=job)
    if form.validate_on_submit():
        db.execute(
            """
            UPDATE jobs
            SET title = ?, company_name = ?, location = ?, job_type = ?, category = ?,
                salary_range = ?, experience_level = ?, skills_required = ?,
                description = ?, requirements = ?, deadline = ?, status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                form.title.data.strip(),
                form.company_name.data.strip(),
                form.location.data.strip(),
                form.job_type.data,
                form.category.data,
                form.salary_range.data.strip(),
                form.experience_level.data,
                form.skills_required.data.strip(),
                form.description.data.strip(),
                form.requirements.data.strip(),
                (form.deadline.data or "").strip(),
                form.status.data,
                job_id,
            ),
        )
        db.commit()
        flash(f"Job vacancy '{form.title.data.strip()}' updated successfully.", "success")
        return redirect(url_for("employer.dashboard"))

    return render_template("employer/job_form.html", form=form, mode="edit", job=job)


@employer_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@role_required("employer")
def delete_job(job_id):
    """Delete an existing job vacancy owned by the logged-in employer."""
    db = get_db()
    job = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if job is None:
        abort(404)
    if job["employer_id"] != g.user["id"]:
        abort(403)

    db.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    db.commit()
    flash(f"Job vacancy '{job['title']}' and its applications were deleted.", "info")
    return redirect(url_for("employer.dashboard"))


@employer_bp.route("/jobs/<int:job_id>/toggle-status", methods=["POST"])
@role_required("employer")
def toggle_job_status(job_id):
    """Toggle a job vacancy between Active and Closed."""
    db = get_db()
    job = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if job is None:
        abort(404)
    if job["employer_id"] != g.user["id"]:
        abort(403)

    new_status = "Closed" if job["status"] == "Active" else "Active"
    db.execute(
        "UPDATE jobs SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (new_status, job_id),
    )
    db.commit()
    flash(f"Job '{job['title']}' status changed to {new_status}.", "success")
    return redirect(url_for("employer.dashboard"))


@employer_bp.route("/jobs/<int:job_id>/applications")
@role_required("employer")
def job_applicants(job_id):
    """View all applications received for a specific job owned by the employer."""
    db = get_db()
    job = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if job is None:
        abort(404)
    if job["employer_id"] != g.user["id"]:
        abort(403)

    status_filter = request.args.get("status", "").strip()
    query = """
        SELECT a.*, u.full_name AS applicant_name, u.email AS applicant_email,
               u.phone AS applicant_phone, u.location AS applicant_location,
               u.skills AS applicant_skills, u.experience AS applicant_experience
        FROM applications a
        JOIN users u ON a.seeker_id = u.id
        WHERE a.job_id = ?
    """
    params = [job_id]
    if status_filter:
        query += " AND a.status = ?"
        params.append(status_filter)
    query += " ORDER BY a.applied_at DESC, a.id DESC"

    applicants = db.execute(query, params).fetchall()
    return render_template(
        "employer/job_applicants.html",
        job=job,
        applicants=applicants,
        status_filter=status_filter,
    )


@employer_bp.route("/applications")
@role_required("employer")
def all_applications():
    """View all applications across all jobs posted by the current employer."""
    db = get_db()
    employer_id = g.user["id"]
    status_filter = request.args.get("status", "").strip()
    job_filter = request.args.get("job_id", "").strip()

    query = """
        SELECT a.*, j.title AS job_title, j.id AS job_id,
               u.full_name AS applicant_name, u.email AS applicant_email,
               u.location AS applicant_location, u.skills AS applicant_skills
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        JOIN users u ON a.seeker_id = u.id
        WHERE j.employer_id = ?
    """
    params = [employer_id]
    if status_filter:
        query += " AND a.status = ?"
        params.append(status_filter)
    if job_filter and job_filter.isdigit():
        query += " AND j.id = ?"
        params.append(int(job_filter))
    query += " ORDER BY a.applied_at DESC, a.id DESC"

    applications = db.execute(query, params).fetchall()
    employer_jobs = db.execute(
        "SELECT id, title FROM jobs WHERE employer_id = ? ORDER BY created_at DESC",
        (employer_id,),
    ).fetchall()

    return render_template(
        "employer/applications.html",
        applications=applications,
        employer_jobs=employer_jobs,
        status_filter=status_filter,
        job_filter=job_filter,
    )


@employer_bp.route("/applications/<int:app_id>", methods=["GET", "POST"])
@role_required("employer")
def application_detail(app_id):
    """Inspect applicant profile and update application status."""
    db = get_db()
    application = db.execute(
        """
        SELECT a.*,
               j.title AS job_title, j.company_name, j.location AS job_location,
               j.employer_id, j.salary_range AS job_salary,
               u.full_name AS applicant_name, u.email AS applicant_email,
               u.phone AS applicant_phone, u.location AS applicant_location,
               u.skills AS applicant_skills, u.experience AS applicant_experience,
               u.education AS applicant_education, u.bio AS applicant_bio,
               u.resume_url AS applicant_resume_url
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        JOIN users u ON a.seeker_id = u.id
        WHERE a.id = ?
        """,
        (app_id,),
    ).fetchone()

    if application is None:
        abort(404)
    if application["employer_id"] != g.user["id"]:
        abort(403)

    form = ApplicationStatusForm(
        status=application["status"],
        employer_notes=application["employer_notes"],
    )
    if form.validate_on_submit():
        db.execute(
            """
            UPDATE applications
            SET status = ?, employer_notes = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                form.status.data,
                (form.employer_notes.data or "").strip(),
                app_id,
            ),
        )
        db.commit()
        flash(f"Application status updated to '{form.status.data}'.", "success")
        return redirect(url_for("employer.application_detail", app_id=app_id))

    return render_template(
        "employer/application_detail.html",
        application=application,
        form=form,
    )
