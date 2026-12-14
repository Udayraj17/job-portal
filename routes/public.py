"""Public routes: Home, About, Contact, Browse Jobs, and Job Details."""

import math
from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for
from db import get_db
from forms import ApplicationForm, ContactForm

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    """Render the public landing page with live stats, categories, and featured jobs."""
    db = get_db()
    featured_jobs = db.execute(
        """
        SELECT j.*, u.full_name AS employer_name
        FROM jobs j
        JOIN users u ON j.employer_id = u.id
        WHERE j.status = 'Active'
        ORDER BY j.created_at DESC, j.id DESC
        LIMIT 6
        """
    ).fetchall()

    stats = {
        "active_jobs": db.execute("SELECT COUNT(*) AS cnt FROM jobs WHERE status = 'Active'").fetchone()["cnt"],
        "companies": db.execute(
            "SELECT COUNT(DISTINCT company_name) AS cnt FROM jobs WHERE status = 'Active'"
        ).fetchone()["cnt"],
        "seekers": db.execute("SELECT COUNT(*) AS cnt FROM users WHERE role = 'seeker'").fetchone()["cnt"],
        "applications": db.execute("SELECT COUNT(*) AS cnt FROM applications").fetchone()["cnt"],
    }

    categories = db.execute(
        """
        SELECT category, COUNT(*) AS job_count
        FROM jobs
        WHERE status = 'Active'
        GROUP BY category
        ORDER BY job_count DESC, category ASC
        LIMIT 8
        """
    ).fetchall()

    return render_template(
        "public/home.html",
        featured_jobs=featured_jobs,
        stats=stats,
        categories=categories,
    )


@public_bp.route("/about")
def about():
    """Render the About page explaining the platform."""
    return render_template("public/about.html")


@public_bp.route("/contact", methods=["GET", "POST"])
def contact():
    """Render and process the Contact Us inquiry form."""
    form = ContactForm()
    if g.user and request.method == "GET":
        form.name.data = g.user["full_name"]
        form.email.data = g.user["email"]

    if form.validate_on_submit():
        db = get_db()
        db.execute(
            """
            INSERT INTO contact_messages (name, email, subject, message)
            VALUES (?, ?, ?, ?)
            """,
            (
                form.name.data.strip(),
                form.email.data.strip().lower(),
                form.subject.data.strip(),
                form.message.data.strip(),
            ),
        )
        db.commit()
        flash("Thank you for reaching out! Your message has been recorded and our team will respond shortly.", "success")
        return redirect(url_for("public.contact"))

    return render_template("public/contact.html", form=form)


@public_bp.route("/jobs")
def browse_jobs():
    """Search, filter, and paginate active job postings."""
    db = get_db()
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    job_type = request.args.get("job_type", "").strip()
    category = request.args.get("category", "").strip()
    experience = request.args.get("experience", "").strip()
    page = max(1, request.args.get("page", 1, type=int) or 1)
    per_page = current_app.config.get("JOBS_PER_PAGE", 9)

    conditions = ["j.status = 'Active'"]
    params = []

    if q:
        like_q = f"%{q}%"
        conditions.append(
            "(j.title LIKE ? OR j.company_name LIKE ? OR j.skills_required LIKE ? OR j.description LIKE ? OR j.location LIKE ?)"
        )
        params.extend([like_q, like_q, like_q, like_q, like_q])

    if location:
        conditions.append("j.location LIKE ?")
        params.append(f"%{location}%")

    if job_type:
        conditions.append("j.job_type = ?")
        params.append(job_type)

    if category:
        conditions.append("j.category = ?")
        params.append(category)

    if experience:
        conditions.append("j.experience_level = ?")
        params.append(experience)

    where_clause = " AND ".join(conditions)

    total_jobs = db.execute(
        f"SELECT COUNT(*) AS cnt FROM jobs j WHERE {where_clause}",
        params,
    ).fetchone()["cnt"]

    total_pages = max(1, math.ceil(total_jobs / per_page))
    if page > total_pages:
        page = total_pages
    offset = (page - 1) * per_page

    jobs = db.execute(
        f"""
        SELECT j.*, u.full_name AS employer_name
        FROM jobs j
        JOIN users u ON j.employer_id = u.id
        WHERE {where_clause}
        ORDER BY j.created_at DESC, j.id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset],
    ).fetchall()

    filter_options = {
        "locations": [
            r["location"]
            for r in db.execute(
                "SELECT DISTINCT location FROM jobs WHERE status = 'Active' ORDER BY location ASC"
            ).fetchall()
        ],
        "categories": [
            r["category"]
            for r in db.execute(
                "SELECT DISTINCT category FROM jobs WHERE status = 'Active' ORDER BY category ASC"
            ).fetchall()
        ],
        "job_types": ["Full-time", "Part-time", "Internship", "Contract", "Remote"],
        "experiences": [
            "Fresher / Student",
            "0-2 Years",
            "1-3 Years",
            "2-4 Years",
            "3-5 Years",
            "5+ Years",
        ],
    }

    applied_job_ids = set()
    if g.user and g.user["role"] == "seeker":
        rows = db.execute(
            "SELECT job_id FROM applications WHERE seeker_id = ?",
            (g.user["id"],),
        ).fetchall()
        applied_job_ids = {r["job_id"] for r in rows}

    return render_template(
        "public/jobs.html",
        jobs=jobs,
        total_jobs=total_jobs,
        page=page,
        total_pages=total_pages,
        filters={
            "q": q,
            "location": location,
            "job_type": job_type,
            "category": category,
            "experience": experience,
        },
        filter_options=filter_options,
        applied_job_ids=applied_job_ids,
    )


@public_bp.route("/jobs/<int:job_id>")
def job_detail(job_id):
    """Display full job vacancy details and application form for seekers."""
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

    existing_application = None
    form = None
    if g.user and g.user["role"] == "seeker":
        existing_application = db.execute(
            "SELECT * FROM applications WHERE job_id = ? AND seeker_id = ?",
            (job_id, g.user["id"]),
        ).fetchone()
        if existing_application is None and job["status"] == "Active":
            form = ApplicationForm()
            if not form.resume_link.data and g.user["resume_url"]:
                form.resume_link.data = g.user["resume_url"]

    related_jobs = db.execute(
        """
        SELECT * FROM jobs
        WHERE status = 'Active' AND category = ? AND id != ?
        ORDER BY created_at DESC
        LIMIT 3
        """,
        (job["category"], job_id),
    ).fetchall()

    return render_template(
        "public/job_detail.html",
        job=job,
        existing_application=existing_application,
        form=form,
        related_jobs=related_jobs,
    )
