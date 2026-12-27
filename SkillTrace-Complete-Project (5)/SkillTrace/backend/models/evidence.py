"""Submitted evidence plus the atomic skill signals derived from every source."""
from backend.extensions import db
from backend.models import utcnow

# Source labels used for the audit trail behind each dimension score.
SOURCE_ASSESSMENT = "assessment"
SOURCE_CHALLENGE = "challenge"
SOURCE_EVIDENCE = "evidence"
SOURCE_DISCOVERY = "discovery"   # interests - NEVER counted as proof of skill
SOURCE_MENTOR = "mentor"


class Evidence(db.Model):
    """A project, document, image or link submitted by a learner.

    Evidence is only treated as proof after the learner answers follow-up
    questions (verification_answers) - an upload on its own is not proof.
    """

    __tablename__ = "evidence"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    item_type = db.Column(db.String(30), default="project")  # project | document | image | link
    dimension = db.Column(db.String(40), default="technical")
    competency = db.Column(db.String(120))
    url = db.Column(db.String(400))
    description = db.Column(db.Text)
    contribution = db.Column(db.Text)        # "what exactly did *you* do?"
    tools_used = db.Column(db.String(300))
    file_name = db.Column(db.String(200))
    file_stored_name = db.Column(db.String(200))
    verification_answers = db.Column(db.JSON, default=list)
    verification_score = db.Column(db.Float, default=0.0)   # 0 - 1
    verification_status = db.Column(db.String(24), default="pending")
    # pending | verified | partial
    reviewer_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    verified_at = db.Column(db.DateTime)

    user = db.relationship("User", back_populates="evidence")

    STATUS_LABELS = {
        "pending": "Awaiting verification",
        "partial": "Partially verified",
        "verified": "Verified by follow-up",
    }

    @property
    def status_label(self) -> str:
        return self.STATUS_LABELS.get(self.verification_status, "Awaiting verification")

    @property
    def answers_list(self) -> list[dict]:
        return list(self.verification_answers or [])


class SkillSignal(db.Model):
    """The smallest unit of evidence behind a dimension score.

    strength   0..1  how well the skill was demonstrated
    confidence 0..1  how much we trust this observation
    is_evidence     False for interests, which never raise a competency level
    """

    __tablename__ = "skill_signals"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    dimension = db.Column(db.String(40), nullable=False, index=True)
    competency = db.Column(db.String(120))
    source = db.Column(db.String(20), nullable=False)
    source_id = db.Column(db.Integer)
    strength = db.Column(db.Float, default=0.0, nullable=False)
    confidence = db.Column(db.Float, default=0.0, nullable=False)
    is_evidence = db.Column(db.Boolean, default=True, nullable=False)
    note = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="signals")
