# Viva Questions & Answers
## SEPM AAT-2 – Topic 51: Simple Job Portal (`CareerConnect`)

---

### 1. What is the main objective of the Simple Job Portal project?
**Answer:** The project provides a centralized, role-based web application where **Employers** can post and manage job vacancies and review applicants, while **Job Seekers** can maintain profiles, search/filter jobs, submit applications without duplicates, and track application status updates in real time.

### 2. Why did you choose Flask and SQLite for this project?
**Answer:** Flask is a lightweight, modular Python web framework that allows clean separation of concerns using Blueprints (`public`, `auth`, `seeker`, `employer`), Jinja2 templates, and Flask-WTF form validation. SQLite is a zero-configuration, ACID-compliant relational database built directly into Python (`sqlite3`), making the project portable, persistent across restarts, and easy to deploy locally.

### 3. How are user passwords secured in the database?
**Answer:** Plaintext passwords are never stored. During registration (`routes/auth_routes.py`), `werkzeug.security.generate_password_hash()` hashes the password with a random salt before storing it in `users.password_hash`. During login, `check_password_hash()` verifies the submitted password against the stored hash.

### 4. How is role-based authorization implemented?
**Answer:** The `auth.py` module defines `load_logged_in_user()` (registered via `@app.before_request`) and the `@role_required(required_role)` decorator. Unauthenticated requests are redirected to `/login`, while authenticated users attempting to access routes belonging to the opposite role (or another employer's job/application) receive an HTTP `403 Forbidden` response.

### 5. How do you prevent a job seeker from applying twice to the same job?
**Answer:** Duplicate prevention is enforced at two layers:
1. **Application Layer (`routes/seeker.py`):** Queries `applications` for an existing `(job_id, seeker_id)` row before insertion and hides the apply form in `job_detail.html` once applied.
2. **Database Layer (`db.py`):** Enforces a composite `UNIQUE(job_id, seeker_id)` constraint on the `applications` table, catching any race condition via `sqlite3.IntegrityError`.

### 6. How is referential integrity maintained in SQLite?
**Answer:** Every database connection opened in `db.py` executes `PRAGMA foreign_keys = ON;`. Foreign keys `jobs.employer_id -> users(id)` and `applications.job_id -> jobs(id)` / `applications.seeker_id -> users(id)` are defined with `ON DELETE CASCADE`, so deleting a job automatically cleans up its dependent applications without orphan records.

### 7. What security protections are implemented against web attacks?
**Answer:**
- **CSRF Protection:** Enabled globally using `Flask-WTF`'s `CSRFProtect(app)` with hidden CSRF tokens on all POST forms.
- **SQL Injection Prevention:** All SQL queries use parameterized placeholders (`?`) rather than string concatenation.
- **XSS Protection:** Jinja2 auto-escapes all rendered template variables by default.
- **Session Security:** `SESSION_COOKIE_HTTPONLY = True` and `SESSION_COOKIE_SAMESITE = "Lax"`.

### 8. How does job search and filtering work?
**Answer:** In `routes/public.py` (`browse_jobs`), query parameters (`q`, `location`, `job_type`, `category`, `experience`) dynamically construct a parameterized SQL `WHERE` clause filtering active jobs (`status = 'Active'`), paired with `LIMIT` and `OFFSET` for pagination.

### 9. What happens to the data when the Flask server restarts?
**Answer:** Data is stored in `instance/job_portal.db` on disk. When the server restarts, `init_db(seed=True)` runs `CREATE TABLE IF NOT EXISTS ...` and checks if `users` is empty before seeding; existing user accounts, jobs, and applications remain intact.

### 10. How did you test the application?
**Answer:** We wrote an automated `pytest` test suite in `tests/` using Flask's `test_client()` and isolated temporary SQLite databases. It tests registration, login/logout, job CRUD, search filters, application submission, duplicate prevention, closed-job rejection, status updates, role/ownership authorization, CSRF enforcement, invalid form handling, and persistence across app restarts.

### 11. What SDLC model fits this project best and why?
**Answer:** An **Iterative / Incremental SDLC** model fits best. We first built the core database schema and authentication module, then incrementally added public job browsing, seeker applications, employer management, and finally automated testing and documentation, validating each increment before moving forward.

### 12. What improvements would you make for a production deployment?
**Answer:** For production, we would migrate SQLite to PostgreSQL for high write concurrency, serve the app via a WSGI server like Gunicorn/Waitress behind Nginx, load `SECRET_KEY` from environment variables, add file upload storage (e.g., S3) for PDF resumes, and enable email alerts via SMTP.
