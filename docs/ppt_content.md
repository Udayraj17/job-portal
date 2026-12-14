# PowerPoint Presentation Content
## SEPM AAT-2 – Topic 51: Simple Job Portal (`CareerConnect`)

---

### Slide 1: Title Slide
- **Title:** CareerConnect – Simple Job Portal
- **Course:** Software Engineering and Project Management (SEPM) – AAT-2
- **Topic Number:** 51
- **Tech Stack:** Python 3.13, Flask 3.1, SQLite 3, HTML5, CSS3, Bootstrap 5, JavaScript, Pytest

---

### Slide 2: Problem Statement
- Job seekers struggle with fragmented job listings, manual email applications, and zero visibility into application status.
- Employers using spreadsheets or email inboxes face duplicate applications, unstructured candidate data, and slow shortlisting.
- **Need:** A centralized, role-based web platform with structured job search, validated applications, and real-time hiring status tracking.

---

### Slide 3: Objectives
- Build separate, secure workflows for **Job Seekers** and **Employers**.
- Provide full **Job CRUD** (Create, Read, Update, Delete, Toggle Active/Closed) for employers.
- Enable **multi-criteria job search and filtering** (keyword, location, type, category, experience).
- Prevent **duplicate job applications** via both application checks and database `UNIQUE(job_id, seeker_id)` constraints.
- Enforce **security best practices**: Werkzeug password hashing, Flask-WTF CSRF protection, and role-based access control (`@role_required`).

---

### Slide 4: Software & Hardware Requirements
- **Software Requirements:**
  - OS: Windows 10/11 (or Linux/macOS)
  - Language: Python 3.13+
  - Framework: Flask 3.1.0, Flask-WTF 1.2.2, Werkzeug 3.1.3
  - Database: SQLite 3 (built-in `sqlite3`)
  - Frontend: HTML5, CSS3, JavaScript, Bootstrap 5.3
  - Testing: Pytest 8.3.5
- **Hardware Requirements:**
  - Processor: Dual-core CPU (Intel i3 / Ryzen 3 or higher)
  - RAM: 4 GB minimum (8 GB recommended)
  - Storage: 500 MB free disk space
  - Network: Localhost execution (no external DB server needed)

---

### Slide 5: System Architecture
- **Three-Tier Architecture:**
  1. **Presentation Layer:** Responsive Navy & White Bootstrap 5 UI rendered via Jinja2 templates.
  2. **Application Layer:** Modular Flask Blueprints (`public`, `auth`, `seeker`, `employer`), WTForms validation, and session/role middleware.
  3. **Data Layer:** SQLite relational database (`users`, `jobs`, `applications`, `contact_messages`) with `PRAGMA foreign_keys = ON` and `ON DELETE CASCADE`.

---

### Slide 6: Database Design (ER Summary)
- **Users Table:** `id` (PK), `full_name`, `email` (UNIQUE), `password_hash`, `role` (`seeker` | `employer`), profile/company fields.
- **Jobs Table:** `id` (PK), `employer_id` (FK -> `users.id`), `title`, `company_name`, `location`, `job_type`, `category`, `salary_range`, `status`.
- **Applications Table:** `id` (PK), `job_id` (FK -> `jobs.id`), `seeker_id` (FK -> `users.id`), `cover_letter`, `status`, `employer_notes`, `UNIQUE(job_id, seeker_id)`.
- **Contact Messages Table:** Stores inquiries submitted via Contact Us page.

---

### Slide 7: Key Implemented Features
- **Public Portal:** Hero search, live portal statistics, categories, Browse Jobs with pagination & filters, Job Details, About, Contact.
- **Job Seeker Dashboard:** Application status counters, profile editor, one-click apply form, status tracking, withdrawal of pending applications.
- **Employer Dashboard:** Vacancy & applicant KPIs, Post/Edit/Delete/Close jobs, applicant inspection page, status updates (`Pending` -> `Reviewed` -> `Shortlisted` -> `Accepted` / `Rejected`) with feedback notes.

---

### Slide 8: Verification & Automated Testing
- Validated end-to-end with an automated **pytest** suite covering:
  - User registration, duplicate email rejection, login/logout
  - Job CRUD & multi-filter search
  - Application submission, duplicate prevention, closed-job rejection, status updates
  - Role-based authorization (`403` cross-role & cross-employer isolation)
  - SQLite persistence across simulated application restarts
  - CSRF enforcement and form validation errors

---

### Slide 9: Conclusion & Future Enhancements
- **Conclusion:** Successfully delivered a secure, persistent, and responsive Simple Job Portal meeting all functional and academic SEPM requirements.
- **Future Scope:**
  - PDF resume file uploads & parsing
  - Email notifications on status changes
  - Saved jobs / bookmarking and interview calendar scheduling
  - Admin moderation dashboard
