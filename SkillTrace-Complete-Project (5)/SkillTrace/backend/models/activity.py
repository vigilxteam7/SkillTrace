"""Lightweight activity feed shown on the dashboards."""
from backend.extensions import db
from backend.models import utcnow


class Activity(db.Model):
    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    kind = db.Column(db.String(30), default="general")
    summary = db.Column(db.String(240), nullable=False)
    detail = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="activities")
