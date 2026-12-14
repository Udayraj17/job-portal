# SEPM AAT-2 Project Documentation
## Topic 51: Simple Job Portal (`CareerConnect`)

---

## 1. Problem Statement

Traditional recruitment workflows for small-to-medium organizations, campus placements, and growing startups frequently rely on scattered job boards, manual email attachments, and disconnected spreadsheets. This creates significant inefficiencies for both parties:
- **Job Seekers** struggle to discover relevant openings filtered by skills or location, lack a unified profile to reuse across applications, and receive little to no visibility into whether their application is pending, shortlisted, or rejected.
- **Employers** receive unstructured emails, struggle to prevent duplicate submissions from the same candidate, lack centralized candidate notes, and spend excessive time manually updating hiring statuses.

**CareerConnect (Simple Job Portal)** solves these challenges by providing a unified, role-based web application powered by Python Flask and SQLite, enabling structured job discovery, validated application submission, duplicate prevention, and transparent end-to-end status tracking.

---

## 2. Objectives

1. Design and develop a complete, responsive web portal with distinct public views, a **Job Seeker Dashboard**, and an **Employer Dashboard**.
2. Implement secure authentication using **Werkzeug password hashing** (`generate_password_hash` / `check_password_hash`), HTTP-only sessions, and **Flask-WTF CSRF protection**.
3. Enforce strict **role-based authorization** (`seeker` vs `employer`) and resource-ownership verification so employers can only manage their own vacancies and applicants.
4. Build a normalized **SQLite** relational database (`users`, `jobs`, `applications`, `contact_messages`) with primary keys, foreign keys (`PRAGMA foreign_keys = ON;`), unique email constraints, and `ON DELETE CASCADE` referential integrity.
5. Prevent duplicate job applications at both the application logic layer and the database constraint layer (`UNIQUE(job_id, seeker_id)`).
6. Verify reliability through an automated **pytest** suite covering authentication, CRUD, search/filtering, applications, authorization, persistence, and error handling.

---

## 3. System Architecture

The application follows a clean **Three-Tier Modular Blueprint Architecture**:

```mermaid
flowchart TB
    subgraph Presentation Tier
        UI[HTML5 + CSS3 + Bootstrap 5.3 + JavaScript]
        Jinja[Jinja2 Templates: public / auth / seeker / employer / errors]
    end

    subgraph Application Tier [Python Flask 3.1]
        AppFactory[app.py: Application Factory & CSRFProtect]
        AuthMod[auth.py: Session Loader & role_required Decorator]
        FormsMod[forms.py: Flask-WTF Validation]
        Blueprints[routes/: public, auth_routes, seeker, employer]
    end

    subgraph Data Tier
        DBMod[db.py: Connection Pool, Schema Init, Seeding]
        SQLiteDB[(SQLite 3.45: instance/job_portal.db)]
    end

    UI <--> Jinja
    Jinja <--> AppFactory
    AppFactory --> AuthMod
    AppFactory --> Blueprints
    Blueprints --> FormsMod
    Blueprints --> DBMod
    DBMod <--> SQLiteDB
```

---

## 4. Software & Hardware Requirements

### 4.1 Software Requirements
| Component | Specification |
|---|---|
| Operating System | Windows 10/11 (compatible with Linux / macOS) |
| Programming Language | Python 3.13.5 |
| Web Framework | Flask 3.1.0 |
| Form & CSRF Security | Flask-WTF 1.2.2, WTForms 3.2.1, email-validator 2.2.0 |
| Password & WSGI Utilities | Werkzeug 3.1.3 |
| Database | SQLite 3.45.3 (Python built-in `sqlite3`) |
| Frontend Technologies | HTML5, CSS3, JavaScript (ES6), Bootstrap 5.3.3, Bootstrap Icons 1.11.3 |
| Testing Framework | Pytest 8.3.5 |

### 4.2 Hardware Requirements
| Resource | Minimum | Recommended |
|---|---|---|
| Processor | Dual-core 2.0 GHz (Intel i3 / AMD Ryzen 3) | Quad-core 2.4 GHz+ |
| RAM | 4 GB | 8 GB |
| Disk Space | 500 MB free space | 1 GB+ free space |
| Display | 1280 x 720 | 1920 x 1080 |

---

## 5. Functional & Non-Functional Requirements

### 5.1 Functional Requirements
- **FR1 – Public Browsing:** Visitors can view Home, About, Contact, Browse Jobs (with search & multi-filter support), and Job Details pages.
- **FR2 – Registration & Login:** Users can register as either a `Job Seeker` or an `Employer` (company name required for employers) with unique email validation and login/logout support.
- **FR3 – Seeker Profile Management:** Job seekers can update contact info, location, education, experience, skills, resume URL, and bio.
- **FR4 – Job Search & Filtering:** Users can search jobs by keyword and filter by location, job type, category, and experience level with pagination.
- **FR5 – Job Application & Tracking:** Job seekers can apply to active jobs with a cover letter, resume link, and expected salary, cannot apply twice to the same job, and can track status or withdraw non-finalized applications.
- **FR6 – Employer Job CRUD:** Employers can post new vacancies, edit existing vacancies, toggle `Active`/`Closed` status, and delete vacancies.
- **FR7 – Applicant Review & Status Update:** Employers can view statistics, inspect applicants per job or across all jobs, view full candidate profiles, and update statuses (`Pending`, `Reviewed`, `Shortlisted`, `Accepted`, `Rejected`) with feedback notes.

### 5.2 Non-Functional Requirements
- **Security:** Salted password hashing, CSRF tokens on all POST forms, parameterized SQL queries preventing SQL injection, HTTP-only session cookies, and strict 403 authorization checks.
- **Reliability & Persistence:** Data persists safely in `instance/job_portal.db` across server restarts with foreign-key cascade rules.
- **Usability & Responsiveness:** Consistent Navy Blue & White Bootstrap 5 theme adapting smoothly across desktop, tablet, and mobile viewports.
- **Maintainability:** Modular separation across configuration, database layer, forms, auth decorators, route blueprints, templates, and tests.

---

## 6. Use Case Diagram

```mermaid
flowchart LR
    Guest([Guest Visitor])
    Seeker([Job Seeker])
    Employer([Employer])

    subgraph Simple Job Portal
        UC1([View Home / About / Contact])
        UC2([Browse & Filter Jobs])
        UC3([View Job Details])
        UC4([Register / Login / Logout])
        UC5([Update Seeker Profile])
        UC6([Apply for Job])
        UC7([Track / Withdraw Application])
        UC8([Post / Edit / Delete Job])
        UC9([View Applicants & Details])
        UC10([Update Application Status])
    end

    Guest --> UC1
    Guest --> UC2
    Guest --> UC3
    Guest --> UC4

    Seeker --> UC2
    Seeker --> UC3
    Seeker --> UC4
    Seeker --> UC5
    Seeker --> UC6
    Seeker --> UC7

    Employer --> UC2
    Employer --> UC3
    Employer --> UC4
    Employer --> UC8
    Employer --> UC9
    Employer --> UC10
```

---

## 7. Activity Diagram

```mermaid
flowchart TD
    Start([Start]) --> OpenPortal[Open CareerConnect Portal]
    OpenPortal --> Auth{Authenticated?}
    Auth -- No --> RegLogin[Register or Sign In]
    RegLogin --> Valid{Valid Credentials?}
    Valid -- No --> ErrMsg[Show Error Message] --> RegLogin
    Valid -- Yes --> Role{Role?}

    Auth -- Yes --> Role

    Role -- Job Seeker --> SDash[Seeker Dashboard]
    SDash --> SChoice{Action}
    SChoice -- Edit Profile --> UpdateProf[Save Profile & Resume Link]
    SChoice -- Browse Jobs --> Filter[Search & Filter Vacancies]
    Filter --> Detail[Open Job Details]
    Detail --> Applied{Already Applied?}
    Applied -- Yes --> Warn[Display Already Applied Badge]
    Applied -- No --> Submit[Submit Application Form]
    Submit --> STrack[Track Status on Seeker Dashboard]

    Role -- Employer --> EDash[Employer Dashboard]
    EDash --> EChoice{Action}
    EChoice -- Post Job --> CreateJob[Fill Job Form & Publish]
    EChoice -- Manage Jobs --> ModifyJob[Edit / Toggle Status / Delete]
    EChoice -- Review Applicants --> ListApps[View Applicants List]
    ListApps --> AppDetail[Inspect Candidate Profile & Cover Letter]
    AppDetail --> UpdateStatus[Update Status & Save Employer Notes]

    STrack --> Stop([End])
    UpdateStatus --> Stop
```

---

## 8. Database Design & ER Diagram

The database uses SQLite (`instance/job_portal.db`) with `PRAGMA foreign_keys = ON;`.

```mermaid
erDiagram
    USERS ||--o{ JOBS : "posts (employer_id)"
    USERS ||--o{ APPLICATIONS : "submits (seeker_id)"
    JOBS  ||--o{ APPLICATIONS : "receives (job_id)"

    USERS {
        INTEGER id PK
        TEXT full_name
        TEXT email UK
        TEXT password_hash
        TEXT role
        TEXT company_name
        TEXT company_website
        TEXT phone
        TEXT location
        TEXT skills
        TEXT experience
        TEXT education
        TEXT bio
        TEXT resume_url
        TIMESTAMP created_at
    }

    JOBS {
        INTEGER id PK
        INTEGER employer_id FK
        TEXT title
        TEXT company_name
        TEXT location
        TEXT job_type
        TEXT category
        TEXT salary_range
        TEXT experience_level
        TEXT skills_required
        TEXT description
        TEXT requirements
        TEXT deadline
        TEXT status
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    APPLICATIONS {
        INTEGER id PK
        INTEGER job_id FK
        INTEGER seeker_id FK
        TEXT cover_letter
        TEXT resume_link
        TEXT expected_salary
        TEXT status
        TEXT employer_notes
        TIMESTAMP applied_at
        TIMESTAMP updated_at
    }

    CONTACT_MESSAGES {
        INTEGER id PK
        TEXT name
        TEXT email
        TEXT subject
        TEXT message
        TIMESTAMP created_at
    }
```

### Key Integrity Constraints
1. **Primary Keys:** `users.id`, `jobs.id`, `applications.id`, `contact_messages.id`.
2. **Unique Email Constraint:** `users.email TEXT NOT NULL UNIQUE COLLATE NOCASE`.
3. **Foreign Keys with Cascade:**
   - `jobs.employer_id -> users(id) ON DELETE CASCADE`
   - `applications.job_id -> jobs(id) ON DELETE CASCADE`
   - `applications.seeker_id -> users(id) ON DELETE CASCADE`
4. **Duplicate Application Prevention:** `UNIQUE(job_id, seeker_id)` on `applications`.
5. **Domain CHECK Constraints:** `users.role IN ('seeker', 'employer')`, `jobs.status IN ('Active', 'Closed')`, `applications.status IN ('Pending', 'Reviewed', 'Shortlisted', 'Accepted', 'Rejected')`.

---

## 9. Implementation Overview

### 9.1 Project Folder Structure
```text
sepm aat2 project/
├── app.py                        # Flask application factory, CSRF, error handlers, Jinja filters
├── config.py                     # Config and TestConfig classes
├── db.py                         # SQLite schema, connection management, sample data seeder
├── auth.py                       # Session user loader, login_required, role_required decorators
├── forms.py                      # WTForms & custom validation rules
├── requirements.txt              # Python package dependencies
├── README.md                     # Project overview & quickstart
├── routes/
│   ├── __init__.py               # Blueprint registration
│   ├── public.py                 # Home, About, Contact, Browse Jobs, Job Details
│   ├── auth_routes.py            # Register, Login, Logout
│   ├── seeker.py                 # Seeker Dashboard, Profile, Apply, Applications, Withdraw
│   └── employer.py               # Employer Dashboard, Job CRUD, Applicant Review, Status Update
├── static/
│   ├── css/style.css             # Navy Blue & White theme styles
│   └── js/main.js                # Role toggle, demo fill, char counter, confirm dialogs
├── templates/
│   ├── base.html                 # Shared responsive navbar, alerts, footer
│   ├── errors/                   # 403.html, 404.html, 500.html
│   ├── public/                   # home.html, about.html, contact.html, jobs.html, job_detail.html
│   ├── auth/                     # login.html, register.html
│   ├── seeker/                   # dashboard.html, profile.html, applications.html
│   └── employer/                 # dashboard.html, job_form.html, job_applicants.html, applications.html, application_detail.html
├── tests/
│   ├── conftest.py               # Isolated temp SQLite fixture & login helper
│   ├── test_auth.py              # Registration, duplicate email, login/logout tests
│   ├── test_jobs.py              # Job CRUD, search/filter, validation, restart persistence tests
│   ├── test_applications.py      # Apply, duplicate block, closed job, profile, withdraw, status update
│   ├── test_permissions.py       # Role & ownership isolation (403), CSRF check
│   └── test_public_and_errors.py # Public pages, contact persistence, 404 handling
├── instance/
│   └── job_portal.db             # Auto-generated & seeded SQLite database
└── docs/
    ├── SEPM_AAT2_Documentation.md
    ├── diagrams.md
    ├── test_cases_and_results.md
    ├── ppt_content.md
    └── viva_qa.md
```

---

## 10. Installation Instructions & User Guide

### 10.1 Installation & Startup
```powershell
# 1. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 2. (If setting up fresh) Install dependencies
pip install -r requirements.txt

# 3. Run automated tests
python -m pytest -v -p no:cacheprovider

# 4. Launch the Flask application
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

### 10.2 Demo Accounts (Pre-seeded)
| Role | Email | Password |
|---|---|---|
| Job Seeker | `aarav.patel@student.edu` | `Seeker@123` |
| Job Seeker | `priya.nair@example.com` | `Seeker@123` |
| Employer (TechNova Solutions) | `hr@technova.in` | `Employer@123` |
| Employer (FinEdge Analytics) | `talent@finedge.in` | `Employer@123` |

---

## 11. Testing Summary

All **21 automated pytest tests** pass (`21 passed in 11.45s` with zero warnings/failures), and live localhost endpoint verification confirmed HTTP `200 OK` across all public pages and static assets. Detailed test cases and results are recorded in [test_cases_and_results.md](test_cases_and_results.md).

---

## 12. Conclusion

The **Simple Job Portal (`CareerConnect`)** successfully fulfills all functional, architectural, security, and academic requirements of SEPM AAT-2 Topic 51. The system integrates a clean Navy & White responsive Bootstrap 5 frontend with a modular Flask backend and a persistent, referentially sound SQLite database. Automated testing confirms accurate validation, duplicate prevention, role-based access control, and cross-restart persistence.

---

## 13. References

1. Flask Documentation (Pallets Projects): https://flask.palletsprojects.com/
2. Flask-WTF & WTForms Documentation: https://flask-wtf.readthedocs.io/
3. Werkzeug Security Utilities: https://werkzeug.palletsprojects.com/
4. Python `sqlite3` Standard Library Documentation: https://docs.python.org/3/library/sqlite3.html
5. Bootstrap 5 Documentation: https://getbootstrap.com/docs/5.3/
6. Pytest Documentation: https://docs.pytest.org/
7. Pressman, R. S., & Maxim, B. R. *Software Engineering: A Practitioner's Approach* (McGraw-Hill).
