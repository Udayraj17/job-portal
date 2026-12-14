# Test Cases & Test Results Report
## SEPM AAT-2 – Topic 51: Simple Job Portal (`CareerConnect`)

---

## 1. Automated Test Execution Summary

- **Test Runner:** `pytest 8.3.5` (Python 3.13.5, Windows)
- **Command Executed:** `.\.venv\Scripts\python.exe -m pytest -v -p no:cacheprovider`
- **Execution Result:** **21 passed in 11.45s** (0 failed, 0 skipped)
- **Test Isolation:** Each test runs against an isolated temporary SQLite database initialized and seeded by `create_app(seed_db=True)`.

---

## 2. Detailed Test Case Matrix

| TC ID | Test Module & Case | Scenario Tested | Expected Outcome | Observed Result |
|---|---|---|---|---|
| TC-01 | `test_public_and_errors.py::test_public_pages_load` | GET `/`, `/about`, `/contact`, `/jobs` | All return HTTP `200` | **PASSED** |
| TC-02 | `test_public_and_errors.py::test_contact_form_submission_and_validation` | Invalid email rejected; valid contact inquiry saved to `contact_messages` | Validation error shown; valid submission persisted in SQLite | **PASSED** |
| TC-03 | `test_public_and_errors.py::test_404_on_missing_job` | GET `/jobs/999999` | Custom 404 page returned with HTTP `404` | **PASSED** |
| TC-04 | `test_auth.py::test_register_seeker_success` | Register new job seeker with valid details | Account created, session started, redirected to seeker dashboard | **PASSED** |
| TC-05 | `test_auth.py::test_register_employer_requires_company_name` | Register employer with blank `company_name` | Form validation blocks creation with error message | **PASSED** |
| TC-06 | `test_auth.py::test_register_duplicate_email_rejected` | Register using existing email `aarav.patel@student.edu` | Duplicate email rejected with clear field error | **PASSED** |
| TC-07 | `test_auth.py::test_register_invalid_form_submissions` | Invalid email format and mismatched password/confirm_password | Form displays email and password match errors | **PASSED** |
| TC-08 | `test_auth.py::test_login_logout_flow` | Wrong password, valid login, then POST `/logout` | Wrong password rejected; valid login greets user; logout clears session | **PASSED** |
| TC-09 | `test_jobs.py::test_employer_create_edit_toggle_delete_job` | Employer creates job, edits details, toggles Active/Closed, deletes job | All CRUD operations persist and reflect in SQLite | **PASSED** |
| TC-10 | `test_jobs.py::test_job_search_and_filters` | Search by keyword `q=Flask`, `job_type=Internship`, `location=Mumbai`, non-existent query | Matching jobs shown; empty query shows friendly empty state | **PASSED** |
| TC-11 | `test_jobs.py::test_invalid_job_form_rejected` | Submit job form with 2-char title, missing required fields, short description | WTForms length and required field errors rendered | **PASSED** |
| TC-12 | `test_jobs.py::test_database_persistence_across_app_restart` | Create job in `app1`, initialize fresh `app2` pointing to same DB file | Job created before restart remains queryable in `app2` | **PASSED** |
| TC-13 | `test_applications.py::test_seeker_apply_duplicate_prevention_and_status_update` | Seeker applies, retries duplicate apply, employer updates status to `Accepted` with notes, seeker views update | First apply succeeds; duplicate blocked; status & notes visible to seeker | **PASSED** |
| TC-14 | `test_applications.py::test_seeker_cannot_apply_to_closed_job` | Seeker attempts to apply to a `Closed` vacancy | Application rejected with closed-vacancy flash alert | **PASSED** |
| TC-15 | `test_applications.py::test_seeker_profile_update_and_invalid_url` | Seeker submits malformed `resume_url`, then valid profile update | Invalid URL rejected; valid profile persisted | **PASSED** |
| TC-16 | `test_applications.py::test_seeker_withdraw_pending_application` | Seeker withdraws a `Pending` application | Application deleted and confirmation message shown | **PASSED** |
| TC-17 | `test_permissions.py::test_unauthenticated_redirects_to_login` | Guest accesses `/seeker/*` and `/employer/*` | HTTP `302` redirect to `/login` | **PASSED** |
| TC-18 | `test_permissions.py::test_seeker_blocked_from_employer_routes` | Logged-in seeker accesses `/employer/dashboard`, `/employer/jobs/new`, `/employer/applications` | HTTP `403 Forbidden` | **PASSED** |
| TC-19 | `test_permissions.py::test_employer_blocked_from_seeker_routes` | Logged-in employer accesses `/seeker/*` and tries POST `/seeker/jobs/<id>/apply` | HTTP `403 Forbidden` | **PASSED** |
| TC-20 | `test_permissions.py::test_employer_cannot_modify_another_employers_job_or_application` | TechNova employer accesses FinEdge's job edit, delete, applicants, and application detail | HTTP `403 Forbidden` on all cross-tenant actions | **PASSED** |
| TC-21 | `test_permissions.py::test_csrf_protection_enforced_in_default_config` | POST `/login` without CSRF token when `WTF_CSRF_ENABLED=True` | HTTP `400 Bad Request` | **PASSED** |

---

## 3. Live Server Smoke Verification

After starting the Flask development server on `http://127.0.0.1:5000`:
- Verified `instance/job_portal.db` seeded with `4` users (`2` employers, `2` job seekers), `8` active jobs, and `2` sample applications.
- Verified HTTP `200` responses for `/`, `/about`, `/contact`, `/jobs`, `/jobs/1`, `/login`, `/register`, `/static/css/style.css`, and `/static/js/main.js`.
