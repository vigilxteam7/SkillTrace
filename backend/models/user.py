"""User accounts and the two role-specific profile tables."""
from werkzeug.security import check_password_hash, generate_password_hash

from backend.extensions import db
from backend.models import utcnow

ROLE_STUDENT = "student"
ROLE_MENTOR = "mentor"


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(190), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(16), nullable=False, default=ROLE_STUDENT)
    headline = db.Column(db.String(160))
    location = db.Column(db.String(120))
    avatar_colour = db.Column(db.String(16), default="teal")
    # Demonstration accounts created by the seeder are clearly flagged in the UI.
    is_demo = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    last_login_at = db.Column(db.DateTime)

    student_profile = db.relationship(
        "StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    mentor_profile = db.relationship(
        "MentorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    signals = db.relationship("SkillSignal", back_populates="user", cascade="all, delete-orphan")
    evidence = db.relationship("Evidence", back_populates="user", cascade="all, delete-orphan")
    sessions = db.relationship(
        "AssessmentSession", back_populates="user", cascade="all, delete-orphan"
    )
    submissions = db.relationship(
        "ChallengeSubmission", back_populates="user", cascade="all, delete-orphan"
    )
    roadmap_items = db.relationship(
        "RoadmapItem", back_populates="user", cascade="all, delete-orphan"
    )
    activities = db.relationship(
        "Activity", back_populates="user", cascade="all, delete-orphan",
        order_by="Activity.created_at.desc()",
    )

    # --- Flask-Login interface -------------------------------------------
    @property
    def is_authenticated(self):  # pragma: no cover - Flask-Login uses this
        return True

    @property
    def is_anonymous(self):
        return False

    @property
    def is_active(self):
        return True

    def get_id(self) -> str:
        return str(self.id)

    # --- Password handling ------------------------------------------------
    def set_password(self, raw_password: str) -> None:
        """Store a salted PBKDF2 hash - never the raw password."""
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    # --- Small helpers used by templates ---------------------------------
    @property
    def first_name(self) -> str:
        """First name without honorifics such as "Dr." or "Prof."."""
        parts = [p for p in (self.name or "").split(" ") if p]
        if len(parts) > 1 and parts[0].rstrip(".").lower() in {"dr", "prof", "mr", "ms", "mrs", "er"}:
            return parts[1]
        return parts[0] if parts else "there"

    @property
    def initials(self) -> str:
        parts = [p for p in (self.name or "").split(" ") if p]
        return "".join(p[0].upper() for p in parts[:2]) or "ST"

    @property
    def is_student(self) -> bool:
        return self.role == ROLE_STUDENT

    @property
    def is_mentor(self) -> bool:
        return self.role == ROLE_MENTOR

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User {self.id} {self.email} ({self.role})>"


class StudentProfile(db.Model):
    """Learner-specific data: interests, goals and onboarding state."""

    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    education_stage = db.Column(db.String(80))            # education level
    institution = db.Column(db.String(140))               # college / school
    course = db.Column(db.String(140))                    # e.g. "B.Tech Computer Science"
    academic_year = db.Column(db.String(40))              # e.g. "Year 2"
    interests = db.Column(db.JSON, default=list)          # free-text interest labels
    goal_summary = db.Column(db.Text)
    preferred_contact = db.Column(db.String(40), default="in-app")
    onboarded = db.Column(db.Boolean, default=False, nullable=False)
    # Guided onboarding progress: welcome -> profile -> interests -> assessment
    # -> results -> roadmap -> done. Optional steps can be skipped.
    onboarding_step = db.Column(db.String(24))
    onboarding_completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="student_profile")

    @property
    def interest_list(self) -> list[str]:
        return list(self.interests or [])


class MentorProfile(db.Model):
    """Mentor / faculty data used by the matching engine."""

    __tablename__ = "mentor_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    professional_role = db.Column(db.String(140), nullable=False)
    organisation = db.Column(db.String(140))
    years_experience = db.Column(db.Integer, default=0)
    expertise = db.Column(db.JSON, default=list)      # dimension codes, e.g. ["technical"]
    can_guide = db.Column(db.JSON, default=list)      # competency labels the mentor can coach
    mentorship_areas = db.Column(db.JSON, default=list)
    availability = db.Column(db.String(140))          # e.g. "Weekdays 5-7 PM IST"
    meeting_mode = db.Column(db.String(60), default="Online")
    bio = db.Column(db.Text)
    max_mentees = db.Column(db.Integer, default=4)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="mentor_profile")

    @property
    def expertise_list(self) -> list[str]:
        return list(self.expertise or [])

    @property
    def can_guide_list(self) -> list[str]:
        return list(self.can_guide or [])
