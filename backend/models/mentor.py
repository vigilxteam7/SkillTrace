"""Consent-based mentorship requests."""
from backend.extensions import db
from backend.models import utcnow


class MentorRequest(db.Model):
    __tablename__ = "mentor_requests"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    focus_area = db.Column(db.String(120))
    message = db.Column(db.Text, nullable=False)
    match_score = db.Column(db.Integer, default=0)
    match_reason = db.Column(db.Text)
    status = db.Column(db.String(16), default="pending", nullable=False)
    # pending | accepted | declined | withdrawn
    mentor_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    responded_at = db.Column(db.DateTime)

    student = db.relationship("User", foreign_keys=[student_id], backref="mentor_requests_sent")
    mentor = db.relationship("User", foreign_keys=[mentor_id], backref="mentor_requests_received")

    STATUS_LABELS = {
        "pending": "Awaiting mentor response",
        "accepted": "Mentorship active",
        "declined": "Not accepted this time",
        "withdrawn": "Withdrawn by student",
    }

    @property
    def status_label(self) -> str:
        return self.STATUS_LABELS.get(self.status, self.status)
