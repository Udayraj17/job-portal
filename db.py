"""SQLite database connection management, schema creation, and seed data."""

import os
import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('seeker', 'employer')),
    company_name TEXT NOT NULL DEFAULT '',
    company_website TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL DEFAULT '',
    skills TEXT NOT NULL DEFAULT '',
    experience TEXT NOT NULL DEFAULT '',
    education TEXT NOT NULL DEFAULT '',
    bio TEXT NOT NULL DEFAULT '',
    resume_url TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employer_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    company_name TEXT NOT NULL,
    location TEXT NOT NULL,
    job_type TEXT NOT NULL CHECK(job_type IN ('Full-time', 'Part-time', 'Internship', 'Contract', 'Remote')),
    category TEXT NOT NULL,
    salary_range TEXT NOT NULL,
    experience_level TEXT NOT NULL,
    skills_required TEXT NOT NULL,
    description TEXT NOT NULL,
    requirements TEXT NOT NULL,
    deadline TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active', 'Closed')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employer_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    seeker_id INTEGER NOT NULL,
    cover_letter TEXT NOT NULL,
    resume_link TEXT NOT NULL DEFAULT '',
    expected_salary TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending', 'Reviewed', 'Shortlisted', 'Accepted', 'Rejected')),
    employer_notes TEXT NOT NULL DEFAULT '',
    applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (seeker_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(job_id, seeker_id)
);

CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_jobs_employer ON jobs(employer_id);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_applications_job ON applications(job_id);
CREATE INDEX IF NOT EXISTS idx_applications_seeker ON applications(seeker_id);
"""


def get_db():
    """Return a per-request SQLite connection with row factory and foreign keys enabled."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(e=None):
    """Close the SQLite connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(seed=True):
    """Initialize database tables and optionally insert initial sample records."""
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()
    if seed:
        seed_sample_data(db)


def seed_sample_data(db):
    """Populate realistic sample users, jobs, and applications if database is empty."""
    existing_users = db.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
    if existing_users > 0:
        return

    employers = [
        (
            "Ananya Sharma",
            "hr@technova.in",
            generate_password_hash("Employer@123"),
            "employer",
            "TechNova Solutions",
            "https://technova.example.com",
            "+91-9845012345",
            "Bengaluru, India",
            "",
            "",
            "",
            "Leading cloud-native software engineering and enterprise AI consultancy.",
            "",
        ),
        (
            "Rohan Mehta",
            "talent@finedge.in",
            generate_password_hash("Employer@123"),
            "employer",
            "FinEdge Analytics",
            "https://finedge.example.com",
            "+91-9820054321",
            "Mumbai, India",
            "",
            "",
            "",
            "Data-driven fintech startup building real-time risk and payments infrastructure.",
            "",
        ),
    ]

    seekers = [
        (
            "Aarav Patel",
            "aarav.patel@student.edu",
            generate_password_hash("Seeker@123"),
            "seeker",
            "",
            "",
            "+91-9900112233",
            "Bengaluru, India",
            "Python, Flask, SQL, HTML5, CSS3, JavaScript, Git",
            "1 year (Academic & Internship Projects)",
            "B.E. in Computer Science & Engineering",
            "Final-year CS undergraduate passionate about backend systems, web apps, and clean APIs.",
            "https://github.com/aaravpatel-dev",
        ),
        (
            "Priya Nair",
            "priya.nair@example.com",
            generate_password_hash("Seeker@123"),
            "seeker",
            "",
            "",
            "+91-9740098765",
            "Hyderabad, India",
            "Python, Pandas, SQL, Power BI, Machine Learning",
            "2 years",
            "M.Sc. in Data Science",
            "Analytical problem solver experienced in predictive modeling and BI dashboards.",
            "https://linkedin.com/in/priyanair-ds",
        ),
    ]

    for emp in employers:
        db.execute(
            """
            INSERT INTO users (
                full_name, email, password_hash, role, company_name, company_website,
                phone, location, skills, experience, education, bio, resume_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            emp,
        )

    for skr in seekers:
        db.execute(
            """
            INSERT INTO users (
                full_name, email, password_hash, role, company_name, company_website,
                phone, location, skills, experience, education, bio, resume_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            skr,
        )

    emp1_id = db.execute("SELECT id FROM users WHERE email = ?", ("hr@technova.in",)).fetchone()["id"]
    emp2_id = db.execute("SELECT id FROM users WHERE email = ?", ("talent@finedge.in",)).fetchone()["id"]
    seeker1_id = db.execute("SELECT id FROM users WHERE email = ?", ("aarav.patel@student.edu",)).fetchone()["id"]
    seeker2_id = db.execute("SELECT id FROM users WHERE email = ?", ("priya.nair@example.com",)).fetchone()["id"]

    sample_jobs = [
        (
            emp1_id,
            "Junior Python & Flask Developer",
            "TechNova Solutions",
            "Bengaluru, India",
            "Full-time",
            "Software Development",
            "₹6,00,000 - ₹9,00,000 / year",
            "0-2 Years",
            "Python, Flask, SQLite, REST APIs, HTML5, CSS3",
            "Join our core web engineering team to design, build, and maintain scalable Flask web applications and internal microservices. You will collaborate closely with product designers and senior engineers across the full SDLC.",
            "Bachelor's degree in CS/IT or equivalent; strong foundation in Python and relational databases; familiarity with Git and Bootstrap 5.",
            "2027-03-31",
            "Active",
        ),
        (
            emp1_id,
            "Frontend UI/UX Engineer",
            "TechNova Solutions",
            "Remote",
            "Remote",
            "Design & UI/UX",
            "₹7,50,000 - ₹11,00,000 / year",
            "1-3 Years",
            "HTML5, CSS3, JavaScript, Bootstrap, Figma, Accessibility",
            "Craft intuitive, responsive, and accessible web interfaces for enterprise SaaS clients. You will translate design systems into clean semantic markup and interactive client-side components.",
            "Proven portfolio of responsive web applications; mastery of CSS Grid/Flexbox and modern JavaScript.",
            "2027-04-15",
            "Active",
        ),
        (
            emp1_id,
            "Software Engineering Intern",
            "TechNova Solutions",
            "Bengaluru, India",
            "Internship",
            "Software Development",
            "₹25,000 / month",
            "Fresher / Student",
            "Python, SQL, Data Structures, Web Fundamentals",
            "A 6-month structured internship where you will build production features under mentorship, write automated pytest unit tests, and participate in agile sprint reviews.",
            "Currently pursuing B.E./B.Tech/MCA in Computer Science or related field with strong problem-solving skills.",
            "2027-02-28",
            "Active",
        ),
        (
            emp2_id,
            "Data Analyst - Fintech Risk",
            "FinEdge Analytics",
            "Mumbai, India",
            "Full-time",
            "Data & Analytics",
            "₹8,00,000 - ₹12,50,000 / year",
            "1-3 Years",
            "SQL, Python, Pandas, Data Visualization, Statistics",
            "Analyze transaction patterns, build fraud-detection KPI dashboards, and partner with risk strategists to optimize real-time scoring models.",
            "Strong SQL querying proficiency, Python data stack experience, and clear business communication skills.",
            "2027-03-20",
            "Active",
        ),
        (
            emp2_id,
            "Backend Cloud & DevOps Engineer",
            "FinEdge Analytics",
            "Pune, India",
            "Full-time",
            "Cloud & DevOps",
            "₹12,00,000 - ₹18,00,000 / year",
            "3-5 Years",
            "Linux, Docker, CI/CD, Python, AWS, PostgreSQL",
            "Automate deployment pipelines, strengthen system observability, and ensure high availability for mission-critical payment APIs.",
            "Hands-on experience with containerization, automated testing pipelines, and database administration.",
            "2027-04-10",
            "Active",
        ),
        (
            emp2_id,
            "Technical Content & QA Specialist",
            "FinEdge Analytics",
            "Remote",
            "Part-time",
            "Quality Assurance",
            "₹35,000 - ₹50,000 / month",
            "1-2 Years",
            "Manual Testing, Pytest, API Documentation, Markdown",
            "Write comprehensive test plans, validate release candidates, and maintain developer-facing API documentation.",
            "Attention to detail, experience writing structured test cases, and comfort with REST tools.",
            "2027-03-15",
            "Active",
        ),
        (
            emp1_id,
            "Full-Stack Web Consultant",
            "TechNova Solutions",
            "Hyderabad, India",
            "Contract",
            "Software Development",
            "₹90,000 - ₹1,20,000 / month",
            "2-4 Years",
            "Python, Flask, JavaScript, SQL, Bootstrap",
            "6-month contract role delivering an end-to-end client recruitment portal with role-based access control and reporting dashboards.",
            "Demonstrated delivery of end-to-end web systems with secure authentication and automated testing.",
            "2027-04-30",
            "Active",
        ),
        (
            emp2_id,
            "Product Management Associate",
            "FinEdge Analytics",
            "Mumbai, India",
            "Full-time",
            "Product & Management",
            "₹9,00,000 - ₹13,00,000 / year",
            "1-2 Years",
            "Product Strategy, Wireframing, SQL, Agile Scrum",
            "Work alongside engineering and design leads to define product roadmaps, gather user feedback, and track feature adoption metrics.",
            "Strong analytical mindset, familiarity with SDLC methodologies, and excellent stakeholder communication.",
            "2027-05-01",
            "Active",
        ),
    ]

    for job in sample_jobs:
        db.execute(
            """
            INSERT INTO jobs (
                employer_id, title, company_name, location, job_type, category,
                salary_range, experience_level, skills_required, description,
                requirements, deadline, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            job,
        )

    job_intern = db.execute("SELECT id FROM jobs WHERE title = ?", ("Software Engineering Intern",)).fetchone()["id"]
    job_data = db.execute("SELECT id FROM jobs WHERE title = ?", ("Data Analyst - Fintech Risk",)).fetchone()["id"]

    db.execute(
        """
        INSERT INTO applications (job_id, seeker_id, cover_letter, resume_link, expected_salary, status, employer_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job_intern,
            seeker1_id,
            "I am a final-year CS student with hands-on experience building Flask and SQLite applications. I would love to contribute to TechNova's engineering sprints.",
            "https://github.com/aaravpatel-dev",
            "₹25,000 / month",
            "Shortlisted",
            "Strong academic project portfolio. Scheduling technical interview.",
        ),
    )

    db.execute(
        """
        INSERT INTO applications (job_id, seeker_id, cover_letter, resume_link, expected_salary, status, employer_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job_data,
            seeker2_id,
            "With 2 years of experience in SQL and Python analytics, I have built real-time reporting pipelines that reduced manual review time by 40%.",
            "https://linkedin.com/in/priyanair-ds",
            "₹10,50,000 / year",
            "Pending",
            "",
        ),
    )

    db.commit()
