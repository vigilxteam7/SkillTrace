"""Exploration-first: what someone enjoys, kept separate from proof of skill."""
from backend.extensions import db
from backend.models import utcnow


class DiscoveryResponse(db.Model):
    __tablename__ = "discovery_responses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    interests = db.Column(db.JSON, default=list)
    enjoyed_activities = db.Column(db.Text)
    energising_moment = db.Column(db.Text)
    suggested_dimensions = db.Column(db.JSON, default=list)
    suggested_categories = db.Column(db.JSON, default=list)
    confidence_note = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User")

    @property
    def interest_list(self) -> list[str]:
        return list(self.interests or [])
