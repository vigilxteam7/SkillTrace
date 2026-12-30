"""Personalised growth roadmap items with an explicit reason for each step."""
from backend.extensions import db
from backend.models import utcnow

STATUS_ORDER = ("not_started", "in_progress", "completed")


class RoadmapItem(db.Model):
    __tablename__ = "roadmap_items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    kind = db.Column(db.String(30), default="challenge")
    # challenge | learning | practice | project | mentorship | assessment
    reason = db.Column(db.Text, nullable=False)      # the "why" shown in the UI
    dimension = db.Column(db.String(40))
    priority = db.Column(db.Integer, default=3)      # 1 = highest
    is_optional = db.Column(db.Boolean, default=False, nullable=False)
    estimated_minutes = db.Column(db.Integer)
    status = db.Column(db.String(20), default="not_started", nullable=False)
    link_url = db.Column(db.String(400))
    link_label = db.Column(db.String(80), default="Open")
    challenge_id = db.Column(db.Integer, db.ForeignKey("challenges.id"))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="roadmap_items")
    challenge = db.relationship("Challenge")

    @property
    def is_done(self) -> bool:
        return self.status == "completed"
