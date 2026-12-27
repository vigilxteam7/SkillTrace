"""Tiny helper for the dashboard activity feed."""
from backend.extensions import db
from backend.models import Activity


def log(user_id: int, kind: str, summary: str, detail: str | None = None) -> Activity:
    entry = Activity(user_id=user_id, kind=kind, summary=summary[:240], detail=(detail or "")[:300])
    db.session.add(entry)
    db.session.commit()
    return entry
