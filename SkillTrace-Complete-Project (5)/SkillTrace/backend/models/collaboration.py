"""Complementary collaborator suggestions require mutual consent."""
from backend.extensions import db
from backend.models import utcnow


class CollaborationRequest(db.Model):
    __tablename__ = "collaboration_requests"

    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    project_idea = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    complement_note = db.Column(db.Text)   # why the pairing looks complementary
    status = db.Column(db.String(16), default="pending", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    responded_at = db.Column(db.DateTime)

    requester = db.relationship("User", foreign_keys=[requester_id])
    recipient = db.relationship("User", foreign_keys=[recipient_id])

    STATUS_LABELS = {
        "pending": "Waiting for their response",
        "accepted": "Collaboration agreed",
        "declined": "Declined",
        "withdrawn": "Withdrawn",
    }

    @property
    def status_label(self) -> str:
        return self.STATUS_LABELS.get(self.status, self.status)
