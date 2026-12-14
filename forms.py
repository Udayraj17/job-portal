"""WTForms definitions and validation rules for Simple Job Portal."""

from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, URL


JOB_TYPE_CHOICES = [
    ("Full-time", "Full-time"),
    ("Part-time", "Part-time"),
    ("Internship", "Internship"),
    ("Contract", "Contract"),
    ("Remote", "Remote"),
]

CATEGORY_CHOICES = [
    ("Software Development", "Software Development"),
    ("Data & Analytics", "Data & Analytics"),
    ("Design & UI/UX", "Design & UI/UX"),
    ("Cloud & DevOps", "Cloud & DevOps"),
    ("Quality Assurance", "Quality Assurance"),
    ("Product & Management", "Product & Management"),
    ("Marketing & Sales", "Marketing & Sales"),
    ("Finance & Operations", "Finance & Operations"),
]

EXPERIENCE_CHOICES = [
    ("Fresher / Student", "Fresher / Student"),
    ("0-2 Years", "0-2 Years"),
    ("1-3 Years", "1-3 Years"),
    ("2-4 Years", "2-4 Years"),
    ("3-5 Years", "3-5 Years"),
    ("5+ Years", "5+ Years"),
]

APPLICATION_STATUS_CHOICES = [
    ("Pending", "Pending"),
    ("Reviewed", "Reviewed"),
    ("Shortlisted", "Shortlisted"),
    ("Accepted", "Accepted"),
    ("Rejected", "Rejected"),
]


class RegisterForm(FlaskForm):
    """User registration form supporting Job Seeker and Employer roles."""

    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=100)],
    )
    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    role = SelectField(
        "Account Type",
        choices=[("seeker", "Job Seeker"), ("employer", "Employer")],
        validators=[DataRequired()],
    )
    company_name = StringField(
        "Company Name (for Employers)",
        validators=[Optional(), Length(max=120)],
    )
    location = StringField(
        "Location",
        validators=[Optional(), Length(max=100)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6, max=128)],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create Account")

    def validate(self, extra_validators=None):
        """Require company name when registering as an employer."""
        rv = super().validate(extra_validators=extra_validators)
        if not rv:
            return False
        if self.role.data == "employer" and not (self.company_name.data or "").strip():
            self.company_name.errors.append("Company name is required for employer accounts.")
            return False
        return True


class LoginForm(FlaskForm):
    """User authentication form."""

    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired()],
    )
    submit = SubmitField("Sign In")


class SeekerProfileForm(FlaskForm):
    """Job seeker profile update form."""

    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=100)],
    )
    phone = StringField(
        "Phone Number",
        validators=[Optional(), Length(max=30)],
    )
    location = StringField(
        "Location",
        validators=[Optional(), Length(max=100)],
    )
    education = StringField(
        "Education",
        validators=[Optional(), Length(max=150)],
    )
    experience = StringField(
        "Experience Summary",
        validators=[Optional(), Length(max=150)],
    )
    skills = StringField(
        "Key Skills (comma-separated)",
        validators=[Optional(), Length(max=300)],
    )
    resume_url = StringField(
        "Resume / Portfolio URL",
        validators=[Optional(), URL(message="Please enter a valid URL starting with http:// or https://"), Length(max=255)],
    )
    bio = TextAreaField(
        "Professional Bio",
        validators=[Optional(), Length(max=1000)],
    )
    submit = SubmitField("Save Profile")


class JobForm(FlaskForm):
    """Form for employers to create or edit a job vacancy."""

    title = StringField(
        "Job Title",
        validators=[DataRequired(), Length(min=3, max=120)],
    )
    company_name = StringField(
        "Company Name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    location = StringField(
        "Location",
        validators=[DataRequired(), Length(min=2, max=100)],
    )
    job_type = SelectField(
        "Job Type",
        choices=JOB_TYPE_CHOICES,
        validators=[DataRequired()],
    )
    category = SelectField(
        "Category",
        choices=CATEGORY_CHOICES,
        validators=[DataRequired()],
    )
    salary_range = StringField(
        "Salary Range",
        validators=[DataRequired(), Length(min=2, max=80)],
    )
    experience_level = SelectField(
        "Experience Level",
        choices=EXPERIENCE_CHOICES,
        validators=[DataRequired()],
    )
    skills_required = StringField(
        "Required Skills (comma-separated)",
        validators=[DataRequired(), Length(min=2, max=300)],
    )
    deadline = StringField(
        "Application Deadline (YYYY-MM-DD)",
        validators=[Optional(), Length(max=20)],
    )
    status = SelectField(
        "Vacancy Status",
        choices=[("Active", "Active"), ("Closed", "Closed")],
        validators=[DataRequired()],
    )
    description = TextAreaField(
        "Job Description",
        validators=[DataRequired(), Length(min=20, max=4000)],
    )
    requirements = TextAreaField(
        "Qualifications & Requirements",
        validators=[DataRequired(), Length(min=10, max=3000)],
    )
    submit = SubmitField("Save Job Vacancy")


class ApplicationForm(FlaskForm):
    """Form for job seekers to submit an application to a job."""

    cover_letter = TextAreaField(
        "Cover Letter / Why are you a good fit?",
        validators=[DataRequired(), Length(min=20, max=2500)],
    )
    resume_link = StringField(
        "Resume / Portfolio Link",
        validators=[Optional(), URL(message="Please enter a valid URL starting with http:// or https://"), Length(max=255)],
    )
    expected_salary = StringField(
        "Expected Salary / Stipend (optional)",
        validators=[Optional(), Length(max=80)],
    )
    submit = SubmitField("Submit Application")


class ApplicationStatusForm(FlaskForm):
    """Form for employers to update an application's status and add notes."""

    status = SelectField(
        "Application Status",
        choices=APPLICATION_STATUS_CHOICES,
        validators=[DataRequired()],
    )
    employer_notes = TextAreaField(
        "Feedback / Interview Notes",
        validators=[Optional(), Length(max=1000)],
    )
    submit = SubmitField("Update Status")


class ContactForm(FlaskForm):
    """Public contact inquiry form."""

    name = StringField(
        "Your Name",
        validators=[DataRequired(), Length(min=2, max=100)],
    )
    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    subject = StringField(
        "Subject",
        validators=[DataRequired(), Length(min=3, max=150)],
    )
    message = TextAreaField(
        "Message",
        validators=[DataRequired(), Length(min=10, max=2000)],
    )
    submit = SubmitField("Send Message")
