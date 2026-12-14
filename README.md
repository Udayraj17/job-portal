# CareerConnect – Simple Job Portal
### SEPM AAT-2 – Topic 51

A complete full-stack **Simple Job Portal** web application built with **Python Flask**, **SQLite**, **Bootstrap 5**, **HTML5**, **CSS3**, and **JavaScript**. Designed with a clean **Navy Blue & White** theme, role-based dashboards for **Job Seekers** and **Employers**, full CRUD workflows, duplicate application prevention, and automated `pytest` coverage.

---

## Features

### Public Pages
- **Home (`/`)**: Hero search bar, live portal statistics, popular categories, featured job cards, and workflow overview.
- **Browse Jobs (`/jobs`)**: Keyword search (`title`, `company`, `skills`, `description`), filters (`location`, `job_type`, `category`, `experience`), and pagination.
- **Job Details (`/jobs/<id>`)**: Full job description, requirements, skills tags, company sidebar, and inline application form.
- **About (`/about`)** & **Contact (`/contact`)**: Platform overview and persistent inquiry submission stored in SQLite.
- **Register (`/register`)** & **Login (`/login`)**: Role-based registration (`Job Seeker` / `Employer`) with Werkzeug password hashing and CSRF protection.

### Job Seeker Dashboard (`/seeker/dashboard`)
- Live application statistics (`Total`, `Pending/Reviewed`, `Shortlisted`, `Accepted`).
- **Profile Management (`/seeker/profile`)**: Update contact details, education, experience, comma-separated skills, resume URL, and bio.
- **Apply & Track (`/seeker/applications`)**: Submit applications with duplicate prevention (`UNIQUE(job_id, seeker_id)`), view employer feedback notes, filter by status, and withdraw pending applications.

### Employer Dashboard (`/employer/dashboard`)
- Vacancy & hiring KPIs (`Total Jobs`, `Active/Closed`, `Total Applications`, `Pending Review`, `Shortlisted/Accepted`).
- **Job Vacancy CRUD**: Post new jobs, edit vacancies, toggle `Active`/`Closed` status, and delete vacancies (cascading cleanups).
- **Applicant Review**: Inspect candidate profiles, skills, cover letters, and resume links, and update application status (`Pending`, `Reviewed`, `Shortlisted`, `Accepted`, `Rejected`) with feedback notes.

---

## Tech Stack

- **Backend:** Python 3.13, Flask 3.1.0, Flask-WTF 1.2.2, WTForms 3.2.1, Werkzeug 3.1.3
- **Database:** SQLite 3 (`sqlite3`) with `PRAGMA foreign_keys = ON`
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5.3.3, Bootstrap Icons 1.11.3
- **Testing:** Pytest 8.3.5

---

## Quick Start Instructions

### 1. Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies (if needed)
```powershell
pip install -r requirements.txt
```

### 3. Run Automated Tests
```powershell
python -m pytest -v -p no:cacheprovider
```

### 4. Start the Application
```powershell
python app.py
```
Visit **http://127.0.0.1:5000** in your browser. The SQLite database (`instance/job_portal.db`) is automatically created and seeded on first startup.

---

## Demo Accounts

The login page also includes quick-fill buttons for these pre-seeded accounts:

| Role | Email | Password |
|---|---|---|
| Job Seeker | `aarav.patel@student.edu` | `Seeker@123` |
| Job Seeker | `priya.nair@example.com` | `Seeker@123` |
| Employer (TechNova Solutions) | `hr@technova.in` | `Employer@123` |
| Employer (FinEdge Analytics) | `talent@finedge.in` | `Employer@123` |

---

## Academic Documentation

All SEPM AAT-2 deliverables are available in the `docs/` directory:
- [docs/SEPM_AAT2_Documentation.md](docs/SEPM_AAT2_Documentation.md) — Complete academic report (Problem Statement, Objectives, Architecture, Requirements, Diagrams, Implementation, Conclusion, References)
- [docs/diagrams.md](docs/diagrams.md) — Use Case, Activity, ER, and System Architecture Mermaid diagrams
- [docs/test_cases_and_results.md](docs/test_cases_and_results.md) — Test case matrix and observed pytest results
- [docs/ppt_content.md](docs/ppt_content.md) — Slide-by-slide PPT presentation content
- [docs/viva_qa.md](docs/viva_qa.md) — Viva questions and model answers


hi, uday 
