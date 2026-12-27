"""Opportunity listings plus a learner's saved shortlist."""
from backend.extensions import db
from backend.models import utcnow

OPP_TYPES = (
    "internship",
    "project",
    "competition",
    "workshop",
    "certification",
    "learning",
    "industry",
)


class Opportunity(db.Model):
    """An opportunity record.

    is_demonstration marks sample catalogue entries written by the project team.
    They are NOT verified live listings and the UI labels them accordingly.
    """

    __tablename__ = "opportunities"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    provider = db.Column(db.String(160), nullable=False)
    opp_type = db.Column(db.String(30), nullable=False, default="internship")
    description = db.Column(db.Text)
    skills = db.Column(db.JSON, default=list)        # dimension codes / competency labels
    competency_tags = db.Column(db.JSON, default=list)
    eligibility = db.Column(db.String(300))
    requirements = db.Column(db.Text)
    location_mode = db.Column(db.String(40), default="Remote")
    deadline_text = db.Column(db.String(80))         # free text: no invented dates
    link = db.Column(db.String(400))
    link_label = db.Column(db.String(120))
    is_demonstration = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    def skill_list(self) -> list[str]:
        return [s for s in (self.skills or [])]


class OpportunitySave(db.Model):
    __tablename__ = "opportunity_saves"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    opportunity_id = db.Column(db.Integer, db.ForeignKey("opportunities.id"), nullable=False)
    note = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User")
    opportunity = db.relationship("Opportunity")
