"""Growth roadmap controller."""
from __future__ import annotations

from backend.extensions import db
from backend.models import RoadmapItem
from backend.services import activity_service, roadmap_service

VALID_STATUSES = {"not_started", "in_progress", "completed"}


def overview(user) -> dict:
    items = roadmap_service.sync_roadmap(user)
    grouped = {"in_progress": [], "not_started": [], "completed": []}
    for item in items:
        grouped.setdefault(item.status, []).append(item)
    nodes = roadmap_service.path_nodes(user)
    current = next((n for n in nodes if n["state"] == "current"), None)
    return {
        "items": items,
        "grouped": grouped,
        "nodes": nodes,
        "current_node": current,
        "progress": roadmap_service.roadmap_progress(user),
    }


def set_status(user, item_id: int, status: str) -> tuple[bool, str]:
    item = db.session.get(RoadmapItem, item_id)
    if not item or item.user_id != user.id:
        return False, "That roadmap step could not be found."
    if status not in VALID_STATUSES:
        return False, "Unknown status."

    item.status = status
    db.session.commit()
    if status == "completed":
        activity_service.log(user.id, "roadmap", f"Completed roadmap step: {item.title}")
        roadmap_service.sync_roadmap(user)
    return True, "Roadmap updated."
