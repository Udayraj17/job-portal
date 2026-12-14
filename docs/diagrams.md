# System Architecture & UML / ER Diagrams
## SEPM AAT-2 – Topic 51: Simple Job Portal (`CareerConnect`)

---

## 1. Use Case Diagram

```mermaid
flowchart LR
    Guest([Guest / Public Visitor])
    Seeker([Job Seeker])
    Employer([Employer])

    subgraph Simple Job Portal System
        UC1([View Home / About / Contact])
        UC2([Browse & Search Jobs])
        UC3([View Job Details])
        UC4([Register & Login])
        UC5([Manage Seeker Profile])
        UC6([Apply for Job])
        UC7([Track & Withdraw Applications])
        UC8([Post New Job Vacancy])
        UC9([Edit / Close / Delete Job])
        UC10([View Applicants & Details])
        UC11([Update Application Status])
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
    Employer --> UC11
```

---

## 2. Activity Diagram (Job Seeker & Employer End-to-End Workflow)

```mermaid
flowchart TD
    Start([Start]) --> Visit[Visit CareerConnect Portal]
    Visit --> HasAcc{Has Account?}
    HasAcc -- No --> Register[Register as Job Seeker or Employer]
    HasAcc -- Yes --> Login[Login with Email & Password]
    Register --> AuthCheck{Credentials Valid?}
    Login --> AuthCheck
    AuthCheck -- No --> ShowErr[Display Validation / Auth Error] --> Login
    AuthCheck -- Yes --> RoleCheck{Check User Role}

    RoleCheck -- Job Seeker --> SeekerDash[Open Seeker Dashboard]
    SeekerDash --> SeekerAct{Choose Action}
    SeekerAct -- Update Profile --> EditProf[Save Skills, Bio, Resume URL]
    SeekerAct -- Find Jobs --> SearchJobs[Search & Filter Active Jobs]
    SearchJobs --> ViewDetail[View Job Description]
    ViewDetail --> AlreadyApp{Already Applied?}
    AlreadyApp -- Yes --> DuplicateMsg[Show Already Applied Notice]
    AlreadyApp -- No --> SubmitApp[Submit Cover Letter & Resume Link]
    SubmitApp --> TrackStatus[Track Application Status]

    RoleCheck -- Employer --> EmpDash[Open Employer Dashboard]
    EmpDash --> EmpAct{Choose Action}
    EmpAct -- Post Job --> PostJob[Publish Job Vacancy]
    EmpAct -- Manage Jobs --> EditDel[Edit / Toggle Status / Delete Job]
    EmpAct -- Review Candidates --> ViewApps[View Received Applications]
    ViewApps --> InspectApp[Inspect Applicant Profile & Cover Letter]
    InspectApp --> UpdateStat[Update Status: Reviewed / Shortlisted / Accepted / Rejected]

    TrackStatus --> End([End])
    UpdateStat --> End
```

---

## 3. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o{ JOBS : "posts (employer_id)"
    USERS ||--o{ APPLICATIONS : "submits (seeker_id)"
    JOBS  ||--o{ APPLICATIONS : "receives (job_id)"

    USERS {
        INTEGER id PK
        TEXT full_name
        TEXT email UK "UNIQUE COLLATE NOCASE"
        TEXT password_hash
        TEXT role "seeker | employer"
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
        INTEGER employer_id FK "REFERENCES users(id) ON DELETE CASCADE"
        TEXT title
        TEXT company_name
        TEXT location
        TEXT job_type "Full-time | Part-time | Internship | Contract | Remote"
        TEXT category
        TEXT salary_range
        TEXT experience_level
        TEXT skills_required
        TEXT description
        TEXT requirements
        TEXT deadline
        TEXT status "Active | Closed"
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    APPLICATIONS {
        INTEGER id PK
        INTEGER job_id FK "REFERENCES jobs(id) ON DELETE CASCADE"
        INTEGER seeker_id FK "REFERENCES users(id) ON DELETE CASCADE"
        TEXT cover_letter
        TEXT resume_link
        TEXT expected_salary
        TEXT status "Pending | Reviewed | Shortlisted | Accepted | Rejected"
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

> **Note:** The `APPLICATIONS` table enforces `UNIQUE(job_id, seeker_id)` at the database schema level to guarantee duplicate application prevention alongside application-layer checks.

---

## 4. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client Tier
        Browser[Web Browser: HTML5 / CSS3 / Bootstrap 5 / JS]
    end

    subgraph Application Tier [Python Flask Backend]
        AppFactory[app.py: Application Factory & CSRFProtect]
        Auth[auth.py: Session Loader & Role Decorators]
        Forms[forms.py: Flask-WTF Validation]
        Routes[routes/: public, auth_routes, seeker, employer Blueprints]
        Templates[templates/: Jinja2 Views]
    end

    subgraph Data Tier
        DBModule[db.py: Connection Manager & Schema Init]
        SQLite[(SQLite: instance/job_portal.db)]
    end

    Browser <-->|HTTP / HTTPS + CSRF| AppFactory
    AppFactory --> Auth
    AppFactory --> Routes
    Routes --> Forms
    Routes --> Templates
    Routes --> DBModule
    DBModule <-->|Parameterized SQL + FK Enforcement| SQLite
```
